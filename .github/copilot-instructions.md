# ite-rapa-nui - Copilot Instructions

## Project overview

`ite-rapa-nui` (ʻite, Rapa Nui for "to know, to recognize, to see") is a public repo to learn very basic Rapa Nui.
Today it holds a Python package, `ite_rapa_nui`, with a small FastAPI webapp (Jinja2 templates, HTMX, CORS, rate limiting, no login), a Singleton params system, and the dev tooling (uv, ruff, pyright, pytest, pre-commit).
The Rapa Nui data lives in `data/*.jsonl` (model and checks in `src/ite_rapa_nui/lexicon/`, guide in `docs/guides/data_model.md`); `make build` writes `web/data/lexicon.json`, which the static flashcard page in `web/` loads (`make web` serves it).
Python is 3.14 (`requires-python` in `pyproject.toml`), managed with **uv**.

Each feature is planned in a numbered `plans/<NN_name>/` folder with a `00_start.md`, a `tracking.md` and numbered sub-plans.

The package name is `ite_rapa_nui` throughout the source.

## Running & tooling

```bash
make sync                            # install all dependencies (extras and groups)
make check                           # lint, typecheck and test
make help                            # list every target

uv run pytest                        # run tests
uv run ruff check .                  # lint (ruff, ALL rules enabled)
uv run pyright                       # type-check (src/ and tests/ only)

# webapp dev server
uv run uvicorn ite_rapa_nui.webapp.app:app --reload
```

Credentials live at `~/cred/ite-rapa-nui/.env` (loaded by `load_env()` in `src/ite_rapa_nui/params/load_env.py`).
The app needs `SAMPLE_API_KEY` there; `nokeys.env` lists the variables.

## Architecture layers

| Layer       | Path                                               | Role                                                                   |
| ----------- | -------------------------------------------------- | ---------------------------------------------------------------------- |
| Params      | `src/ite_rapa_nui/params/ite_rapa_nui_params.py`   | Singleton `IteRapaNuiParams`; aggregates paths, sample, webapp params  |
| Paths       | `src/ite_rapa_nui/params/ite_rapa_nui_paths.py`    | `IteRapaNuiPaths`; filesystem references                               |
| Config      | `src/ite_rapa_nui/config/`                         | Pydantic `BaseModelKwargs` models for typed settings (sample)          |
| Webapp      | `src/ite_rapa_nui/webapp/`                         | FastAPI app built on `fastapi-tools`: `build_app()`, routers, services |
| Data models | `src/ite_rapa_nui/data_models/basemodel_kwargs.py` | `BaseModelKwargs` - Pydantic base with `to_kw()` kwargs flattening     |
| Metaclasses | `src/ite_rapa_nui/metaclasses/singleton.py`        | `Singleton` metaclass                                                  |
| Env type    | `src/ite_rapa_nui/params/env_type.py`              | `EnvStageType` (dev/prod) and `EnvLocationType` (local) enums          |
| Templates   | `templates/`, `static/`                            | Jinja2 pages and partials, project CSS and logo                        |

## Key patterns

**`IteRapaNuiParams` singleton**
Access project-wide config via `get_ite_rapa_nui_params()` from `src/ite_rapa_nui/params/ite_rapa_nui_params.py`.
It aggregates `IteRapaNuiPaths`, `SampleParams`, and `WebappParams`.
Environment is controlled by the `ENV_STAGE_TYPE` (`dev`/`prod`) and `ENV_LOCATION_TYPE` (`local`) env vars.

```python
from ite_rapa_nui.params.ite_rapa_nui_params import get_ite_rapa_nui_params

params = get_ite_rapa_nui_params()
paths = params.paths  # IteRapaNuiPaths
webapp = params.webapp  # WebappParams
```

**`BaseModelKwargs`**
Extend `BaseModelKwargs` (not plain `BaseModel`) for any config that needs to be forwarded as `**kwargs` to a third-party constructor.
`to_kw(exclude_none=True)` flattens a nested `kwargs` dict at the top level.

```python
class SampleConfig(BaseModelKwargs):
    some_int: int
    nested_model: NestedModel
    kwargs: dict = Field(default_factory=dict)


cfg = SampleConfig(
    some_int=1, nested_model=NestedModel(some_str="hi"), kwargs={"extra": True}
)
cfg.to_kw(exclude_none=True)  # {"some_int": 1, "nested_model": ..., "extra": True}
```

**Config / Params separation**

- `src/ite_rapa_nui/config/` holds Pydantic `BaseModelKwargs` models that define the _shape_ of settings.
  Use `SecretStr` for every sensitive field.
  Never read env vars inside config models.
- `src/ite_rapa_nui/params/` holds plain classes that load _actual values_ and instantiate config models.
  Non-secret values are written as Python literals; env-switching is achieved via `match` on `env_type.stage` / `env_type.location`.
  Secrets are the only values loaded from `os.environ[VAR]` (raises `KeyError` naturally when missing).
- Every Params class accepts `env_type: EnvType | None = None` as its sole constructor argument.
  `__init__` only stores it and calls `_load_params()`.
  Loading is orchestrated via `_load_common_params()` then stage/location dispatch.
- Expose the assembled settings through `to_config()` returning the corresponding Pydantic model.
  Always mask secret fields in `__str__` using `[REDACTED]`.
- See `docs/guides/params_config.md` for the full reference with examples and common mistakes.

The canonical reference implementations are `src/ite_rapa_nui/config/sample_config.py` and `src/ite_rapa_nui/params/sample_params.py`.
`WebappParams` (`src/ite_rapa_nui/params/webapp/webapp_params.py`) is the exception: it reads its non-secret settings from env vars.

**FastAPI webapp factory**
`build_app()` in `src/ite_rapa_nui/webapp/main.py` calls `create_app()` from the `fastapi-tools` library (pinned by git tag in `pyproject.toml`) with the project's routers, static folder and templates folder.
Entry point for uvicorn: `ite_rapa_nui.webapp.app:app`.

The webapp has no login.
`fastapi-tools` v0.1.0 requires a Google config and mounts its `/auth` routes anyway, so `WebappParams.to_config()` passes a placeholder `GoogleOAuthConfig(client_id="")`; do not build features on those routes.

**Env-aware paths**
`IteRapaNuiPaths.load_config()` dispatches on `EnvLocationType` to set environment-specific paths.
Common paths (`root_fol`, `cache_fol`, `data_fol`, `static_fol`, `templates_fol`) are always set in `load_common_config_pre()`.

**`Singleton` metaclass**
Use `metaclass=Singleton` for any class that must have exactly one instance per process (e.g., `IteRapaNuiParams`).
Reset in tests by clearing `Singleton._instances`.

## Style rules

- Never use em dashes (`--`, `---` or the Unicode em dash character). Use a hyphen `-` or rewrite the sentence.
- Use `loguru` (`from loguru import logger as lg`) for all logging.
- Raise descriptive custom exceptions (e.g., `UnknownEnvLocationError`) rather than bare `ValueError`/`RuntimeError`.

## Documentation

Always keep the `docs/` folder updated at the end of a task.

### Docs folder

- `docs/` holds plain Markdown, read in the repo; there is no docs site build.
- `docs/guides/` holds narrative guides related to tooling, setup, and project conventions.
  They are not an API reference and should not be written in docstring style.
- `docs/library/` (create it when needed) holds descriptions of the core library code.
  This is not an API reference; write in narrative style with custom headings as needed.
- There is no generated API reference: write docstrings in the source code, and point to a source file by its path, e.g. `src/ite_rapa_nui/config/sample_config.py`.

### Docstring style

Use **Google style** throughout.

Standard sections use a label followed by a colon, with content indented by 4 spaces:

```python
def example(value: int) -> str:
    """One-line summary.

    Extended description as plain prose.

    Args:
        value: Description of the argument.

    Returns:
        Description of the return value.

    Raises:
        KeyError: If the key is missing.

    Example:
        Brief usage example::

            result = example(42)
    """
```

**Never use NumPy / Sphinx RST underline-style headers** (`Args\n----`, `Returns\n-------`, `Attributes\n----------`, etc.).

Rules:
- Section labels: `Args:`, `Returns:`, `Raises:`, `Attributes:`, `Note:`, `Warning:`, `See Also:`, `Example:`, `Examples:` - always with a trailing colon, never with an underline.
- `Attributes:` in class docstrings uses two levels of indentation: the attribute name at +4 spaces, its description at +8 spaces.
- Module docstrings are narrative prose. Custom topic headings (e.g., "Pattern rules") are written as plain labelled paragraphs (`Pattern rules:`) - no underline, no RST heading markup.
- `See Also:` lists items as bare lines indented under the section label, not as `*` bullets.

## Testing & scratch space

- Tests live in `tests/` mirroring `src/ite_rapa_nui/` structure.
- `scratch_space/` holds numbered exploratory notebooks and scripts. Not part of the package; ruff ignores `ERA001`/`F401`/`T20` in notebooks there.

## Linting notes

- `ruff.toml` targets Python 3.13 (`target-version = "py313"`) with `select = ["ALL"]`. Key ignores: `COM812`, `CPY001`, `D104`, `D203`, `D213`, `D413`, `FIX002`, `RET504`, `TD002`, `TD003`.
- Tests additionally allow `ARG001`, `INP001`, `PLR2004`, `S101`.
- Notebooks (`*.ipynb`) additionally allow `ERA001`, `F401`, `T20`.
- `scripts/*` additionally allows `INP001`, `T20`.
- `max-args = 10` (pylint).
- ruff, pyright, nbstripout and detect-secrets are pinned exactly in `pyproject.toml`, to the same version as their hook `rev` in `.pre-commit-config.yaml`. Move both together; `scripts/check_tool_pins.py` (the `tool-pins` hook) fails when they differ. Why and how: `docs/guides/pre_commit.md`, "Tool versions".

## End-of-task verification

After every code change, run the full verification suite before considering the task done:

```bash
make check
```

This runs `ruff check`, `pyright` and `pytest`.
Then update the docs.
