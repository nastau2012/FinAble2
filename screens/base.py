from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.clock import Clock

from ui.theme import COLORS, SIZES, FONT_NAME, FONT_BOLD
from ui.components.rounded_button import create_button
from ui.transitions import transition_for, animate_content_in


class BaseScreen(Screen):
    """Content-only. Shared nav overlays at app root (FloatLayout)."""

    NAV_SCREENS = {"home", "transactions", "budget", "analytics", "settings", "categories"}

    def __init__(
        self,
        title="",
        screen_name="",
        show_navigation=True,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.app = App.get_running_app()
        self.screen_name = screen_name
        self.show_navigation = show_navigation
        self.navigation = None

        with self.canvas.before:
            Color(*COLORS["background"])
            self.background = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_background, size=self.update_background)

        bottom = SIZES["nav_height"] + dp(8) if show_navigation else dp(10)
        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=[dp(16), dp(12), dp(16), bottom],
            spacing=dp(10),
        )
        self.add_widget(self.root_layout)

        self.title_label = Label(
            text=title,
            color=COLORS["text"],
            font_size=dp(22),
            font_name=FONT_BOLD,
            bold=True,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(36),
            shorten=True,
            shorten_from="right",
        )
        self.title_label.bind(
            size=lambda i, v: setattr(i, "text_size", (i.width, i.height))
        )
        self.root_layout.add_widget(self.title_label)

        self.content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=1,
        )
        self.root_layout.add_widget(self.content)

    def update_background(self, *args):
        self.background.pos = self.pos
        self.background.size = self.size

    def on_enter(self, *args):
        app = self.app
        if hasattr(app, "sync_navigation") and getattr(app, "nav_bar", None) is not None:
            app.sync_navigation(self.screen_name)
        Clock.schedule_once(lambda dt: animate_content_in(self.content), 0)

    def go_to(self, screen):
        if not self.manager:
            return
        if self.manager.current == screen:
            return
        from_name = self.manager.current
        self.manager.transition = transition_for(from_name, screen)
        self.manager.current = screen

    def change_screen(self, screen):
        self.go_to(screen)

    def add_content(self, widget):
        self.content.add_widget(widget)

    def clear_content(self):
        self.content.clear_widgets()

    def set_title(self, title):
        self.title_label.text = title

    def show_message(self, title, message):
        from kivy.uix.modalview import ModalView
        from kivy.graphics import Color, RoundedRectangle
        from ui.theme import SIZES

        modal = ModalView(
            size_hint=(0.88, None),
            height=dp(200),
            auto_dismiss=True,
            background="",
            background_color=(0, 0, 0, 0),
            overlay_color=(0.08, 0.10, 0.14, 0.45),
        )
        box = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=dp(18),
        )
        with box.canvas.before:
            Color(*COLORS["surface_solid"])
            rect = RoundedRectangle(radius=[SIZES["large_radius"]])
        def _u(*a):
            rect.pos = box.pos
            rect.size = box.size
        box.bind(pos=_u, size=_u)

        t = Label(
            text=title,
            color=COLORS["text"],
            font_size=dp(16),
            font_name=FONT_BOLD,
            bold=True,
            size_hint_y=None,
            height=dp(28),
            halign="left",
        )
        t.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        box.add_widget(t)

        msg = Label(
            text=message,
            color=COLORS["text_secondary"],
            font_size=dp(13),
            font_name=FONT_NAME,
            halign="left",
            valign="top",
            size_hint_y=None,
            height=dp(60),
        )
        msg.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        box.add_widget(msg)

        close_btn = create_button("Понятно", modal.dismiss, "primary")
        close_btn.height = dp(46)
        box.add_widget(close_btn)
        modal.add_widget(box)
        modal.open()

