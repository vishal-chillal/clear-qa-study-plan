from __future__ import annotations

import os

from utils.helper_functions import generate_random_name

from pages.login_page import LoginPage
from pages.notes_page import NotesPage


def test_delete_already_deleted_note_via_ui(app_page, notes_api_token: str) -> None:
    login = LoginPage(app_page)
    login.open()
    login.login(os.environ["NOTES_EMAIL"], os.environ["NOTES_PASSWORD"])

    notes = NotesPage(app_page)
    notes.open()

    title = "Stale Delete Check " + generate_random_name()
    notes.add_note(title, "Delete via API first", category="Work")
    note_id = notes.get_note_id_by_title(title)  # or capture from create response      

    # Delete behind the UI's back without reloading the page
    resp = app_page.request.delete(
        f"https://practice.expandtesting.com/notes/api/notes/{note_id}",
        headers={"x-auth-token": notes_api_token},
    )
    assert resp.ok
    assert resp.status in (200, 204)

    # Attempt delete from stale UI
    # expect either an error signal or non-2xx delete response
    with app_page.expect_response(
        lambda r: f"/notes/api/notes/{note_id}" in r.url \
            and r.request.method == "DELETE"
    ) as delete_info:
        notes.click_delete_on_note(title)

    assert delete_info.value.status in (400, 404, 410)

