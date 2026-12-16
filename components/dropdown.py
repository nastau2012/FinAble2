"""Styled select / dropdown matching FinAble theme."""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle, Line, Triangle
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.properties import StringProperty, ListProperty, ObjectProperty

from ui.theme import COLORS, SIZES, FONT_NAME, FONT_BOLD


class _Chevron(Widget):
    """Small filled triangle pointing down — no font glyph issues."""

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("size", (dp(18), dp(18)))
        super().__init__(**kwargs)
        with self.canvas:
            self._c = Color(*COLORS["text_secondary"])
            self._tri = Triangle(points=[0, 0, 0, 0, 0, 0])
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *a):
        # downward chevron triangle
        cx = self.center_x
        cy = self.center_y
        w, h = dp(8), dp(5)
        self._tri.points = [
            cx - w, cy + h * 0.4,
            cx + w, cy + h * 0.4,
            cx, cy - h * 0.6,
        ]


class _OptionRow(ButtonBehavior, BoxLayout):
    def __init__(self, text, on_pick, selected=False, **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(48))
        kwargs.setdefault("padding", [dp(14), 0])
        super().__init__(**kwargs)
        self._on_pick = on_pick
        self._text = text
        with self.canvas.before:
            self._bg_c = Color(*(COLORS["primary_light"] if selected else (0, 0, 0, 0)))
            self._bg = RoundedRectangle(radius=[dp(12)])
        self.bind(pos=self._u, size=self._u)
        lab = Label(
            text=text,
            color=COLORS["primary_dark"] if selected else COLORS["text"],
            font_size=dp(15),
            font_name=FONT_BOLD if selected else FONT_NAME,
            bold=selected,
            halign="left",
            valign="middle",
        )
        lab.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
        self.add_widget(lab)

    def _u(self, *a):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def on_release(self):
        if self._on_pick:
            self._on_pick(self._text)


class StyledSelect(ButtonBehavior, BoxLayout):
    text = StringProperty("")
    values = ListProperty([])
    on_select = ObjectProperty(None, allownone=True)

    def __init__(self, values=None, text="", on_select=None, **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", SIZES["input_height"])
        kwargs.setdefault("padding", [dp(16), 0, dp(10), 0])
        super().__init__(**kwargs)
        self.values = list(values or [])
        self.text = text or (self.values[0] if self.values else "")
        self.on_select = on_select

        with self.canvas.before:
            self._fill = Color(*COLORS["surface"])
            self._rect = RoundedRectangle(radius=[SIZES["radius"]])
            self._outline_c = Color(*COLORS["border"])
            self._outline = Line(width=1.2)
        self.bind(pos=self._upd, size=self._upd, text=self._on_text)

        self._label = Label(
            text=self.text,
            color=COLORS["text"],
            font_size=dp(15),
            font_name=FONT_NAME,
            halign="left",
            valign="middle",
        )
        self._label.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
        self.add_widget(self._label)
        self.add_widget(_Chevron())

    def _upd(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._outline.rounded_rectangle = (
            self.x, self.y, self.width, self.height, SIZES["radius"]
        )

    def _on_text(self, *a):
        self._label.text = self.text

    def on_release(self):
        self.open()

    def set_values(self, values, keep_text=True):
        self.values = list(values or [])
        if not keep_text or self.text not in self.values:
            self.text = self.values[0] if self.values else ""

    def open(self):
        if not self.values:
            return
        h = min(dp(52) * len(self.values) + dp(72), dp(380))
        modal = ModalView(
            size_hint=(0.88, None),
            height=h,
            auto_dismiss=True,
            background="",
            background_color=(0, 0, 0, 0),
            overlay_color=(0.08, 0.10, 0.14, 0.45),
        )
        root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        with root.canvas.before:
            Color(*COLORS["surface_solid"])
            bg = RoundedRectangle(radius=[SIZES["large_radius"]])
        root.bind(pos=lambda *a: setattr(bg, "pos", root.pos),
                  size=lambda *a: setattr(bg, "size", root.size))

        title = Label(
            text="Выберите",
            color=COLORS["muted"],
            font_size=dp(13),
            font_name=FONT_NAME,
            size_hint_y=None,
            height=dp(24),
            halign="left",
        )
        title.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        root.add_widget(title)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        lst = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4))
        lst.bind(minimum_height=lst.setter("height"))

        def pick(val):
            self.text = val
            modal.dismiss()
            if self.on_select:
                self.on_select(self, val)

        for v in self.values:
            lst.add_widget(_OptionRow(v, pick, selected=(v == self.text)))
        scroll.add_widget(lst)
        root.add_widget(scroll)
        modal.add_widget(root)
        modal.opacity = 0
        modal.open()
        Animation(opacity=1, duration=0.22, t="out_cubic").start(modal)
