from __future__ import annotations

from conftest import PageWrapper


class BasePage:
    def __init__(self, ui: PageWrapper) -> None:
        self.ui = ui
