from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.properties import ListProperty, NumericProperty
from kivy.metrics import dp

from ui.theme import COLORS, SIZES


class GlassCard(BoxLayout):
    """Soft card with light shadow and border."""

    bg_color = ListProperty(list(COLORS["glass"]))
    radius = NumericProperty(SIZES["large_radius"])
    border_color = ListProperty(list(COLORS["glass_border"]))

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", SIZES["card_padding"])
        kwargs.setdefault("spacing", SIZES["spacing_sm"])
        super().__init__(**kwargs)

        with self.canvas.before:
            self.shadow_color = Color(*COLORS["shadow"])
            self.shadow = RoundedRectangle(radius=[self.radius])
            self.fill_color = Color(*self.bg_color)
            self.rect = RoundedRectangle(radius=[self.radius])

        with self.canvas.after:
            self.outline_color = Color(*self.border_color)
            self.outline = Line(
                rounded_rectangle=(0, 0, 100, 100, self.radius),
                width=1.0,
            )

        self.bind(
            pos=self._update,
            size=self._update,
            radius=self._update,
            bg_color=self._update_color,
            border_color=self._update_border,
        )

    def _update(self, *args):
        offset = dp(2)
        self.shadow.pos = (self.x, self.y - offset)
        self.shadow.size = (self.width, self.height)
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.outline.rounded_rectangle = (
            self.x + 0.5, self.y + 0.5, self.width - 1, self.height - 1, self.radius
        )

    def _update_color(self, *args):
        self.fill_color.rgba = self.bg_color

    def _update_border(self, *args):
        self.outline_color.rgba = self.border_color
