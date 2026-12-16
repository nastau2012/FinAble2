import re

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp

from ui.screens.base import BaseScreen
from ui.components.glass_card import GlassCard
from ui.components.rounded_button import create_button
from ui.components.rounded_input import create_input
from ui.theme import COLORS, FONT_NAME, FONT_BOLD
from finable.security import hash_password, verify_password


SPECIAL_CHARS = set(".,!?")


def validate_password(password: str) -> str | None:
    """Return error message or None if OK."""
    if len(password) < 8:
        return "Пароль: минимум 8 символов"
    if not re.search(r"[A-Za-zА-Яа-яЁё]", password):
        return "Пароль: нужна хотя бы 1 буква"
    if not any(c in SPECIAL_CHARS for c in password):
        return "Пароль: нужен спецсимвол (.,!?)"
    return None


class AuthScreen(BaseScreen):
    def __init__(self, on_login=None, on_register=None, **kwargs):
        super().__init__(
            title="",
            screen_name="auth",
            show_navigation=False,
            **kwargs,
        )
        self.on_login = on_login
        self.on_register = on_register
        self.mode = "login"
        self.show_form()

    def show_form(self):
        self.clear_content()

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(2))
        container = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=[dp(4), dp(16), dp(4), dp(16)],
            size_hint_y=None,
        )
        container.bind(minimum_height=container.setter("height"))

        logo = Label(
            text="[b]FinAble[/b]",
            markup=True,
            color=COLORS["primary"],
            font_size=dp(30),
            font_name=FONT_BOLD,
            size_hint_y=None,
            height=dp(42),
        )
        subtitle = Label(
            text="Учёт личных финансов",
            color=COLORS["muted"],
            font_size=dp(13),
            font_name=FONT_NAME,
            size_hint_y=None,
            height=dp(22),
        )
        container.add_widget(logo)
        container.add_widget(subtitle)
        container.add_widget(Widget(size_hint_y=None, height=dp(8)))

        # Tabs
        tabs = BoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_y=None,
            height=dp(42),
        )
        login_tab = create_button(
            "Вход",
            lambda: self._set_mode("login"),
            "primary" if self.mode == "login" else "secondary",
        )
        reg_tab = create_button(
            "Регистрация",
            lambda: self._set_mode("register"),
            "primary" if self.mode == "register" else "secondary",
        )
        login_tab.height = dp(42)
        reg_tab.height = dp(42)
        login_tab.font_size = dp(13)
        reg_tab.font_size = dp(13)
        tabs.add_widget(login_tab)
        tabs.add_widget(reg_tab)
        container.add_widget(tabs)

        form_h = dp(280) if self.mode == "login" else dp(380)
        card = GlassCard(
            size_hint_y=None,
            height=form_h,
            padding=dp(16),
            spacing=dp(10),
        )

        form_title = Label(
            text="Вход в аккаунт" if self.mode == "login" else "Создание аккаунта",
            color=COLORS["text"],
            font_size=dp(16),
            font_name=FONT_BOLD,
            bold=True,
            size_hint_y=None,
            height=dp(26),
            halign="left",
            valign="middle",
        )
        form_title.bind(size=lambda i, v: setattr(i, "text_size", v))
        card.add_widget(form_title)

        self.login_input = create_input("Логин")
        self.password_input = create_input("Пароль", password=True)
        card.add_widget(self.login_input)
        card.add_widget(self.password_input)

        self.confirm_input = None
        if self.mode == "register":
            self.confirm_input = create_input("Повторите пароль", password=True)
            card.add_widget(self.confirm_input)
            hint = Label(
                text="Пароль: ≥8 символов, 1 буква, 1 спецзнак (.,!?)",
                color=COLORS["muted"],
                font_size=dp(11),
                font_name=FONT_NAME,
                size_hint_y=None,
                height=dp(20),
                halign="left",
            )
            hint.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
            card.add_widget(hint)

        self.message_label = Label(
            text="",
            color=COLORS["red"],
            font_size=dp(12),
            font_name=FONT_NAME,
            size_hint_y=None,
            height=dp(22),
            halign="left",
            valign="middle",
            shorten=True,
        )
        self.message_label.bind(
            size=lambda i, v: setattr(i, "text_size", (i.width, i.height))
        )
        card.add_widget(self.message_label)

        if self.mode == "login":
            main_btn = create_button("Войти", self.submit_login, "primary")
        else:
            main_btn = create_button("Зарегистрироваться", self.submit_register, "primary")
        card.add_widget(main_btn)

        container.add_widget(card)

        hint = Label(
            text=(
                "Нет аккаунта? Нажмите «Регистрация» выше"
                if self.mode == "login"
                else "Уже есть аккаунт? Нажмите «Вход» выше"
            ),
            color=COLORS["muted"],
            font_size=dp(12),
            font_name=FONT_NAME,
            size_hint_y=None,
            height=dp(28),
            halign="center",
        )
        hint.bind(size=lambda i, v: setattr(i, "text_size", (i.width, None)))
        container.add_widget(hint)

        scroll.add_widget(container)
        self.add_content(scroll)

    def _set_mode(self, mode):
        if self.mode != mode:
            self.mode = mode
            self.show_form()

    def submit_login(self):
        login = self.login_input.text.strip()
        password = self.password_input.text

        if not login or not password:
            self.message_label.text = "Заполните все поля"
            return

        user = self.app.db.user_by_login(login)
        if not user or not verify_password(password, user["password_hash"]):
            self.message_label.text = "Неверный логин или пароль"
            return

        self.app.user_id = user["id"]
        self.app.currency = user["currency"] or "BYN"
        if self.on_login:
            self.on_login()
        else:
            self.go_to("home")

    def submit_register(self):
        login = self.login_input.text.strip()
        password = self.password_input.text
        confirm = self.confirm_input.text if self.confirm_input else ""

        if not login or not password:
            self.message_label.text = "Заполните все поля"
            return
        if len(login) < 3:
            self.message_label.text = "Логин: минимум 3 символа"
            return
        if not login.isalnum():
            self.message_label.text = "Логин: только буквы и цифры"
            return

        pwd_err = validate_password(password)
        if pwd_err:
            self.message_label.text = pwd_err
            return

        if password != confirm:
            self.message_label.text = "Пароли не совпадают"
            return
        if self.app.db.user_by_login(login):
            self.message_label.text = "Такой логин уже занят"
            return

        try:
            self.app.db.create_user(login, hash_password(password))
        except Exception as e:
            self.message_label.text = f"Ошибка регистрации: {e}"
            return

        user = self.app.db.user_by_login(login)
        if not user:
            self.message_label.text = "Не удалось создать аккаунт"
            return

        self.app.user_id = user["id"]
        self.app.currency = "BYN"
        if self.on_register:
            self.on_register()
        else:
            self.go_to("home")
