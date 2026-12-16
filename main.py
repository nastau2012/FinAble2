import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ui.theme import COLORS, SIZES, FONT_NAME  # noqa: F401

from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
from kivy.utils import platform
from kivy.graphics import Color, Rectangle

from finable.database import Database
from ui.screens.auth import AuthScreen
from ui.screens.home import HomeScreen
from ui.screens.transactions import TransactionsScreen
from ui.screens.add_transaction import AddTransactionScreen
from ui.screens.budget import BudgetScreen
from ui.screens.analytics import AnalyticsScreen
from ui.screens.categories import CategoriesScreen
from ui.screens.settings import SettingsScreen
from ui.components.navigation import NavigationBar
from ui.screens.base import BaseScreen
from ui.transitions import transition_for


class FinAbleScreenManager(ScreenManager):
    def switch_to(self, name, **kwargs):
        if name == self.current:
            return
        self.transition = transition_for(self.current, name)
        self.current = name


class FinAbleApp(App):
    title = "FinAble"

    def build(self):
        # Phone-like frame comfortable on a laptop before APK
        if platform not in ("android", "ios"):
            # ~9:19 phone aspect, readable on 1080p/1440p laptops
            Window.size = (420, 820)
            Window.minimum_width = 360
            Window.minimum_height = 640
            Window.clearcolor = COLORS["background"]

        db_path = os.path.join(self.user_data_dir, "finable.db")
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.db = Database(db_path)
        self.user_id = None
        self.currency = "BYN"
        self.nav_bar = None

        self.root_box = FloatLayout()
        with self.root_box.canvas.before:
            Color(*COLORS["background"])
            self._bg = Rectangle()
        self.root_box.bind(
            pos=lambda *a: setattr(self._bg, "pos", self.root_box.pos),
            size=lambda *a: setattr(self._bg, "size", self.root_box.size),
        )

        self.sm = FinAbleScreenManager(
            transition=FadeTransition(duration=0.12),
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        self.nav_bar = NavigationBar(
            active_screen="home",
            on_change=self._on_nav_change,
            size_hint=(1, None),
            height=SIZES["nav_height"],
            pos_hint={"x": 0, "y": 0},
        )
        self.nav_bar.opacity = 0
        self.nav_bar.disabled = True

        self.sm.add_widget(AuthScreen(name="auth"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(TransactionsScreen(name="transactions"))
        self.sm.add_widget(AddTransactionScreen(name="add_transaction"))
        self.sm.add_widget(BudgetScreen(name="budget"))
        self.sm.add_widget(AnalyticsScreen(name="analytics"))
        self.sm.add_widget(CategoriesScreen(name="categories"))
        self.sm.add_widget(SettingsScreen(name="settings"))
        self.sm.current = "auth"

        self.root_box.add_widget(self.sm)
        self.root_box.add_widget(self.nav_bar)

        self.sm.bind(current=lambda *a: self.sync_navigation(self.sm.current))
        self.sync_navigation(self.sm.current)
        return self.root_box

    def _on_nav_change(self, target):
        if self.sm.current == target:
            return
        self.sm.transition = transition_for(self.sm.current, target)
        self.sm.current = target

    def sync_navigation(self, screen_name):
        if self.nav_bar is None:
            return
        show = screen_name in BaseScreen.NAV_SCREENS
        self.nav_bar.opacity = 1 if show else 0
        self.nav_bar.disabled = not show
        if show:
            # categories opened from settings — keep "Ещё" highlighted
            active = "settings" if screen_name == "categories" else screen_name
            self.nav_bar.set_active(active)



if __name__ == "__main__":
    FinAbleApp().run()
