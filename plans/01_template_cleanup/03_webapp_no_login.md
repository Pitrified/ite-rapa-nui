---
status: planned
---

# Phase 3 - Webapp without the Google login

## Overview

Roadmap Q8 keeps the FastAPI webapp without the Google login.
It follows `00_start.md` Q1 b: keep `fastapi-tools` v0.1.0 and remove our own login surface.
Context: [`00_start.md`](00_start.md), after [`02_llm_and_render.md`](02_llm_and_render.md).

## Goals

1. The app starts and serves the landing page, the error page, `/health` and the static and vendor assets, with no Google settings in the environment.
2. No login, dashboard, user or session-user code of our own.

## Plan

- Routers: remove `/dashboard` and the user-card partial from `pages_router.py`, the logged-in redirect and the OAuth error messages from the landing page, `/protected` from `api_router.py`.
- Delete `services/user_service.py` and the templates `dashboard.html`, `user_card.html`; remove the login link from `landing.html` and the user menu from `navbar.html`.
- `webapp_params.py`: remove the Google settings and the prod check that requires a client id; pass `fastapi-tools` the placeholder Google config it requires.
- `main.py`: pass a lifespan that does not build `GoogleAuthService`.
  First check whether the default lifespan already starts without a client id; if it does, keep the default and skip the custom one.
- Decide from the code whether the session settings still have a use without login; remove them if not (the library may require them).
- Tests: delete `test_auth.py`, keep what in `test_security.py` and `test_pages.py` does not need a logged-in user.
- `nokeys.env`: remove the Google variables, and the session secret if the session goes.
- Note in the Log that the library's `/auth/...` routes stay mounted and unused until `fastapi-tools` makes OAuth optional.

## Out of scope

- Changes to `fastapi-tools` itself (Q1 c).
- Any page of the drill site.

## Done when

- `make check` is green.
- `uv run uvicorn ite_rapa_nui.webapp.app:app` starts with no Google or session variables set, and `/`, `/health` and `/vendor/css/bulma.min.css` return 200.

## What the implementation found
