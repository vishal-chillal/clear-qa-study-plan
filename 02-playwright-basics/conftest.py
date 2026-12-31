from __future__ import annotations

import os
from collections.abc import Generator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest
from dotenv import load_dotenv
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Locator,
    Page,
    Request,
    Response,
    Route,
)
from playwright.sync_api import Error as PlaywrightError

AD_URL_PATTERNS: tuple[str, ...] = (
    "**/*doubleclick.net*",
    "**/*googlesyndication.com*",
    "**/*googletagmanager.com*",
    "**/*google-analytics.com*",
    "**/*adservice.google.*",
    "**/*taboola.com*",
    "**/*outbrain.com*",
    "**/*criteo.com*",
    "**/*pubmatic.com*",
    "**/*rubiconproject.com*",
)

AD_CSS_HIDE = """
iframe[id*="google_ads"],
iframe[id*="aswift"],
iframe[src*="ads"],
iframe[src*="doubleclick"],
[class*="ad-banner"],
[class*="adsbygoogle"],
[id*="ad-overlay"],
[id*="google_ads_iframe"] {
  display: none !important;
  pointer-events: none !important;
}
"""


def pytest_configure() -> None:
    root = Path(__file__).resolve().parent
    for candidate in (root / ".env", root.parent / ".env"):
        if candidate.is_file():
            load_dotenv(candidate, override=False)
            break


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("playwright-wrapper")
    group.addoption(
        "--app-base-url",
        action="store",
        help="Default base URL for PageWrapper.goto()",
    )
    group.addoption(
        "--app-slowmo",
        action="store",
        type=int,
        default=0,
        help="Slow down Playwright actions in milliseconds",
    )
    group.addoption(
        "--app-viewport",
        action="store",
        default="1280x720",
        help="Viewport size as WIDTHxHEIGHT",
    )
    group.addoption(
        "--app-trace",
        action="store",
        default="retain-on-failure",
        choices=["off", "on", "retain-on-failure"],
        help="Playwright trace recording mode",
    )
    group.addoption(
        "--app-artifacts-dir",
        action="store",
        default="artifacts",
        help="Directory for screenshots, traces, and videos",
    )
    group.addoption(
        "--app-block-ads",
        action="store",
        default="true",
        choices=["true", "false"],
        help="Block ad networks and hide ad overlays (true/false)",
    )


def _worker_dir(request: pytest.FixtureRequest, base_dir: Path) -> Path:
    worker = getattr(request.config, "workerinput", {}).get("workerid", "master")
    path = base_dir / worker
    path.mkdir(parents=True, exist_ok=True)
    return path


def _parse_viewport(raw: str) -> dict[str, int]:
    width_s, height_s = raw.lower().split("x", maxsplit=1)
    return {"width": int(width_s), "height": int(height_s)}


def _abort_route(route: Route) -> None:
    route.abort()


@dataclass(frozen=True)
class WrapperConfig:
    base_url: str
    slow_mo: int
    viewport: dict[str, int]
    trace_mode: str
    artifacts_dir: Path
    headless: bool
    block_ads: bool


class PageWrapper:
    """Thin, reusable wrapper around Playwright's Page for tests and POMs."""

    def __init__(self, page: Page, config: WrapperConfig, artifact_root: Path) -> None:
        self.page = page
        self.config = config
        self.artifact_root = artifact_root
        self._network_errors: list[str] = []
        self._console_errors: list[str] = []

        self.page.on("console", self._on_console)
        self.page.on("requestfailed", self._on_request_failed)
        self.page.on("response", self._on_response)

    def _on_console(self, msg: Any) -> None:
        if msg.type == "error":
            self._console_errors.append(msg.text)

    def _on_request_failed(self, req: Request) -> None:
        # Aborted ad routes are expected when block_ads is enabled.
        if self.config.block_ads and req.failure == "net::ERR_FAILED":
            return
        failure = req.failure or "unknown error"
        self._network_errors.append(f"FAILED {req.method} {req.url} ({failure})")

    def _on_response(self, res: Response) -> None:
        if res.status >= 500:
            self._network_errors.append(
                f"HTTP {res.status} {res.request.method} {res.url}"
            )

    @property
    def console_errors(self) -> list[str]:
        return list(self._console_errors)

    @property
    def network_errors(self) -> list[str]:
        return list(self._network_errors)

    def hide_ads(self) -> None:
        if not self.config.block_ads:
            return
        try:
            self.page.add_style_tag(content=AD_CSS_HIDE)
        except PlaywrightError:
            pass

    def goto(self, path_or_url: str = "", **kwargs: Any) -> Response | None:
        if path_or_url.startswith(("http://", "https://")):
            url = path_or_url
        else:
            url = f"{self.config.base_url.rstrip('/')}/{path_or_url.lstrip('/')}"
        response = self.page.goto(url, **kwargs)
        self.hide_ads()
        return response

    def reload(self, *, wait_until: str = "load", timeout: float = 30_000) -> Response:
        response = self.page.reload(wait_until=wait_until, timeout=timeout)
        self.hide_ads()
        return response

    def locator(self, selector: str, **kwargs: Any) -> Locator:
        return self.page.locator(selector, **kwargs)

    def click(self, selector: str, **kwargs: Any) -> None:
        self.page.locator(selector).click(**kwargs)

    def fill(self, selector: str, value: str, **kwargs: Any) -> None:
        loc = self.page.locator(selector)
        loc.clear()
        loc.fill(value, **kwargs)

    def wait_for_url_contains(self, fragment: str, timeout: float = 10_000) -> None:
        self.page.wait_for_url(f"**/*{fragment}*", timeout=timeout)

    def screenshot(self, name: str) -> Path:
        shots_dir = self.artifact_root / "screenshots"
        shots_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        out = shots_dir / f"{name}_{stamp}.png"
        self.page.screenshot(path=str(out), full_page=True)
        return out

    def __getattr__(self, name: str) -> Any:
        return getattr(self.page, name)


@pytest.fixture(scope="session")
def wrapper_config(request: pytest.FixtureRequest) -> WrapperConfig:
    headless = not request.config.getoption("--headed", default=False)
    block_ads = request.config.getoption("--app-block-ads") == "true"
    return WrapperConfig(
        base_url=request.config.getoption(
            "--app-base-url") or os.getenv("APP_BASE_URL"),
        slow_mo=request.config.getoption("--app-slowmo"),
        viewport=_parse_viewport(request.config.getoption("--app-viewport")),
        trace_mode=request.config.getoption("--app-trace"),
        artifacts_dir=Path(request.config.getoption("--app-artifacts-dir")),
        headless=headless,
        block_ads=block_ads,
    )


@pytest.fixture(scope="session")
def browser_instance(
    playwright: Any, wrapper_config: WrapperConfig
) -> Generator[Browser, None, None]:
    browser = playwright.chromium.launch(
        headless=wrapper_config.headless,
        slow_mo=wrapper_config.slow_mo,
    )
    yield browser
    browser.close()


@pytest.fixture
def app_context(
    browser_instance: Browser,
    wrapper_config: WrapperConfig,
    request: pytest.FixtureRequest,
) -> Generator[BrowserContext, None, None]:
    worker_dir = _worker_dir(request, wrapper_config.artifacts_dir)
    record_video_dir = (
        worker_dir / "videos" if wrapper_config.trace_mode != "off" else None
    )

    context = browser_instance.new_context(
        base_url=wrapper_config.base_url,
        viewport=wrapper_config.viewport,
        record_video_dir=str(record_video_dir) if record_video_dir else None,
    )

    if wrapper_config.block_ads:
        for pattern in AD_URL_PATTERNS:
            context.route(pattern, _abort_route)
        context.add_init_script(
            f"""
            (() => {{
                const style = document.createElement('style');
                style.textContent = {AD_CSS_HIDE!r};
                document.documentElement.appendChild(style);
            }})();
            """
        )

    if wrapper_config.trace_mode != "off":
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    yield context

    failed = getattr(request.node, "rep_call", None) and request.node.rep_call.failed
    trace_path = worker_dir / "traces" / f"{request.node.name}.zip"

    if wrapper_config.trace_mode == "on" or (
        wrapper_config.trace_mode == "retain-on-failure" and failed
    ):
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=str(trace_path))
    elif wrapper_config.trace_mode != "off":
        context.tracing.stop()

    context.close()


@pytest.fixture
def app_page(
    app_context: BrowserContext,
    wrapper_config: WrapperConfig,
    request: pytest.FixtureRequest,
) -> Generator[PageWrapper, None, None]:
    page = app_context.new_page()
    worker_dir = _worker_dir(request, wrapper_config.artifacts_dir)
    wrapper = PageWrapper(page=page, config=wrapper_config, artifact_root=worker_dir)

    yield wrapper

    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        try:
            shot = wrapper.screenshot(request.node.name)
        except (PlaywrightError, OSError) as err:
            print(f"Screenshot capture failed: {err}")
        else:
            pytest_html = request.config.pluginmanager.getplugin("html")
            if pytest_html and hasattr(request.node, "extra"):
                request.node.extra.append(pytest_html.extras.png(str(shot)))
    page.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, Any, None]:
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="session")
def notes_api_token(playwright: Any, wrapper_config: WrapperConfig) -> str:
    email = os.getenv("NOTES_EMAIL")
    password = os.getenv("NOTES_PASSWORD")
    if not (email and password):
        pytest.skip("Set NOTES_EMAIL and NOTES_PASSWORD for API auth")

    base = wrapper_config.base_url.rstrip("/")
    api = playwright.request.new_context(base_url=base)
    try:
        resp = api.post(
            "/notes/api/users/login",
            form={"email": email, "password": password},
        )
        assert resp.ok, f"Login API failed: {resp.status} {resp.text()}"
        data = resp.json()
        token = data.get("data", {}).get("token")
        assert token, f"Missing token in response: {data}"
        return str(token)
    finally:
        api.dispose()