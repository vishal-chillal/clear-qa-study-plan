from __future__ import annotations

from conftest import PageWrapper


class BasePage:
    def __init__(self, ui: PageWrapper) -> None:
        self.ui = ui

    def assert_no_runtime_errors(self) -> None:
        assert not self.ui.console_errors, f"Console errors: {self.ui.console_errors}"
        assert not self.ui.network_errors, f"Network errors: {self.ui.network_errors}"
