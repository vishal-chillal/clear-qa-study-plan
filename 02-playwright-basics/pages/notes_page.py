# pages/notes_page.py
from __future__ import annotations

from pages.base_page import BasePage


class NotesPage(BasePage):

    def __init__(self, ui):
        super().__init__(ui)

    def open(self) -> None:
        self.ui.goto("/notes/app")

    def add_note(self, title: str, description: str, category: str = "Home") -> None:
        self.ui.locator("button", has_text="Add Note").click()
        self.ui.fill("input[name='title']", title)
        self.ui.fill("textarea[name='description']", description)
        if category:
            self.ui.locator("select[name='category']").select_option(category)
        self.ui.click("button[type='submit']")

    def note_card(self, title: str):
        return self.ui.locator("[data-testid='note-card']", has_text=title)
