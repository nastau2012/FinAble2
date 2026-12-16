from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse
from kivy.metrics import dp
from datetime import date

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.theme import COLORS, FONT_NAME, FONT_BOLD
from ui.transitions import animate_card_in
from kivy.clock import Clock


def _lbl(text, **kw):
    defaults = dict(
        halign="left",
        valign="middle",
        shorten=True,
        shorten_from="right",
        size_hint_y=None,
        font_name=FONT_NAME,
    )
    defaults.update(kw)
    if defaults.pop("bold", False):
        defaults["font_name"] = FONT_BOLD
        defaults["bold"] = True
    lab = Label(text=text, **defaults)
    lab.bind(size=lambda i, v: setattr(i, "text_size", (i.width, i.height)))
    return lab


class Dot(Widget):
    def __init__(self, rgba, **kwargs):
        super().__init__(size_hint=(None, None), size=(dp(10), dp(10)), **kwargs)
        with self.canvas:
            Color(*rgba)
            self._e = Ellipse()
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        self._e.pos = self.pos
        self._e.size = self.size


class HomeScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Главная", screen_name="home", **kwargs)

    def on_pre_enter(self, *args):
        self.clear_content()
        currency = getattr(self.app, "currency", "BYN") or "BYN"
        month = date.today().strftime("%Y-%m")
        month_human = date.today().strftime("%d.%m.%Y")
        summary = self.app.db.summary(self.app.user_id, month)
        recent = self.app.db.transactions(self.app.user_id, limit=8)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3), bar_color=COLORS["border"])
        page = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            padding=[0, dp(2), 0, dp(12)],
        )
        page.bind(minimum_height=page.setter("height"))

        # Greeting strip
        page.add_widget(
            _lbl(
                f"Сегодня · {month_human}",
                color=COLORS["muted"],
                font_size=dp(12),
                height=dp(18),
            )
        )

        # Balance hero
        balance_card = GlassCard(
            size_hint_y=None,
            height=dp(112),
            padding=[dp(18), dp(16)],
            spacing=dp(4),
            bg_color=(*COLORS["primary"][:3], 0.96),
            border_color=(*COLORS["primary_dark"][:3], 0.35),
        )
        balance_card.add_widget(
            _lbl(
                f"Баланс · {month}",
                color=(1, 1, 1, 0.82),
                font_size=dp(12),
                height=dp(20),
            )
        )
        bal = summary["balance"]
        balance_card.add_widget(
            _lbl(
                f"{bal:+.2f} {currency}",
                color=COLORS["white"],
                font_size=dp(30),
                bold=True,
                height=dp(42),
            )
        )
        hint = "В плюсе за месяц" if bal >= 0 else "Расходы превышают доходы"
        balance_card.add_widget(
            _lbl(hint, color=(1, 1, 1, 0.7), font_size=dp(11), height=dp(18))
        )
        page.add_widget(balance_card)

        # Income / Expense
        summary_cards = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(96))
        summary_cards.add_widget(
            self._make_summary_card(
                "Доходы", summary["income"], currency, COLORS["green"], COLORS["green_bg"]
            )
        )
        summary_cards.add_widget(
            self._make_summary_card(
                "Расходы", summary["expense"], currency, COLORS["red"], COLORS["red_bg"]
            )
        )
        page.add_widget(summary_cards)

        # Quick actions
        actions = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(50))
        add_income = create_button("+ Доход", lambda: self._go_add("income"), "secondary")
        add_expense = create_button("+ Расход", lambda: self._go_add("expense"), "primary")
        add_income.height = dp(50)
        add_expense.height = dp(50)
        actions.add_widget(add_income)
        actions.add_widget(add_expense)
        page.add_widget(actions)

        # Section header row
        hdr = BoxLayout(size_hint_y=None, height=dp(28), spacing=dp(8))
        hdr.add_widget(
            _lbl("Последние операции", color=COLORS["text"], font_size=dp(15), bold=True, height=dp(28))
        )
        page.add_widget(hdr)

        if not recent:
            empty = GlassCard(size_hint_y=None, height=dp(100), padding=dp(18), spacing=dp(6))
            empty.add_widget(
                _lbl(
                    "Пока нет операций",
                    color=COLORS["text"],
                    font_size=dp(15),
                    bold=True,
                    height=dp(26),
                    halign="center",
                )
            )
            empty.add_widget(
                _lbl(
                    "Нажмите «+ Доход» или «+ Расход»",
                    color=COLORS["muted"],
                    font_size=dp(12),
                    height=dp(22),
                    halign="center",
                )
            )
            page.add_widget(empty)
        else:
            for item in recent:
                page.add_widget(self._make_tx_card(item, currency))

        scroll.add_widget(page)
        self.content.add_widget(scroll)

        # Staggered entrance for top cards
        def _anim(_dt):
            kids = list(page.children)[::-1]  # bottom-up stored; reverse to top-first
            delay = 0.0
            for w in kids[:5]:
                animate_card_in(w, delay=delay, offset=12)
                delay += 0.06
        Clock.schedule_once(_anim, 0.02)

    def _go_add(self, kind):
        if self.manager:
            screen = self.manager.get_screen("add_transaction")
            screen.kind = kind
            self.go_to("add_transaction")

    def _make_summary_card(self, title, amount, currency, color, bg):
        card = GlassCard(
            size_hint_y=None,
            height=dp(96),
            padding=[dp(14), dp(14)],
            spacing=dp(6),
            bg_color=(*bg[:3], 0.92),
            border_color=(*bg[:3], 0.55),
        )
        row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(18), spacing=dp(6))
        row.add_widget(Dot(color))
        row.add_widget(
            _lbl(title, color=COLORS["text_secondary"], font_size=dp(12), height=dp(18))
        )
        card.add_widget(row)
        card.add_widget(
            _lbl(
                f"{amount:.2f} {currency}",
                color=color,
                font_size=dp(17),
                bold=True,
                height=dp(30),
            )
        )
        return card

    def _make_tx_card(self, item, currency):
        is_income = item["kind"] == "income"
        color = COLORS["green"] if is_income else COLORS["red"]
        sign = "+" if is_income else "−"

        card = GlassCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(70),
            padding=[dp(14), dp(12)],
            spacing=dp(12),
        )
        # color accent bar via left dot column
        left_col = BoxLayout(orientation="vertical", size_hint_x=None, width=dp(14), padding=[0, dp(8), 0, 0])
        left_col.add_widget(Dot(color))
        card.add_widget(left_col)

        left = BoxLayout(orientation="vertical", spacing=dp(2))
        left.add_widget(
            _lbl(
                item["category"],
                color=COLORS["text"],
                font_size=dp(14),
                bold=True,
                height=dp(22),
            )
        )
        sub = item["date"]
        if item["comment"]:
            sub = f"{item['date']}  ·  {item['comment'][:24]}"
        left.add_widget(
            _lbl(sub, color=COLORS["muted"], font_size=dp(11), height=dp(18))
        )
        card.add_widget(left)

        amount_lbl = _lbl(
            f"{sign}{item['amount']:.2f} {currency}",
            color=color,
            font_size=dp(14),
            bold=True,
            height=dp(40),
            size_hint_x=None,
            width=dp(120),
            halign="right",
        )
        card.add_widget(amount_lbl)
        return card
