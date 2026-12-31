# pages/login_page.py
from __future__ import annotations

from pages.base_page import BasePage


class LoginPage(BasePage):

    def __init__(self, ui):
        super().__init__(ui)
        self.email_field = "input[data-testid='login-email']"
        self.password_field = "input[type='password']"
        self.submit_btn = "button[data-testid='login-submit']"
        self.login_alert = (
            "//h1[normalize-space()='Login']"
            "/following-sibling::div[1]//div[@data-testid='alert-message']"
        )
    def open(self) -> None:
        self.ui.goto("/notes/app/login")

    def login(self, email: str, password: str) -> None:
        self.ui.fill(self.email_field, email)
        self.ui.fill(self.password_field, password)
        self.ui.click(self.submit_btn)

        import time
        time.sleep(5)
        
        # if self.ui.page.url.endswith("login"):
        #     self.login(email,password)            
