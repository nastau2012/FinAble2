"""Simple month calendar date picker."""

from datetime import date
from calendar import monthrange

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.metrics import dp
from kivy.animation import Animation

from ui.theme import COLORS, SIZES, FONT_NAME, FONT_BOLD
from ui.components.rounded_button import create_button


MONTHS_RU = [
    "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]
WD = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


class _NavBtn(ButtonBehavior, BoxLayout):
    def __init__(self, symbol, callback, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("size", (dp(44), dp(44)))
        kwargs.setdefault("padding", [0, 0, 0, 0])
        super().__init__(**kwargs)
        self._cb = callback
        with self.canvas.before:
            Color(*COLORS["primary_light"])
            self._bg = RoundedRectangle(radius=[dp(12)])
            Color(*COLORS["primary"])
            self._outline = Line(width=1.1)
        self.bind(pos=self._u, size=self._u)
        lab = Label(
            text=symbol,
            color=COLORS["primary_dark"],
            font_size=dp(22),
            font_name=FONT_BOLD,
            bold=True,
            halign="center",
            valign="middle",
        )
        lab.bind(size=lambda i, v: setattr(i, "text_size", v))
        self.add_widget(lab)

    def _u(self, *a):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._outline.rounded_rectangle = (
            self.x + 0.5, self.y + 0.5, self.width - 1, self.height - 1, dp(12)
        )

    def on_release(self):
        if self._cb:
            self._cb()


class _DayCell(ButtonBehavior, Label):
    def __init__(self, day, selected, on_pick, in_month=True, **kwargs):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(38))
        super().__init__(**kwargs)
        self.day = day
        self.on_pick = on_pick
        self.text = str(day) if day else ""
        self.font_name = FONT_BOLD if selected else FONT_NAME
        self.font_size = dp(14)
        self.bold = selected
        self.halign = "center"
        self.valign = "middle"
        if not day:
            self.color = (0, 0, 0, 0)
        elif selected:
            self.color = COLORS["white"]
        elif in_month:
            self.color = COLORS["text"]
        else:
            self.color = COLORS["muted"]
        with self.canvas.before:
            if selected and day:
                self._c = Color(*COLORS["primary"])
            else:
                self._c = Color(0, 0, 0, 0)
            self._r = RoundedRectangle(radius=[dp(10)])
        self.bind(pos=self._u, size=self._u)
        self.bind(size=lambda i, v: setattr(i, "text_size", v))

    def _u(self, *a):
        pad = dp(3)
        self._r.pos = (self.x + pad, self.y + pad)
        self._r.size = (self.width - 2 * pad, self.height - 2 * pad)

    def on_release(self):
        if self.day and self.on_pick:
            self.on_pick(self.day)



class _CalendarIcon(Widget):
    """Simple calendar glyph drawn with canvas."""

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("size", (dp(28), dp(28)))
        super().__init__(**kwargs)
        with self.canvas:
            self._col = Color(*COLORS["primary"])
            self._body = RoundedRectangle(radius=[dp(4)])
            self._top = RoundedRectangle(radius=[dp(3)])
            # three day dots
            self._d1 = RoundedRectangle(radius=[dp(1)])
            self._d2 = RoundedRectangle(radius=[dp(1)])
            self._d3 = RoundedRectangle(radius=[dp(1)])
            self._ring = Line(width=1.2)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *a):
        x, y = self.x + dp(4), self.y + dp(4)
        w, h = self.width - dp(8), self.height - dp(8)
        # body
        self._body.pos = (x, y)
        self._body.size = (w, h * 0.72)
        # header bar
        self._top.pos = (x, y + h * 0.55)
        self._top.size = (w, h * 0.35)
        # outline
        self._ring.rounded_rectangle = (x, y, w, h * 0.9, dp(4))
        # dots (days)
        dot = dp(3)
        cy = y + h * 0.22
        for i, d in enumerate((self._d1, self._d2, self._d3)):
            d.pos = (x + dp(4) + i * (dot + dp(3)), cy)
            d.size = (dot, dot)


class DatePickerField(ButtonBehavior, BoxLayout):
    def __init__(self, value=None, on_change=None, **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", SIZES["input_height"])
        kwargs.setdefault("padding", [dp(16), 0, dp(12), 0])
        super().__init__(**kwargs)
        self.value = value or date.today()
        self.on_change = on_change

        with self.canvas.before:
            self._fill = Color(*COLORS["surface"])
            self._rect = RoundedRectangle(radius=[SIZES["radius"]])
            self._out_c = Color(*COLORS["border"])
            self._out = Line(width=1.2)
        self.bind(pos=self._upd, size=self._upd)

        self._label = Label(
            text=self.value.isoformat(),
            color=COLORS["text"],
            font_size=dp(15),
            font_name=FONT_NAME,
            halign="left",
            valign="middle",
        )
        self._label.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
        self.add_widget(self._label)

        self.add_widget(_CalendarIcon())

    def _upd(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._out.rounded_rectangle = (
            self.x, self.y, self.width, self.height, SIZES["radius"]
        )

    def set_date(self, d: date):
        self.value = d
        self._label.text = d.isoformat()
        if self.on_change:
            self.on_change(d)

    def on_release(self):
        self.open_calendar()

    def open_calendar(self):
        modal = ModalView(
            size_hint=(0.9, None),
            height=dp(440),
            auto_dismiss=True,
            background="",
            background_color=(0, 0, 0, 0),
            overlay_color=(0.08, 0.10, 0.14, 0.45),
        )
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        with root.canvas.before:
            Color(*COLORS["surface_solid"])
            bg = RoundedRectangle(radius=[SIZES["large_radius"]])
        root.bind(pos=lambda *a: setattr(bg, "pos", root.pos),
                  size=lambda *a: setattr(bg, "size", root.size))

        state = {"year": self.value.year, "month": self.value.month}

        header = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        title = Label(
            text="",
            color=COLORS["text"],
            font_size=dp(16),
            font_name=FONT_BOLD,
            bold=True,
            halign="center",
            valign="middle",
        )
        title.bind(size=lambda i, v: setattr(i, "text_size", v))

        def refresh_title():
            title.text = f"{MONTHS_RU[state['month']]} {state['year']}"

        def shift(delta):
            m = state["month"] + delta
            y = state["year"]
            if m < 1:
                m, y = 12, y - 1
            elif m > 12:
                m, y = 1, y + 1
            state["month"], state["year"] = m, y
            rebuild_grid()
            refresh_title()

        header.add_widget(_NavBtn("‹", lambda: shift(-1)))
        header.add_widget(title)
        header.add_widget(_NavBtn("›", lambda: shift(1)))
        root.add_widget(header)
        refresh_title()

        wd = GridLayout(cols=7, size_hint_y=None, height=dp(28), spacing=dp(2))
        for w in WD:
            wd.add_widget(Label(
                text=w, color=COLORS["muted"], font_size=dp(12), font_name=FONT_NAME
            ))
        root.add_widget(wd)

        grid_wrap = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(250))
        root.add_widget(grid_wrap)

        def pick_day(day):
            d = date(state["year"], state["month"], day)
            self.set_date(d)
            modal.dismiss()

        def rebuild_grid():
            grid_wrap.clear_widgets()
            grid = GridLayout(cols=7, spacing=dp(2), size_hint_y=None, height=dp(250))
            first_wd = date(state["year"], state["month"], 1).weekday()
            days = monthrange(state["year"], state["month"])[1]
            for _ in range(first_wd):
                grid.add_widget(_DayCell(0, False, None, in_month=False))
            for d in range(1, days + 1):
                sel = (
                    self.value.year == state["year"]
                    and self.value.month == state["month"]
                    and self.value.day == d
                )
                grid.add_widget(_DayCell(d, sel, pick_day, in_month=True))
            total = first_wd + days
            for _ in range((7 - total % 7) % 7):
                grid.add_widget(_DayCell(0, False, None, in_month=False))
            grid_wrap.add_widget(grid)

        rebuild_grid()

        today_btn = create_button(
            "Сегодня",
            lambda: (self.set_date(date.today()), modal.dismiss()),
            "primary",
        )
        today_btn.height = dp(48)
        root.add_widget(today_btn)

        modal.add_widget(root)
        modal.opacity = 0
        modal.open()
        Animation(opacity=1, duration=0.22, t="out_cubic").start(modal)
