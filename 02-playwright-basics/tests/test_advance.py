from pathlib import Path

import pytest
from playwright.sync_api import expect


def test_frame_popup_dialog_upload_download(app_page, tmp_path: Path):
    page = app_page.page
    upload = tmp_path / "a.txt"
    upload.write_text("hi", encoding="utf-8")

    page.set_content("""
        <iframe srcdoc="<button id='b'>Ok</button>"></iframe>
        <button id='dlg' onclick='window.ok = confirm(\"Sure?\")'>Dlg</button>
        <input id='up' type='file' />
        <a id='dl' download='out.txt' href='data:text/plain,bye'>DL</a>
        <a id='pop' href='about:blank' target='_blank'>Pop</a>
    """)

    expect(page.frame_locator("iframe").locator("#b")).to_be_visible()

    page.once("dialog", lambda d: d.accept())
    page.click("#dlg")
    assert page.evaluate("window.ok") is True

    page.locator("#up").set_input_files(str(upload))
    with page.expect_download() as dl:
        page.click("#dl")
    assert dl.value.suggested_filename == "out.txt"

    with page.context.expect_page() as pop:
        page.click("#pop")
    pop.value.close()


@pytest.mark.skip(reason="Run manually to capture a failure trace .zip")
def test_intentional_fail_trace(app_page):
    app_page.goto("/notes/app/login")
    expect(app_page.locator("#does-not-exist")).to_be_visible(timeout=2000)