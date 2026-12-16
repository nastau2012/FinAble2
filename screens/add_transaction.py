from datetime import date

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.rounded_input import create_input
from ui.components.dropdown import StyledSelect
from ui.components.datepicker import DatePickerField
from ui.theme import COLORS, FONT_NAME


def _field_label(text):
    lab = Label(
        text=text,
        color=COLORS["text_secondary"],
        font_size=dp(12),
        font_name=FONT_NAME,
        size_hint_y=None,
        height=dp(18),
        halign="left",
        valign="middle",
    )
    lab.bind(size=lambda i, v: setattr(i, "text_size", v))
    return lab


class AddTransactionScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(
            title="Новая операция",
            screen_name="add_transaction",
            show_navigation=False,
            **kwargs,
        )
        self.kind = "expense"

    def on_pre_enter(self, *args):
        self.clear_content()
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        page = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=[0, dp(4), 0, dp(12)],
            size_hint_y=None,
        )
        page.bind(minimum_height=page.setter("height"))

        card = GlassCard(padding=dp(18), spacing=dp(10), size_hint_y=None, height=dp(420))

        card.add_widget(_field_label("Тип операции"))
        self.kind_select = StyledSelect(
            values=["Расход", "Доход"],
            text="Расход" if self.kind == "expense" else "Доход",
            on_select=self._on_kind_change,
        )
        card.add_widget(self.kind_select)

        card.add_widget(_field_label("Сумма"))
        self.amount_input = create_input("0.00", input_type="number")
        self.amount_input.input_filter = "float"
        card.add_widget(self.amount_input)

        card.add_widget(_field_label("Категория"))
        self.category_select = StyledSelect(values=[], text="", on_select=None)
        card.add_widget(self.category_select)
        self._load_categories()

        card.add_widget(_field_label("Дата"))
        self.date_field = DatePickerField(value=date.today())
        card.add_widget(self.date_field)

        card.add_widget(_field_label("Комментарий"))
        self.comment_input = create_input("Необязательно")
        card.add_widget(self.comment_input)

        page.add_widget(card)

        btns = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(52))
        btns.add_widget(create_button("Отмена", self._cancel, "secondary"))
        btns.add_widget(create_button("Сохранить", self._save, "primary"))
        page.add_widget(btns)

        hint = Label(
            text="После сохранения вернёмся к списку операций",
            color=COLORS["muted"],
            font_size=dp(11),
            font_name=FONT_NAME,
            size_hint_y=None,
            height=dp(20),
            halign="center",
        )
        hint.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        page.add_widget(hint)

        scroll.add_widget(page)
        self.add_content(scroll)

    def _on_kind_change(self, widget, text):
        self.kind = "income" if text == "Доход" else "expense"
        self._load_categories()

    def _load_categories(self):
        names = self.app.db.category_names(self.app.user_id, self.kind)
        if not names:
            names = ["Без категории"]
        self.category_select.set_values(names, keep_text=False)

    def _cancel(self):
        self.go_to("transactions")

    def _save(self):
        raw = self.amount_input.text.strip().replace(",", ".")
        try:
            amount = float(raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            self.show_message("Ошибка", "Введите корректную положительную сумму.")
            return

        day = self.date_field.value.isoformat()
        category = self.category_select.text or "Без категории"
        comment = self.comment_input.text.strip() or None

        self.app.db.add_transaction(
            self.app.user_id,
            amount,
            day,
            category,
            self.kind,
            comment,
        )
        self.go_to("transactions")
