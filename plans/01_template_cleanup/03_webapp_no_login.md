---
status: in progress
---

# Phase 3 - Webapp without the Google login

## Overview

Roadmap Q8 keeps the FastAPI webapp without the Google login.
It follows `00_start.md` Q1 b: keep `fastapi-tools` v0.1.0 and remove our own login surface.
Context: [`00_start.md`](00_start.md), after [`02_llm_and_render.md`](02_llm_and_render.md).

## Goals

1. The app starts and serves the landing page, the error page, `/health` and the static and vendor assets, with no Google settings in the environment.
2. No login, dashboard, user or session-user code of our own; the session settings stay only because the library requires them.

## Plan

- Routers: remove `/dashboard` and the user-card partial from `pages_router.py`, the logged-in redirect and the OAuth error messages from the landing page, `/protected` from `api_router.py`.
- Delete `services/user_service.py` and the templates `dashboard.html`, `user_card.html`; remove the login link from `landing.html` and the user menu from `navbar.html`.
- `webapp_params.py`: remove the Google settings and the prod check that requires a client id; pass `fastapi-tools` the placeholder Google config it requires.
- `main.py` keeps the default lifespan: in v0.1.0 `GoogleAuthService.__init__` only stores its configs and validates nothing, so it starts with an empty client id.
  A custom lifespan without the service would make the mounted `/auth/...` routes fail with an error instead of redirecting to Google.
- Session settings stay: `SessionConfig.secret_key` is a required field of the library's config, and the prod check for `SESSION_SECRET_KEY` stays with it.
- Templates: in `navbar.html` remove the `{% if user %}` dashboard link and user menu and the "Login with Google" button; in `landing.html` remove the login button.
- `api/v1/api_router.py` is not mounted by `main.py`; remove `/protected` and leave the root route as it is.
- Tests: delete `test_auth.py`; keep what in `test_security.py` and `test_pages.py` does not need a logged-in user; drop the login fixtures from `tests/webapp/conftest.py`.
  The fixtures build the app with `create_app` directly, not through `build_app`, so the uvicorn check below is what covers `main.py`.
- `nokeys.env`: remove the Google variables; keep the session secret.
- Note in the Log that the library's `/auth/...` routes stay mounted and unused until `fastapi-tools` makes OAuth optional.

## Out of scope

- Changes to `fastapi-tools` itself (Q1 c).
- Any page of the drill site.

## Done when

- `make check` is green.
- `uv run uvicorn ite_rapa_nui.webapp.app:app` starts with no Google or session variables set (dev stage generates the session secret), and `/`, `/health` and `/vendor/css/bulma.min.css` return 200.

## What the implementation found
