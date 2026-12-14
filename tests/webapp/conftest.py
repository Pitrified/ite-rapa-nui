"""Shared test fixtures for webapp tests."""

from collections.abc import Generator
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
from fastapi_tools import create_app
from fastapi_tools.config.webapp_config import CORSConfig
from fastapi_tools.config.webapp_config import GoogleOAuthConfig
from fastapi_tools.config.webapp_config import RateLimitConfig
from fastapi_tools.config.webapp_config import SessionConfig
from fastapi_tools.config.webapp_config import WebappConfig
import pytest

from ite_rapa_nui.webapp.routers.pages_router import router as pages_router

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_STATIC_DIR = _PROJECT_ROOT / "static"
_TEMPLATES_DIR = _PROJECT_ROOT / "templates"


@pytest.fixture
def test_config() -> WebappConfig:
    """Create test webapp configuration."""
    return WebappConfig(
        host="127.0.0.1",
        port=8000,
        debug=True,
        app_name="Test API",
        app_version="0.1.0-test",
        cors=CORSConfig(
            allow_origins=["http://localhost:3000"],
        ),
        session=SessionConfig(
            secret_key="test_secret_key_for_testing_only_do_not_use_in_prod",  # noqa: S106 # pragma: allowlist secret
            max_age=3600,
        ),
        rate_limit=RateLimitConfig(
            requests_per_minute=100,
        ),
        # Required by fastapi-tools v0.1.0; unused (no login in this app)
        google_oauth=GoogleOAuthConfig(client_id=""),
    )


@pytest.fixture
def app(test_config: WebappConfig) -> FastAPI:
    """Create test FastAPI application."""
    return create_app(
        config=test_config,
        extra_routers=[pages_router],
        static_dir=_STATIC_DIR,
        templates_dir=_TEMPLATES_DIR,
    )


@pytest.fixture
def client(app: FastAPI) -> Generator[TestClient]:
    """Create test client."""
    with TestClient(app) as test_client:
        yield test_client
