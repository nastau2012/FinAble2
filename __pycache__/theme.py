from kivy.metrics import dp
from kivy.core.text import LabelBase
import os

_FONT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "fonts",
)
_REG = os.path.join(_FONT_DIR, "Nunito-Regular.ttf")
_BOLD = os.path.join(_FONT_DIR, "Nunito-Bold.ttf")
_SEMI = os.path.join(_FONT_DIR, "Nunito-SemiBold.ttf")

FONT_NAME = "Nunito"
FONT_BOLD = "Nunito"

def _register_fonts():
    global FONT_NAME, FONT_BOLD
    if os.path.exists(_REG):
        try:
            LabelBase.register(
                name="Nunito",
                fn_regular=_REG,
                fn_bold=_BOLD if os.path.exists(_BOLD) else _REG,
            )
            # Override default so system widgets use it
            LabelBase.register(
                name="Roboto",
                fn_regular=_REG,
                fn_bold=_BOLD if os.path.exists(_BOLD) else _REG,
            )
            FONT_NAME = "Nunito"
            FONT_BOLD = "Nunito"
        except Exception:
            FONT_NAME = "Roboto"
            FONT_BOLD = "Roboto"
    else:
        FONT_NAME = "Roboto"
        FONT_BOLD = "Roboto"

_register_fonts()


COLORS = {
    "background": (0.945, 0.950, 0.965, 1),
    "surface": (1.0, 1.0, 1.0, 0.97),
    "surface_solid": (1.0, 1.0, 1.0, 1),
    "surface_alt": (0.96, 0.97, 0.99, 0.98),
    "surface_dark": (0.90, 0.92, 0.96, 1),
    "glass": (1, 1, 1, 0.92),
    "glass_border": (0.86, 0.88, 0.93, 1),
    "glass_highlight": (1, 1, 1, 0.4),
    "shadow": (0.12, 0.14, 0.22, 0.10),
    "white": (1, 1, 1, 1),
    "text": (0.09, 0.11, 0.15, 1),
    "text_secondary": (0.30, 0.34, 0.42, 1),
    "muted": (0.45, 0.48, 0.55, 1),
    "primary": (0.16, 0.62, 0.56, 1),
    "primary_dark": (0.10, 0.48, 0.43, 1),
    "primary_light": (0.82, 0.93, 0.91, 1),
    "mint": (0.16, 0.62, 0.56, 1),
    "mint_light": (0.82, 0.93, 0.91, 1),
    "purple": (0.50, 0.42, 0.86, 1),
    "purple_light": (0.92, 0.90, 0.98, 1),
    "green": (0.12, 0.62, 0.42, 1),
    "green_bg": (0.86, 0.95, 0.90, 1),
    "red": (0.84, 0.26, 0.32, 1),
    "red_bg": (0.99, 0.91, 0.92, 1),
    "yellow": (0.88, 0.60, 0.18, 1),
    "yellow_bg": (0.99, 0.95, 0.88, 1),
    "border": (0.84, 0.86, 0.91, 1),
    "divider": (0.90, 0.92, 0.95, 1),
    "nav_bg": (1, 1, 1, 0.98),
    "nav_inactive": (0.42, 0.45, 0.52, 1),
}

CHART_COLORS = [
    (0.16, 0.62, 0.56, 1),
    (0.50, 0.42, 0.86, 1),
    (0.84, 0.26, 0.32, 1),
    (0.88, 0.60, 0.18, 1),
    (0.12, 0.62, 0.42, 1),
    (0.22, 0.52, 0.84, 1),
    (0.94, 0.42, 0.52, 1),
    (0.38, 0.72, 0.68, 1),
    (0.68, 0.52, 0.88, 1),
    (0.52, 0.58, 0.68, 1),
]

SIZES = {
    "small_radius": dp(12),
    "radius": dp(16),
    "large_radius": dp(20),
    "xl_radius": dp(26),
    "padding": dp(16),
    "padding_sm": dp(10),
    "spacing": dp(12),
    "spacing_sm": dp(8),
    "button_height": dp(50),
    "input_height": dp(50),
    "nav_height": dp(64),
    "card_padding": dp(16),
}


def apply_font(widget, bold=False):
    try:
        widget.font_name = FONT_BOLD if bold else FONT_NAME
    except Exception:
        pass
