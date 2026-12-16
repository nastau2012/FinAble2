from datetime import date
from calendar import monthrange

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.properties import NumericProperty
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.charts import PieChart, LegendRow
from ui.theme import COLORS, CHART_COLORS, FONT_NAME, FONT_BOLD
from ui.transitions import animate_list_items, animate_card_in
from kivy.clock import Clock
from kivy.animation import Animation
from finable.reports import export_excel

MONTHS_RU = [
    "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]


class CategoryProgress(Widget):
    progress = NumericProperty(0.0)

    def __init__(self, bar_color=None, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(10)
        col = bar_color or COLORS["primary"]
        with self.canvas:
            Color(*COLORS["surface_dark"])
            self.bg = RoundedRectangle(radius=[dp(5)])
            self.fg_color = Color(*col)
            self.fg = RoundedRectangle(radius=[dp(5)])
        self.bind(pos=self._upd, size=self._upd, progress=self._upd)

    def _upd(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size
        ratio = max(0.0, min(1.0, self.progress))
        self.fg.pos = self.pos
        self.fg.size = (self.width * ratio, self.height)


class _MonthNavBtn(ButtonBehavior, BoxLayout):
    def __init__(self, symbol, callback, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("size", (dp(40), dp(40)))
        super().__init__(**kwargs)
        self._cb = callback
        with self.canvas.before:
            Color(*COLORS["primary_light"])
            self._bg = RoundedRectangle(radius=[dp(10)])
        self.bind(pos=lambda *a: setattr(self._bg, "pos", self.pos) or setattr(self._bg, "size", self.size),
                  size=lambda *a: setattr(self._bg, "pos", self.pos) or setattr(self._bg, "size", self.size))
        lab = Label(text=symbol, color=COLORS["primary_dark"], font_size=dp(20),
                    font_name=FONT_BOLD, bold=True, halign="center", valign="middle")
        lab.bind(size=lambda i, v: setattr(i, "text_size", v))
        self.add_widget(lab)

    def on_release(self):
        if self._cb:
            self._cb()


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


class AnalyticsScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(title="Аналитика", screen_name="analytics", **kwargs)
        today = date.today()
        self.view_year = today.year
        self.view_month = today.month

    def on_pre_enter(self, *args):
        self._rebuild()

    def _shift_month(self, delta):
        m = self.view_month + delta
        y = self.view_year
        if m < 1:
            m, y = 12, y - 1
        elif m > 12:
            m, y = 1, y + 1
        # don't go past current month
        today = date.today()
        if y > today.year or (y == today.year and m > today.month):
            return
        self.view_year, self.view_month = y, m
        self._rebuild()

    def _rebuild(self):
        self.clear_content()
        currency = getattr(self.app, "currency", "BYN") or "BYN"
        month = f"{self.view_year:04d}-{self.view_month:02d}"
        summary = self.app.db.summary(self.app.user_id, month)
        by_cat = list(self.app.db.expenses_by_category(self.app.user_id, month) or [])
        total_exp = float(summary["expense"] or 0.0)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        page = BoxLayout(
            orientation="vertical",
            spacing=dp(14),
            size_hint_y=None,
            padding=[0, dp(4), 0, dp(16)],
        )
        page.bind(minimum_height=page.setter("height"))

        # Month switcher
        nav = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        nav.add_widget(_MonthNavBtn("‹", lambda: self._shift_month(-1)))
        title = _lbl(
            f"{MONTHS_RU[self.view_month]} {self.view_year}",
            color=COLORS["text"],
            font_size=dp(16),
            bold=True,
            height=dp(44),
            halign="center",
        )
        nav.add_widget(title)
        nav.add_widget(_MonthNavBtn("›", lambda: self._shift_month(1)))
        page.add_widget(nav)

        sum_card = GlassCard(size_hint_y=None, height=dp(136), padding=dp(16), spacing=dp(6))
        sum_card.add_widget(
            _lbl(f"Сводка за {month}", color=COLORS["muted"], font_size=dp(13), height=dp(22))
        )
        sum_card.add_widget(
            _lbl(
                f"Доходы:  {summary['income']:.2f} {currency}",
                color=COLORS["green"],
                font_size=dp(16),
                bold=True,
                height=dp(28),
            )
        )
        sum_card.add_widget(
            _lbl(
                f"Расходы: {summary['expense']:.2f} {currency}",
                color=COLORS["red"],
                font_size=dp(16),
                bold=True,
                height=dp(28),
            )
        )
        sum_card.add_widget(
            _lbl(
                f"Баланс:  {summary['balance']:+.2f} {currency}",
                color=COLORS["text"],
                font_size=dp(16),
                bold=True,
                height=dp(28),
            )
        )
        page.add_widget(sum_card)

        page.add_widget(
            _lbl(
                "Расходы по категориям",
                color=COLORS["text"],
                font_size=dp(16),
                bold=True,
                height=dp(28),
            )
        )

        chart_card = GlassCard(
            size_hint_y=None,
            height=dp(300),
            padding=[dp(20), dp(16)],
            spacing=dp(8),
        )
        pie = PieChart(height=dp(220), size_hint_x=1)
        if by_cat:
            pie.set_data(by_cat, animate=True)
        chart_card.add_widget(pie)

        if not by_cat:
            chart_card.add_widget(
                _lbl(
                    "Нет расходов за этот месяц",
                    color=COLORS["muted"],
                    font_size=dp(13),
                    height=dp(28),
                    halign="center",
                )
            )
        else:
            chart_card.add_widget(
                _lbl(
                    f"{total_exp:.2f} {currency}",
                    color=COLORS["text"],
                    font_size=dp(14),
                    bold=True,
                    height=dp(24),
                    halign="center",
                )
            )
        page.add_widget(chart_card)

        if by_cat:
            legend_card = GlassCard(
                size_hint_y=None,
                height=dp(16 + 32 * len(by_cat)),
                padding=dp(14),
                spacing=dp(4),
            )
            legend_rows = []
            for i, (name, amount) in enumerate(by_cat):
                row = LegendRow(name, amount, CHART_COLORS[i % len(CHART_COLORS)], currency)
                legend_card.add_widget(row)
                legend_rows.append(row)
            page.add_widget(legend_card)
            # Legend appears in sequence as pie draws
            Clock.schedule_once(
                lambda dt: animate_list_items(legend_rows, start_delay=0.12, step=0.09),
                0.05,
            )

            progress_cards = []
            for i, (name, amount) in enumerate(by_cat):
                ratio = (amount / total_exp) if total_exp > 0 else 0
                card = GlassCard(size_hint_y=None, height=dp(78), padding=dp(14), spacing=dp(6))
                card.opacity = 0
                row = BoxLayout(orientation="horizontal")
                row.add_widget(
                    _lbl(name, color=COLORS["text"], font_size=dp(14), bold=True, height=dp(24))
                )
                row.add_widget(
                    _lbl(
                        f"{amount:.2f} {currency}",
                        color=COLORS["text_secondary"],
                        font_size=dp(13),
                        height=dp(24),
                        size_hint_x=None,
                        width=dp(120),
                        halign="right",
                    )
                )
                card.add_widget(row)
                card.add_widget(
                    CategoryProgress(progress=ratio, bar_color=CHART_COLORS[i % len(CHART_COLORS)])
                )
                card.add_widget(
                    _lbl(
                        f"{ratio * 100:.0f}% от расходов",
                        color=COLORS["muted"],
                        font_size=dp(11),
                        height=dp(16),
                    )
                )
                page.add_widget(card)
                progress_cards.append(card)

            Clock.schedule_once(
                lambda dt: animate_list_items(progress_cards, start_delay=0.35, step=0.08),
                0.05,
            )

        export_btn = create_button("Экспорт в Excel", self._export, "secondary")
        page.add_widget(export_btn)

        scroll.add_widget(page)
        self.content.add_widget(scroll)

    def _export(self):
        try:
            path = export_excel(self.app.db, self.app.user_id)
            self.show_message("Экспорт", f"Файл сохранён:\n{path}")
        except Exception as e:
            self.show_message("Ошибка", f"Не удалось экспортировать:\n{e}")
