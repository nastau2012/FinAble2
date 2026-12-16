from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.properties import ListProperty, NumericProperty
from kivy.metrics import dp
from kivy.animation import Animation

from ui.theme import COLORS, SIZES, FONT_BOLD


class RoundedButton(Button):
    bg_color = ListProperty(COLORS["primary"])
    text_color = ListProperty(COLORS["white"])
    radius = NumericProperty(SIZES["radius"])

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("color", self.text_color)
        kwargs.setdefault("font_size", dp(15))
        kwargs.setdefault("bold", True)
        kwargs.setdefault("font_name", FONT_BOLD)
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", SIZES["button_height"])
        super().__init__(**kwargs)

        self.halign = "center"
        self.valign = "middle"

        with self.canvas.before:
            self.fill_color = Color(*self.bg_color)
            self.rect = RoundedRectangle(radius=[self.radius])

        with self.canvas.after:
            self.border_color = Color(1, 1, 1, 0.25)
            self.outline = Line(
                rounded_rectangle=(0, 0, 100, 100, self.radius),
                width=1,
            )

        self.bind(
            pos=self.update_canvas,
            size=self.update_canvas,
            radius=self.update_canvas,
            bg_color=self.update_color,
            text_color=self.update_text_color,
            state=self.animate_button,
        )

    def update_canvas(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.outline.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self.radius
        )

    def update_color(self, *args):
        if self.state == "normal":
            self.fill_color.rgba = self.bg_color

    def update_text_color(self, *args):
        self.color = self.text_color

    def animate_button(self, *args):
        Animation.cancel_all(self.fill_color, "rgba")
        if self.state == "down":
            target = [
                self.bg_color[0] * 0.88,
                self.bg_color[1] * 0.88,
                self.bg_color[2] * 0.88,
                self.bg_color[3],
            ]
        else:
            target = list(self.bg_color)
        Animation(rgba=target, duration=0.12, t="out_quad").start(self.fill_color)


def create_button(text, callback, button_type="primary"):
    styles = {
        "primary": {
            "bg_color": COLORS["primary"],
            "text_color": COLORS["white"],
        },
        "secondary": {
            "bg_color": COLORS["primary_light"],
            "text_color": COLORS["primary_dark"],
        },
        "danger": {
            "bg_color": COLORS["red_bg"],
            "text_color": COLORS["red"],
        },
        "ghost": {
            "bg_color": COLORS["surface_alt"],
            "text_color": COLORS["text_secondary"],
        },
    }
    style = styles.get(button_type, styles["primary"])
    button = RoundedButton(text=text, **style)
    button.bind(on_release=lambda instance: callback())
    return button
