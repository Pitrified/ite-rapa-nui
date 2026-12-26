"""Shared fixtures of the page tests: ``web/`` on a local port and headless Chromium.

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
from playwright.sync_api import Playwright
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
