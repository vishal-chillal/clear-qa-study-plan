from __future__ import annotations

import os

import pytest
from utils.helper_functions import generate_random_name

from pages.login_page import LoginPage
from pages.notes_page import NotesPage


def test_notes_app_loads(app_page) -> None:
    notes = NotesPage(app_page)
    notes.open()
    app_page.wait_for_url_contains("/notes/app")
    assert "Notes" in app_page.title()


@pytest.mark.skipif(
    not (os.getenv("NOTES_EMAIL") and os.getenv("NOTES_PASSWORD")),
    reason="Set NOTES_EMAIL and NOTES_PASSWORD to run authenticated flow",
)
def test_create_note_flow(app_page) -> None:
    login = LoginPage(app_page)
    login.open()
    login.login(os.environ["NOTES_EMAIL"], os.environ["NOTES_PASSWORD"])

    note_title = "Smoke Note " + generate_random_name()
    notes = NotesPage(app_page)
    notes.add_note(note_title, "Created via PageWrapper", category="Work")
    notes.ui.reload()
    assert notes.note_card(note_title).is_visible()
