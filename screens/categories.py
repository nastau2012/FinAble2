from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.rounded_input import create_input
from ui.components.dropdown import StyledSelect
from ui.theme import COLORS


class CategoriesScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Категории", screen_name="categories", show_navigation=True, **kwargs)
        self.filter_kind = "all"

    def on_pre_enter(self, *args):
        self.clear_content()

        back = create_button("← К настройкам", lambda: self.go_to("settings"), "ghost")
        back.height = dp(40)
        back.font_size = dp(13)
        self.content.add_widget(back)

        add_button = create_button("+ Добавить категорию", self.open_add_popup, "primary")
        self.content.add_widget(add_button)

        filters = BoxLayout(
            orientation="horizontal",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(40),
        )
        for caption, kind in [("Все", "all"), ("Доходы", "income"), ("Расходы", "expense")]:
            button = create_button(
                caption,
                lambda selected=kind: self.set_filter(selected),
                "primary" if self.filter_kind == kind else "secondary",
            )
            button.height = dp(40)
            button.font_size = dp(12)
            filters.add_widget(button)
        self.content.add_widget(filters)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.category_list = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(10)],
        )
        self.category_list.bind(minimum_height=self.category_list.setter("height"))
        self.scroll.add_widget(self.category_list)
        self.content.add_widget(self.scroll)
        self.refresh_categories()

    def set_filter(self, kind):
        self.filter_kind = kind
        self.on_pre_enter()

    def refresh_categories(self):
        self.category_list.clear_widgets()
        categories = self.app.db.categories(self.app.user_id)
        if self.filter_kind != "all":
            categories = [item for item in categories if item["kind"] == self.filter_kind]

        if not categories:
            empty_card = GlassCard(size_hint_y=None, height=dp(90))
            empty_card.add_widget(
                Label(text="Категорий пока нет", color=COLORS["muted"], font_size=dp(14))
            )
            self.category_list.add_widget(empty_card)
            return

        for item in categories:
            self.category_list.add_widget(self.create_category_card(item))

    def create_category_card(self, item):
        is_income = item["kind"] == "income"
        color = COLORS["green"] if is_income else COLORS["red"]
        category_type = "Доход" if is_income else "Расход"

        card = GlassCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(72),
            padding=dp(14),
            spacing=dp(10),
        )
        details = BoxLayout(orientation="vertical", spacing=dp(3))
        name_lbl = Label(
            text=item["name"],
            color=COLORS["text"],
            font_size=dp(14),
            bold=True,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(22),
        )
        name_lbl.bind(size=lambda i, v: setattr(i, "text_size", v))
        details.add_widget(name_lbl)
        type_lbl = Label(
            text=category_type,
            color=color,
            font_size=dp(12),
            halign="left",
            size_hint_y=None,
            height=dp(18),
        )
        type_lbl.bind(size=lambda i, v: setattr(i, "text_size", v))
        details.add_widget(type_lbl)
        card.add_widget(details)

        limit = item["limit_amount"]
        if limit is not None:
            card.add_widget(
                Label(
                    text=f"Лимит\n{limit:.2f}",
                    color=COLORS["muted"],
                    font_size=dp(11),
                    size_hint_x=None,
                    width=dp(80),
                    halign="right",
                )
            )
        return card

    def open_add_popup(self):
        from kivy.uix.modalview import ModalView
        from kivy.graphics import Color, RoundedRectangle
        from ui.theme import SIZES

        content = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=dp(16),
        )
        with content.canvas.before:
            Color(*COLORS["surface_solid"])
            rect = RoundedRectangle(radius=[SIZES["large_radius"]])
        content.bind(
            pos=lambda *a: setattr(rect, "pos", content.pos),
            size=lambda *a: setattr(rect, "size", content.size),
        )

        title = Label(
            text="Новая категория",
            color=COLORS["text"],
            font_size=dp(16),
            bold=True,
            size_hint_y=None,
            height=dp(28),
            halign="left",
        )
        title.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        content.add_widget(title)

        name_input = create_input("Название категории")
        type_select = StyledSelect(values=["Расход", "Доход"], text="Расход")
        limit_input = create_input("Лимит расходов (необязательно)")
        content.add_widget(name_input)
        content.add_widget(type_select)
        content.add_widget(limit_input)

        modal = ModalView(
            size_hint=(0.9, None),
            height=dp(340),
            auto_dismiss=True,
            background="",
            background_color=(0, 0, 0, 0),
            overlay_color=(0.08, 0.10, 0.14, 0.45),
        )
        buttons = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        buttons.add_widget(create_button("Отмена", modal.dismiss, "secondary"))
        buttons.add_widget(
            create_button(
                "Сохранить",
                lambda: self.save_category(
                    name_input.text, type_select.text, limit_input.text, modal
                ),
                "primary",
            )
        )
        content.add_widget(buttons)
        modal.add_widget(content)
        modal.open()

    def save_category(self, name, category_type, limit, popup):
        name = name.strip()
        if not name:
            self.show_message("Ошибка", "Введите название категории.")
            return
        if len(name) > 30:
            self.show_message("Ошибка", "Название не должно превышать 30 символов.")
            return

        kind = "income" if category_type == "Доход" else "expense"
        limit_amount = None
        if limit.strip():
            try:
                limit_amount = float(limit.strip().replace(",", "."))
                if limit_amount <= 0:
                    raise ValueError
                if kind == "income":
                    self.show_message("Ошибка", "Лимит можно указать только для расходов.")
                    return
            except ValueError:
                self.show_message("Ошибка", "Введите корректный положительный лимит.")
                return

        existing = self.app.db.category_names(self.app.user_id, kind)
        if name.lower() in [item.lower() for item in existing]:
            self.show_message("Ошибка", "Такая категория уже существует.")
            return

        self.app.db.add_category(self.app.user_id, name, kind, limit_amount)
        popup.dismiss()
        self.refresh_categories()
