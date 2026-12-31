# pages/notes_page.py
from __future__ import annotations

from urllib.parse import urlparse

from pages.base_page import BasePage


class NotesPage(BasePage):

    def __init__(self, ui):
        super().__init__(ui)

        # note form elements
        self.note_title =  "input[name='title']"
        self.note_description = "textarea[name='description']"
        self.note_category_dropdown = "select[name='category']"
        self.note_create_button = "button[data-testid='note-submit']"

        # note card
        self.note_card_container = "[data-testid='note-card']"
        self.note_card_title = "[data-testid='note-card-title']"
        self.note_view_link = "[data-testid='note-view']"
        self.note_delete_button = "[data-testid='note-delete']"
        self.confirm_delete_button = "[data-testid='note-delete-confirm']"

    def open(self) -> None:
        self.ui.goto("/notes/app")

    def go_to_category(self, category:str):
        self.ui.click(f"button[data-testid='category-{category}']")

    def add_note(self, title: str, description: str, category: str = "Home") -> None:
        self.ui.locator("button", has_text="Add Note").click()
        self.ui.fill(self.note_title, title)
        self.ui.fill(self.note_description, description)
        if category:
            self.ui.locator(self.note_category_dropdown).select_option(category)
        self.ui.click(self.note_create_button)

    def note_card(self, title: str):
        return self.ui.locator(self.note_card_container).filter(
            has=self.ui.locator(self.note_card_title, has_text=title)
        )

    def get_note_id_by_title(self, title: str) -> str:
        card = self.note_card(title).first
        href = card.locator(self.note_view_link).get_attribute("href")
        if not href:
            raise ValueError(f"Could not find note-view href for title: {title!r}")
        note_id = urlparse(href).path.rstrip("/").split("/")[-1]
        if not note_id:
            raise ValueError(f"Could not parse note id from href: {href!r}")
        return note_id

    def click_delete_on_note(self, title: str, *, confirm: bool = True) -> None:
        card = self.note_card(title).first
        card.locator(self.note_delete_button).click()
        if confirm:
            self.ui.locator(self.confirm_delete_button).click()

