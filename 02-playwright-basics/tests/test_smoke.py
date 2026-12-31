from __future__ import annotations

import os
import re

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.notes_page import NotesPage

AUTH_SKIP = pytest.mark.skipif(
    not (os.getenv("NOTES_EMAIL") and os.getenv("NOTES_PASSWORD")),
    reason="Missing NOTES_EMAIL / NOTES_PASSWORD",
)


def test_notes_app_loads(app_page) -> None:
    notes = NotesPage(app_page)
    notes.open()
    app_page.wait_for_url_contains("/notes/app")
    expect(app_page.page).to_have_title(re.compile(r".*Notes"))


def test_login_invalid_password(app_page) -> None:
    email = os.getenv("NOTES_EMAIL", "test_user@playwright.com")
    login = LoginPage(app_page)
    login.open()
    login.login(email, "WrongPassword!")
    expect(app_page.locator(login.login_alert)).to_be_visible()

