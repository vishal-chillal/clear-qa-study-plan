import requests
from playwright.sync_api import Page


def test_api_health():
    res = requests.get("https://httpbin.org/get", timeout=10)
    assert res.status_code == 200


def test_homepage_title(page: Page):
    page.goto("https://example.com")
    assert "Example Domain" in page.title()