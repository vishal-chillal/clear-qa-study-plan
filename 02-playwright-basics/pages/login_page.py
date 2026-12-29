# pages/login_page.py
from __future__ import annotations

from pages.base_page import BasePage


class LoginPage(BasePage):
    def open(self) -> None:
        self.ui.goto("/notes/app/login")

    def login(self, email: str, password: str) -> None:
        self.ui.fill("input[type='email']", email)
        self.ui.fill("input[type='password']", password)
        self.ui.click("button[type='submit']")