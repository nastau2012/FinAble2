import os

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.properties import BooleanProperty, StringProperty
from kivy.metrics import dp

from ui.theme import COLORS, SIZES, FONT_NAME

ICON_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "assets", "icons", "png",
)

# 5 пунктов — меньше переполнения подписей
NAV_ITEMS = [
    ("home", "Главная", "home.png"),
    ("transactions", "Операции", "transactions.png"),
    ("budget", "Бюджет", "budget.png"),
    ("analytics", "Отчёты", "analytics.png"),
    ("settings", "Ещё", "settings.png"),
]


class NavItem(ButtonBehavior, BoxLayout):
    active = BooleanProperty(False)
    caption = StringProperty("")
    icon_name = StringProperty("")

    def __init__(self, icon_name="", caption="", target="", on_select=None, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("spacing", dp(1))
        kwargs.setdefault("padding", [dp(2), dp(4), dp(2), dp(2)])
        kwargs.setdefault("size_hint_x", 1)
        super().__init__(**kwargs)

        self.target = target
        self.icon_name = icon_name
        self.caption = caption
        self.on_select = on_select

        with self.canvas.before:
            self.bg_color = Color(0, 0, 0, 0)
            self.bg_rect = RoundedRectangle(radius=[dp(12)])

        icon_path = os.path.join(ICON_DIR, icon_name)
        self.icon_image = Image(
            source=icon_path if os.path.exists(icon_path) else "",
            size_hint=(None, None),
            size=(dp(22), dp(22)),
            allow_stretch=True,
            keep_ratio=True,
            color=COLORS["nav_inactive"],
            # critical: no solid background from mipmaps/atlas
            mipmap=False,
        )
        icon_wrap = BoxLayout(size_hint_y=None, height=dp(24))
        icon_wrap.add_widget(BoxLayout())
        icon_wrap.add_widget(self.icon_image)
        icon_wrap.add_widget(BoxLayout())
        self.add_widget(icon_wrap)

        self.text_label = Label(
            text=caption,
            font_size=dp(9),
            font_name=FONT_NAME,
            color=COLORS["nav_inactive"],
            size_hint_y=None,
            height=dp(14),
            bold=False,
            shorten=True,
            shorten_from="right",
            halign="center",
            valign="middle",
        )
        self.text_label.bind(
            size=lambda inst, val: setattr(inst, "text_size", (inst.width, inst.height))
        )
        self.add_widget(self.text_label)

        self.bind(
            pos=self._update_canvas,
            size=self._update_canvas,
            active=self._update_style,
        )
        self._update_style()

    def _update_canvas(self, *args):
        self.bg_rect.pos = (self.x + dp(2), self.y + dp(1))
        self.bg_rect.size = (self.width - dp(4), self.height - dp(2))

    def _update_style(self, *args):
        if self.active:
            self.bg_color.rgba = COLORS["primary_light"]
            self.icon_image.color = COLORS["primary"]
            self.text_label.color = COLORS["primary"]
            self.text_label.bold = True
        else:
            self.bg_color.rgba = (0, 0, 0, 0)
            self.icon_image.color = COLORS["nav_inactive"]
            self.text_label.color = COLORS["nav_inactive"]
            self.text_label.bold = False

    def on_release(self):
        # Instant highlight feedback without opacity flicker on the whole bar
        if self.on_select:
            self.on_select(self.target)


class NavigationBar(BoxLayout):
    def __init__(self, active_screen="home", on_change=None, **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", SIZES["nav_height"])
        kwargs.setdefault("padding", [dp(6), dp(4), dp(6), dp(6)])
        kwargs.setdefault("spacing", dp(0))
        super().__init__(**kwargs)

        self.on_change = on_change
        self.items = {}

        with self.canvas.before:
            # glass nav bar
            Color(*COLORS["nav_bg"])
            self.bg = RoundedRectangle(radius=[SIZES["radius"], SIZES["radius"], 0, 0])
            Color(*COLORS["border"])
            self.top_line = Line(width=1)

        self.bind(pos=self._upd, size=self._upd)

        for name, caption, icon in NAV_ITEMS:
            item = NavItem(
                icon_name=icon,
                caption=caption,
                target=name,
                on_select=self._on_select,
            )
            item.active = name == active_screen
            self.items[name] = item
            self.add_widget(item)

    def _upd(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size
        self.top_line.points = [
            self.x, self.top - 0.5,
            self.right, self.top - 0.5,
        ]

    def _on_select(self, target):
        for name, item in self.items.items():
            item.active = name == target
        if self.on_change:
            self.on_change(target)

    def set_active(self, screen_name):
        for name, item in self.items.items():
            item.active = name == screen_name
