from datetime import date

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle
from kivy.properties import NumericProperty
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.clock import Clock

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.rounded_input import create_input
from ui.components.charts import DonutProgress
from ui.theme import COLORS, FONT_NAME, FONT_BOLD


class BudgetProgress(Widget):
    progress = NumericProperty(0.0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(14)
        with self.canvas:
            Color(*COLORS["surface_dark"])
            self.bg = RoundedRectangle(radius=[dp(7)])
            self.fg_color = Color(*COLORS["primary"])
            self.fg = RoundedRectangle(radius=[dp(7)])
        self.bind(pos=self._upd, size=self._upd, progress=self._upd)

    def _upd(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size
        ratio = max(0.0, min(1.0, self.progress))
        self.fg.pos = self.pos
        self.fg.size = (self.width * ratio, self.height)
        if ratio > 0.9:
            self.fg_color.rgba = COLORS["red"]
        elif ratio > 0.7:
            self.fg_color.rgba = COLORS["yellow"]
        else:
            self.fg_color.rgba = COLORS["primary"]


def _lbl(text, **kw):
    defaults = dict(
        halign="left",
        valign="middle",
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


class BudgetScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Бюджет", screen_name="budget", **kwargs)

    def on_pre_enter(self, *args):
        self.clear_content()
        currency = getattr(self.app, "currency", "BYN") or "BYN"
        period = date.today().strftime("%Y-%m")
        budget_row = self.app.db.budget(self.app.user_id, period)
        spent = self.app.db.month_expenses(self.app.user_id, period)
        limit = float(budget_row["limit_amount"]) if budget_row else 0.0
        left = max(0.0, limit - spent)
        ratio = (spent / limit) if limit > 0 else 0.0

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        page = BoxLayout(
            orientation="vertical",
            spacing=dp(14),
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(12)],
        )
        page.bind(minimum_height=page.setter("height"))

        status = GlassCard(size_hint_y=None, height=dp(310), padding=[dp(20), dp(16)], spacing=dp(6))
        status.add_widget(
            _lbl(
                f"Месяц {period}",
                color=COLORS["muted"],
                font_size=dp(13),
                height=dp(22),
                halign="center",
            )
        )

        donut = DonutProgress(progress=0.0, size_hint_x=1)
        donut.height = dp(180)
        status.add_widget(donut)
        target = ratio if limit > 0 else 0.0
        Clock.schedule_once(
            lambda dt: Animation(progress=target, duration=0.85, t="out_cubic").start(donut),
            0.05,
        )

        if limit > 0:
            status.add_widget(
                _lbl(
                    f"{min(100, ratio * 100):.0f}%",
                    color=COLORS["text"],
                    font_size=dp(26),
                    bold=True,
                    height=dp(34),
                    halign="center",
                )
            )
            status.add_widget(
                _lbl(
                    f"Потрачено {spent:.2f} из {limit:.2f} {currency}",
                    color=COLORS["text_secondary"],
                    font_size=dp(13),
                    height=dp(24),
                    halign="center",
                )
            )
            status.add_widget(
                _lbl(
                    f"Осталось: {left:.2f} {currency}",
                    color=COLORS["primary"] if left > 0 else COLORS["red"],
                    font_size=dp(13),
                    bold=True,
                    height=dp(22),
                    halign="center",
                )
            )
            status.add_widget(BudgetProgress(progress=ratio))
        else:
            status.add_widget(
                _lbl(
                    f"Потрачено: {spent:.2f} {currency}",
                    color=COLORS["text"],
                    font_size=dp(15),
                    bold=True,
                    height=dp(26),
                    halign="center",
                )
            )
            status.add_widget(
                _lbl(
                    "Задайте лимит — кольцо заполнится",
                    color=COLORS["muted"],
                    font_size=dp(13),
                    height=dp(24),
                    halign="center",
                )
            )
        page.add_widget(status)

        form = GlassCard(size_hint_y=None, height=dp(172), padding=dp(16), spacing=dp(12))
        form.add_widget(
            _lbl(
                "Месячный лимит",
                color=COLORS["text"],
                font_size=dp(15),
                bold=True,
                height=dp(26),
            )
        )
        self.limit_input = create_input("Сумма лимита")
        if limit > 0:
            self.limit_input.text = f"{limit:.2f}"
        form.add_widget(self.limit_input)
        form.add_widget(create_button("Сохранить лимит", self._save_budget, "primary"))
        page.add_widget(form)

        scroll.add_widget(page)
        self.content.add_widget(scroll)

    def _save_budget(self):
        raw = self.limit_input.text.strip().replace(",", ".")
        try:
            amount = float(raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            self.show_message("Ошибка", "Введите корректную положительную сумму.")
            return
        period = date.today().strftime("%Y-%m")
        self.app.db.set_budget(self.app.user_id, period, amount)
        self.show_message("Готово", f"Лимит {amount:.2f} сохранён.")
        self.on_pre_enter()
