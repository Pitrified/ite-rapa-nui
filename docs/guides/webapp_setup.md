# Webapp Setup Guide

This guide covers running and extending the FastAPI webapp.
The webapp has no login: it serves a landing page, an error page and a small API.

It is built on the `fastapi-tools` library, pinned by git tag in `pyproject.toml`.
`build_app()` in `src/ite_rapa_nui/webapp/main.py` passes the project's params, routers, static folder and templates folder to its `create_app()`.

## Prerequisites

- Python 3.14
- [uv](https://docs.astral.sh/uv/)

## Local Development Setup

### 1. Install Dependencies

The webapp dependencies are the `webapp` extra; `make sync` installs it together with every dependency group:

```bash
make sync
```

To install only the extra:

```bash
uv sync --extra webapp
```

### 2. Set Environment Variables

Create a `.env` file at `~/cred/ite-rapa-nui/.env` (see `nokeys.env` for sample values):

```bash
# Read by SampleParams; the app does not start without it
SAMPLE_API_KEY=sample

# Session security (required in production, generated at startup in dev)
SESSION_SECRET_KEY=your_64_char_hex_string_here

# Optional: explicit public base URL for building absolute links in templates
# and API responses
# PUBLIC_BASE_URL=http://localhost:8000

# Optional overrides
WEBAPP_HOST=0.0.0.0
WEBAPP_PORT=8000
WEBAPP_DEBUG=true
ENV_STAGE_TYPE=dev
ENV_LOCATION_TYPE=local
```

Generate a secure session secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

The settings are read by `WebappParams` in `src/ite_rapa_nui/params/webapp/webapp_params.py`; the other variables it reads are `WEBAPP_APP_NAME`, `WEBAPP_APP_VERSION`, `SESSION_COOKIE_NAME`, `SESSION_MAX_AGE`, `SESSION_SAME_SITE`, `CORS_ALLOWED_ORIGINS`, `RATE_LIMIT_REQUESTS_PER_MINUTE`, `RATE_LIMIT_BURST_SIZE` and `RATE_LIMIT_AUTH_REQUESTS_PER_MINUTE`.

### 3. Run the Application

Start the development server:

```bash
# Using uvicorn directly
uv run uvicorn ite_rapa_nui.webapp.app:app --reload

# Or using the app module
uv run python -m ite_rapa_nui.webapp.app
```

The app will be available at:

- **Landing page**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs (only with `WEBAPP_DEBUG=true`)
- **ReDoc**: http://localhost:8000/redoc (only with `WEBAPP_DEBUG=true`)

### 4. Static Assets

Bulma, HTMX, Swagger UI and ReDoc are bundled inside `fastapi-tools` and served at `/vendor/`; nothing needs downloading.
Project files live in `static/` (`static/css/app.css`, `static/img/logo.svg`).
The [cdn_load.sh](https://github.com/Pitrified/ite-rapa-nui/blob/main/scripts/webapp/cdn_load.sh) script creates the `static/` subfolders.

## Endpoints

### Pages

| Endpoint                                              | Method | Description                          |
| ----------------------------------------------------- | ------ | ------------------------------------ |
| [`/`](http://localhost:8000/)                         | GET    | Landing page                         |
| [`/error/{status_code}`](http://localhost:8000/error/404) | GET    | Error page, answers with that status |

### Health Checks

| Endpoint                                              | Method | Description        |
| ----------------------------------------------------- | ------ | ------------------ |
| [`/health`](http://localhost:8000/health)             | GET    | Basic health check |
| [`/health/ready`](http://localhost:8000/health/ready) | GET    | Readiness probe    |
| [`/health/live`](http://localhost:8000/health/live)   | GET    | Liveness probe     |

`/health/ready` includes a `google_oauth` check that is always false here, so it reports `not_ready`.
See "The `/auth` routes" below.

### API v1

| Endpoint                                      | Method | Description      |
| --------------------------------------------- | ------ | ---------------- |
| [`/api/v1/`](http://localhost:8000/api/v1/)   | GET    | API version info |

## The `/auth` routes

`fastapi-tools` v0.1.0 requires a Google config and always mounts its `/auth` routes.
`WebappParams.to_config()` passes a placeholder `GoogleOAuthConfig(client_id="")` so the app starts without any Google settings.
The routes stay mounted and unused: `/auth/google/login` redirects to Google with an empty client id and cannot log anyone in.
Do not build on them; the placeholder goes away when `fastapi-tools` makes the login optional.

## Security Considerations

### Production Checklist

- [ ] Set `ENV_STAGE_TYPE=prod`
- [ ] Use a strong `SESSION_SECRET_KEY` (64+ hex characters)
- [ ] Configure CORS with specific origins (no wildcards)
- [ ] Serve the app over HTTPS
- [ ] Review rate limiting settings

### Security Headers

The webapp automatically adds these security headers:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security` (production only)
- `Content-Security-Policy`
- `Referrer-Policy: strict-origin-when-cross-origin`

### Sessions

`fastapi-tools` requires session settings, so the session middleware is configured:

- Session cookies are `HttpOnly` and `Secure` (in production)
- `SameSite=Lax` is the default
- Sessions expire after 24 hours (configurable with `SESSION_MAX_AGE`)

## Troubleshooting

**`KeyError: 'SAMPLE_API_KEY'` at startup**

`SampleParams` reads `SAMPLE_API_KEY` with `os.environ`, so the app does not start without it.
Add it to `~/cred/ite-rapa-nui/.env`, as in `nokeys.env`.

**`SESSION_SECRET_KEY is required in production`**

With `ENV_STAGE_TYPE=prod` the secret is not generated; set `SESSION_SECRET_KEY`.

**`/docs` returns 404**

The Swagger UI and ReDoc routes are registered only when `WEBAPP_DEBUG=true` (and never in the prod stage, which forces debug off).

## Extending the Webapp

### Adding New Routes

1. Create a new router in `src/ite_rapa_nui/webapp/routers/`
2. Pass it to `create_app()` through `extra_routers` in `src/ite_rapa_nui/webapp/main.py`:
   ```python
   return create_app(
       config=config,
       extra_routers=[pages_router, new_router],
       static_dir=paths.static_fol,
       templates_dir=paths.templates_fol,
   )
   ```

### Adding Database Support

1. Install a database driver (e.g., `asyncpg` for PostgreSQL)
2. Update `dependencies.py` with database session management
3. Create models in a new `models/` directory
4. Add connection pooling in the lifespan context

## Related Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
