"""Screen transitions and entrance helpers."""

from kivy.uix.screenmanager import SlideTransition, FadeTransition, NoTransition
from kivy.animation import Animation
from kivy.metrics import dp

NAV_ORDER = ["home", "transactions", "budget", "analytics", "settings"]
MODAL_SCREENS = {"add_transaction", "categories"}


def transition_for(from_name: str, to_name: str):
    if from_name == "auth" or to_name == "auth":
        return FadeTransition(duration=0.22)

    if to_name in MODAL_SCREENS:
        return SlideTransition(direction="up", duration=0.28)
    if from_name in MODAL_SCREENS:
        return SlideTransition(direction="down", duration=0.24)

    if to_name == "categories" or from_name == "categories":
        return SlideTransition(
            direction="left" if to_name == "categories" else "right",
            duration=0.26,
        )

    if from_name in NAV_ORDER and to_name in NAV_ORDER:
        return NoTransition()

    return FadeTransition(duration=0.16)


def animate_content_in(widget, delay=0.0):
    if widget is None:
        return
    Animation.cancel_all(widget, "opacity")
    widget.opacity = 0.0
    Animation(opacity=1, duration=0.32, t="out_cubic", d=delay).start(widget)


def animate_card_in(widget, delay=0.0, offset=14):
    if widget is None:
        return
    Animation.cancel_all(widget)
    widget.opacity = 0
    try:
        y0 = widget.y
        widget.y = y0 - dp(offset)
        Animation(opacity=1, y=y0, duration=0.38, t="out_cubic", d=delay).start(widget)
    except Exception:
        Animation(opacity=1, duration=0.28, d=delay).start(widget)


def animate_list_items(widgets, start_delay=0.08, step=0.07):
    """Fade+rise items one after another."""
    delay = start_delay
    for w in widgets:
        animate_card_in(w, delay=delay, offset=10)
        delay += step
