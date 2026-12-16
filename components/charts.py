"""Chart widgets — pure Kivy graphics, with animated pie reveal."""

from math import cos, sin, pi

from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle, InstructionGroup
from kivy.properties import NumericProperty, ListProperty
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.clock import Clock

from ui.theme import COLORS, CHART_COLORS, FONT_NAME, FONT_BOLD


class PieChart(Widget):
    """Donut chart with sequential slice reveal animation."""

    values = ListProperty([])
    labels = ListProperty([])
    hole_ratio = NumericProperty(0.58)
    # 0..1 how much of the full pie is currently revealed (animated)
    reveal = NumericProperty(0.0)

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(220))
        kwargs.setdefault("size_hint_x", 1)
        super().__init__(**kwargs)
        self._group = InstructionGroup()
        self.canvas.add(self._group)
        self._anim = None
        self.bind(
            pos=self._redraw,
            size=self._redraw,
            values=self._on_values,
            reveal=self._redraw,
        )

    def set_data(self, pairs, animate=True):
        self.labels = [str(p[0]) for p in pairs]
        self.values = [float(p[1]) for p in pairs]
        if animate and self.values and sum(self.values) > 0:
            self._start_reveal()
        else:
            self.reveal = 1.0 if self.values else 0.0

    def _on_values(self, *args):
        # values changed externally without set_data
        pass

    def _start_reveal(self):
        if self._anim is not None:
            self._anim.cancel(self)
            self._anim = None
        self.reveal = 0.0
        # duration scales a bit with number of slices
        n = max(1, len(self.values))
        duration = 0.45 + 0.18 * n
        self._anim = Animation(reveal=1.0, duration=duration, t="out_cubic")
        self._anim.start(self)

    def _redraw(self, *args):
        self._group.clear()
        if self.width < 20 or self.height < 20:
            return

        cx = self.x + self.width * 0.5
        cy = self.y + self.height * 0.5
        r = min(self.width, self.height) * 0.36
        total = sum(self.values) if self.values else 0.0

        if total <= 0:
            self._group.add(Color(*COLORS["surface_dark"]))
            self._group.add(Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r)))
            hole = r * self.hole_ratio
            self._group.add(Color(*COLORS["surface_solid"]))
            self._group.add(Ellipse(pos=(cx - hole, cy - hole), size=(2 * hole, 2 * hole)))
            return

        # Track (full ring background)
        self._group.add(Color(*COLORS["surface_dark"]))
        self._group.add(Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r)))

        # Reveal progress in degrees of the full circle
        reveal_deg = 360.0 * max(0.0, min(1.0, float(self.reveal)))
        angle = 90.0  # start at top
        drawn = 0.0

        for i, val in enumerate(self.values):
            sweep = 360.0 * (val / total)
            if sweep <= 0:
                continue
            remaining = reveal_deg - drawn
            if remaining <= 0:
                break
            draw_sweep = min(sweep, remaining)
            color = CHART_COLORS[i % len(CHART_COLORS)]
            self._group.add(Color(*color))
            self._group.add(
                Ellipse(
                    pos=(cx - r, cy - r),
                    size=(2 * r, 2 * r),
                    angle_start=angle,
                    angle_end=angle + draw_sweep,
                )
            )
            angle += sweep
            drawn += sweep

        hole = r * self.hole_ratio
        self._group.add(Color(*COLORS["surface_solid"]))
        self._group.add(Ellipse(pos=(cx - hole, cy - hole), size=(2 * hole, 2 * hole)))


class DonutProgress(Widget):
    progress = NumericProperty(0.0)
    thickness = NumericProperty(dp(14))

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(180))
        kwargs.setdefault("size_hint_x", 1)
        super().__init__(**kwargs)
        self._group = InstructionGroup()
        self.canvas.add(self._group)
        self.bind(pos=self._redraw, size=self._redraw, progress=self._redraw)

    def _redraw(self, *args):
        self._group.clear()
        if self.width < 20 or self.height < 20:
            return
        cx = self.x + self.width * 0.5
        cy = self.y + self.height * 0.5
        r = min(self.width, self.height) * 0.34
        ratio = max(0.0, min(1.0, float(self.progress)))

        self._group.add(Color(*COLORS["surface_dark"]))
        self._group.add(Line(circle=(cx, cy, r), width=self.thickness, cap="round"))

        if ratio <= 0:
            return

        if ratio >= 0.9:
            col = COLORS["red"]
        elif ratio >= 0.7:
            col = COLORS["yellow"]
        else:
            col = COLORS["primary"]

        self._group.add(Color(*col))
        sweep = 360.0 * ratio
        points = []
        steps = max(24, int(sweep / 1.5))
        for i in range(steps + 1):
            deg = 90.0 - (sweep * i / steps)
            rad = deg * pi / 180.0
            points.extend([cx + r * cos(rad), cy + r * sin(rad)])
        if len(points) >= 4:
            self._group.add(
                Line(points=points, width=self.thickness, cap="round", joint="round")
            )


class LegendRow(BoxLayout):
    def __init__(self, name, amount, color, currency="BYN", **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(30))
        kwargs.setdefault("spacing", dp(10))
        super().__init__(**kwargs)
        self.opacity = 0  # animated in by parent

        swatch = Widget(size_hint_x=None, width=dp(16))
        with swatch.canvas:
            Color(*color)
            rect = RoundedRectangle(radius=[dp(4)])
        def _upd(*a):
            rect.pos = (swatch.x, swatch.y + dp(8))
            rect.size = (dp(14), dp(14))
        swatch.bind(pos=_upd, size=_upd)
        self.add_widget(swatch)

        name_lbl = Label(
            text=name,
            color=COLORS["text"],
            font_size=dp(14),
            font_name=FONT_NAME,
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
        )
        name_lbl.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
        self.add_widget(name_lbl)

        amt = Label(
            text=f"{amount:.2f} {currency}",
            color=COLORS["text_secondary"],
            font_size=dp(13),
            font_name=FONT_NAME,
            size_hint_x=None,
            width=dp(120),
            halign="right",
            valign="middle",
        )
        amt.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
        self.add_widget(amt)
