"""Drive the static page in headless Chromium: cards and the way back.

The page in ``web/`` is served from a local port for the module,
and each test opens it in a fresh browser page.
The browser is the build Playwright pins, from the shared cache
(``uv run playwright install chromium`` fetches it when it is missing).
"""

from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler
from http.server import ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import Browser
from playwright.sync_api import Page
from playwright.sync_api import Playwright
from playwright.sync_api import expect
from playwright.sync_api import sync_playwright
import pytest

WEB_FOL = Path(__file__).resolve().parents[2] / "web"


class QuietHandler(SimpleHTTPRequestHandler):
    """Serve files without logging each request to stderr."""

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """Drop the request log line."""


@pytest.fixture(scope="module")
def base_url() -> Iterator[str]:
    """Serve ``web/`` on a free local port for the module."""
    handler = partial(QuietHandler, directory=str(WEB_FOL))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="module")
def playwright() -> Iterator[Playwright]:
    """Start Playwright for the module."""
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="module")
def browser(playwright: Playwright) -> Iterator[Browser]:
    """Launch headless Chromium for the module."""
    chromium = playwright.chromium.launch()
    yield chromium
    chromium.close()


@pytest.fixture
def page(browser: Browser, base_url: str) -> Iterator[Page]:
    """Open the page with no stored progress and wait for the first card."""
    context = browser.new_context()
    tab = context.new_page()
    tab.goto(base_url)
    expect(tab.locator("#view-cards")).to_be_visible()
    yield tab
    context.close()


def open_word_from_conversation(page: Page) -> None:
    """Go to the conversation, show three lines, and open the first word's card."""
    page.locator('.tab[data-view="conversation"]').click()
    for _ in range(3):
        page.locator("#conv-next").click()
    page.locator("#view-conversation .words button").first.click()
    expect(page.locator("#view-cards")).to_be_visible()
    expect(page.locator("#back-row")).to_be_visible()


def lines_shown(page: Page) -> int:
    """Return how many conversation lines the page shows."""
    return page.evaluate("state.shown")


def test_page_loads_a_card(page: Page) -> None:
    """The page loads the built data and shows a Rapa Nui card."""
    expect(page.locator("#card [lang='rap']").first).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_space_flips_the_card(page: Page) -> None:
    """Space shows the answer."""
    page.keyboard.press("Space")
    assert page.evaluate("state.flipped") is True


def test_back_link_returns_to_the_line_reached(page: Page) -> None:
    """The back link returns to the conversation, at the same line."""
    open_word_from_conversation(page)
    shown = lines_shown(page)
    page.locator("#back-to-conv").click()
    expect(page.locator("#view-conversation")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()
    assert lines_shown(page) == shown


def test_browser_back_returns_to_the_conversation(page: Page) -> None:
    """The browser back button returns to the conversation."""
    open_word_from_conversation(page)
    page.go_back()
    expect(page.locator("#view-conversation")).to_be_visible()


def test_escape_returns_to_the_conversation(page: Page) -> None:
    """Escape on a card opened from a word returns to the conversation."""
    open_word_from_conversation(page)
    page.keyboard.press("Escape")
    expect(page.locator("#view-conversation")).to_be_visible()


def test_conversation_tab_returns_to_the_conversation(page: Page) -> None:
    """The Conversation tab returns there and hides the back link."""
    open_word_from_conversation(page)
    page.locator('.tab[data-view="conversation"]').click()
    expect(page.locator("#view-conversation")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_answering_hides_the_back_link(page: Page) -> None:
    """Answering the card moves the drill on, so the back link goes away."""
    open_word_from_conversation(page)
    page.locator("#knew").click()
    expect(page.locator("#view-cards")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_footer_shows_version_and_local(page: Page) -> None:
    """Without build.json the footer shows the built version and ``local``."""
    version = page.evaluate("state.data.app_version")
    expect(page.locator("#version")).to_have_text(f"v{version} · local")


def test_footer_shows_the_deployed_commit(browser: Browser, base_url: str) -> None:
    """With the build.json a deploy writes, the footer shows the short commit."""
    context = browser.new_context()
    tab = context.new_page()
    tab.route(
        "**/build.json",
        lambda route: route.fulfill(
            json={"commit": "0123456789abcdef", "deployed": "2026-12-14T00:00:00Z"}
        ),
    )
    tab.goto(base_url)
    expect(tab.locator("#version")).to_contain_text("· 0123456")
    expect(tab.locator("#version")).to_have_attribute(
        "title", "Deployed 2026-12-14T00:00:00Z"
    )
    context.close()
