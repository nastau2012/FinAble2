from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.properties import ListProperty, NumericProperty
from kivy.metrics import dp

from ui.theme import COLORS, SIZES, FONT_NAME


class RoundedInput(TextInput):
    bg_color = ListProperty(COLORS["surface"])
    radius = NumericProperty(SIZES["radius"])

    def __init__(self, **kwargs):
        kwargs["background_normal"] = ""
        kwargs["background_active"] = ""
        kwargs["background_color"] = (0, 0, 0, 0)
        kwargs["foreground_color"] = COLORS["text"]
        kwargs["hint_text_color"] = COLORS["muted"]
        kwargs["cursor_color"] = COLORS["primary"]
        kwargs.setdefault("font_size", dp(15))
        kwargs.setdefault("font_name", FONT_NAME)
        kwargs.setdefault("padding", [dp(16), dp(14)])
        kwargs.setdefault("multiline", False)
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", SIZES["input_height"])
        super().__init__(**kwargs)

        self.foreground_color = COLORS["text"]
        self.hint_text_color = COLORS["muted"]
        self.cursor_color = COLORS["primary"]
        self.selection_color = (*COLORS["primary"][:3], 0.25)

        if self.password:
            self.password_mask = "•"

        with self.canvas.before:
            self.fill_color = Color(*self.bg_color)
            self.rect = RoundedRectangle(radius=[self.radius])
            self.outline_color = Color(*COLORS["border"])
            self.outline = Line(
                rounded_rectangle=(0, 0, 100, 100, self.radius),
                width=1.2,
            )

        self.bind(
            pos=self.update_canvas,
            size=self.update_canvas,
            radius=self.update_canvas,
            bg_color=self.update_color,
            focus=self.update_focus,
        )

    def update_canvas(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.outline.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self.radius
        )

    def update_color(self, *args):
        self.fill_color.rgba = self.bg_color

    def update_focus(self, *args):
        if self.focus:
            self.outline_color.rgba = COLORS["primary"]
            self.fill_color.rgba = COLORS["primary_light"]
        else:
            self.outline_color.rgba = COLORS["border"]
            self.fill_color.rgba = self.bg_color


def create_input(hint, password=False, multiline=False, input_type="text"):
    return RoundedInput(
        hint_text=hint,
        password=password,
        multiline=multiline,
        input_type=input_type,
    )
