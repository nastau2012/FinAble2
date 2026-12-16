from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.dropdown import StyledSelect
from ui.theme import COLORS, FONT_NAME, FONT_BOLD


CURRENCIES = ("BYN", "USD", "EUR", "RUB")


def _lbl(text, **kw):
    defaults = dict(
        halign="left",
        valign="middle",
        shorten=True,
        shorten_from="right",
        size_hint_y=None,
        font_name=FONT_NAME,
        color=COLORS["text"],
    )
    defaults.update(kw)
    if defaults.pop("bold", False):
        defaults["font_name"] = FONT_BOLD
        defaults["bold"] = True
    lab = Label(text=text, **defaults)
    lab.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
    return lab


class SettingsScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Настройки", screen_name="settings", **kwargs)

    def on_pre_enter(self, *args):
        self.clear_content()
        currency = getattr(self.app, "currency", "BYN") or "BYN"

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        page = BoxLayout(
            orientation="vertical",
            spacing=dp(14),
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(14)],
        )
        page.bind(minimum_height=page.setter("height"))

        acc = GlassCard(size_hint_y=None, height=dp(100), padding=dp(16), spacing=dp(6))
        acc.add_widget(_lbl("Аккаунт", color=COLORS["text_secondary"], font_size=dp(13), height=dp(20)))
        acc.add_widget(
            _lbl(self._get_login(), color=COLORS["text"], font_size=dp(20), bold=True, height=dp(32))
        )
        acc.add_widget(
            _lbl(
                "Данные только на этом устройстве",
                color=COLORS["text_secondary"],
                font_size=dp(13),
                height=dp(20),
            )
        )
        page.add_widget(acc)

        cur_card = GlassCard(size_hint_y=None, height=dp(150), padding=dp(16), spacing=dp(10))
        cur_card.add_widget(
            _lbl("Валюта отображения", color=COLORS["text"], font_size=dp(16), bold=True, height=dp(26))
        )
        cur_card.add_widget(
            _lbl(
                "Только подпись к суммам, без конвертации",
                color=COLORS["text_secondary"],
                font_size=dp(13),
                height=dp(20),
            )
        )
        self.currency_select = StyledSelect(
            values=list(CURRENCIES),
            text=currency,
            on_select=lambda w, t: self._on_currency(t),
        )
        cur_card.add_widget(self.currency_select)
        page.add_widget(cur_card)

        page.add_widget(
            _lbl("Разделы", color=COLORS["text_secondary"], font_size=dp(13), height=dp(20))
        )
        cat_btn = create_button("Категории доходов и расходов", self._go_categories, "secondary")
        page.add_widget(cat_btn)

        logout = create_button("Выйти из аккаунта", self._logout, "danger")
        page.add_widget(logout)

        scroll.add_widget(page)
        self.content.add_widget(scroll)

    def _get_login(self):
        try:
            with self.app.db.connect() as c:
                row = c.execute(
                    "SELECT login FROM users WHERE id=?", (self.app.user_id,)
                ).fetchone()
                return row["login"] if row else "—"
        except Exception:
            return "—"

    def _on_currency(self, text):
        self.app.currency = text
        try:
            with self.app.db.connect() as c:
                c.execute(
                    "UPDATE users SET currency=? WHERE id=?",
                    (text, self.app.user_id),
                )
        except Exception:
            pass

    def _go_categories(self):
        self.go_to("categories")

    def _logout(self):
        self.app.user_id = None
        self.app.currency = "BYN"
        self.go_to("auth")
