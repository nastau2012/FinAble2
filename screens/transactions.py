from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.theme import COLORS


class TransactionsScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Операции", screen_name="transactions", **kwargs)
        self.filter_kind = "all"

    def on_pre_enter(self, *args):
        self.clear_content()
        currency = getattr(self.app, "currency", "BYN") or "BYN"

        add_btn = create_button("+ Добавить операцию", self._go_add, "primary")
        self.content.add_widget(add_btn)

        filters = BoxLayout(
            orientation="horizontal",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(40),
        )
        for caption, kind in [("Все", "all"), ("Доходы", "income"), ("Расходы", "expense")]:
            btn = create_button(
                caption,
                lambda k=kind: self.set_filter(k),
                "primary" if self.filter_kind == kind else "secondary",
            )
            btn.height = dp(40)
            btn.font_size = dp(12)
            filters.add_widget(btn)
        self.content.add_widget(filters)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.tx_list = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(10)],
        )
        self.tx_list.bind(minimum_height=self.tx_list.setter("height"))
        self.scroll.add_widget(self.tx_list)
        self.content.add_widget(self.scroll)
        self.refresh(currency)

    def set_filter(self, kind):
        self.filter_kind = kind
        self.on_pre_enter()

    def refresh(self, currency=None):
        if currency is None:
            currency = getattr(self.app, "currency", "BYN") or "BYN"
        self.tx_list.clear_widgets()
        items = self.app.db.transactions(self.app.user_id)
        if self.filter_kind != "all":
            items = [x for x in items if x["kind"] == self.filter_kind]

        if not items:
            empty = GlassCard(size_hint_y=None, height=dp(90))
            empty.add_widget(
                Label(text="Операций пока нет", color=COLORS["muted"], font_size=dp(14))
            )
            self.tx_list.add_widget(empty)
            return

        for item in items:
            self.tx_list.add_widget(self._card(item, currency))

    def _card(self, item, currency):
        is_income = item["kind"] == "income"
        color = COLORS["green"] if is_income else COLORS["red"]
        sign = "+" if is_income else "−"

        card = GlassCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(76),
            padding=dp(12),
            spacing=dp(8),
        )
        details = BoxLayout(orientation="vertical", spacing=dp(2))
        name = Label(
            text=item["category"],
            color=COLORS["text"],
            font_size=dp(14),
            bold=True,
            halign="left",
            size_hint_y=None,
            height=dp(22),
        )
        name.bind(size=lambda i, v: setattr(i, "text_size", v))
        details.add_widget(name)

        meta = f"{item['date']}"
        if item["comment"]:
            meta += f"  ·  {item['comment'][:24]}"
        meta_lbl = Label(
            text=meta,
            color=COLORS["muted"],
            font_size=dp(11),
            halign="left",
            size_hint_y=None,
            height=dp(18),
        )
        meta_lbl.bind(size=lambda i, v: setattr(i, "text_size", v))
        details.add_widget(meta_lbl)
        card.add_widget(details)

        right = BoxLayout(orientation="vertical", size_hint_x=None, width=dp(110), spacing=dp(4))
        amount = Label(
            text=f"{sign}{item['amount']:.2f}",
            color=color,
            font_size=dp(14),
            bold=True,
            halign="right",
            size_hint_y=None,
            height=dp(22),
        )
        amount.bind(size=lambda i, v: setattr(i, "text_size", v))
        right.add_widget(amount)

        del_btn = create_button("Удалить", lambda tid=item["id"]: self._confirm_delete(tid), "danger")
        del_btn.height = dp(28)
        del_btn.font_size = dp(11)
        right.add_widget(del_btn)
        card.add_widget(right)
        return card

    def _confirm_delete(self, tid):
        content = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        content.add_widget(
            Label(
                text="Удалить эту операцию?",
                color=COLORS["text"],
                font_size=dp(14),
            )
        )
        popup = Popup(
            title="Подтверждение",
            content=content,
            size_hint=(0.85, None),
            height=dp(180),
            separator_color=COLORS["border"],
        )
        btns = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(44))
        btns.add_widget(create_button("Отмена", popup.dismiss, "secondary"))
        btns.add_widget(
            create_button(
                "Удалить",
                lambda: self._do_delete(tid, popup),
                "danger",
            )
        )
        content.add_widget(btns)
        popup.open()

    def _do_delete(self, tid, popup):
        self.app.db.delete_transaction(tid, self.app.user_id)
        popup.dismiss()
        self.refresh()

    def _go_add(self):
        self.go_to("add_transaction")
