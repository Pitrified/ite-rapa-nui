# ʻite

[![CI](https://github.com/Pitrified/ite-rapa-nui/actions/workflows/ci.yml/badge.svg)](https://github.com/Pitrified/ite-rapa-nui/actions/workflows/ci.yml)

ʻite is Rapa Nui for "to know, to recognize, to see".
This repo is for learning very basic Rapa Nui, with something a little more interactive than a word list.
Today it holds a Python package, `ite_rapa_nui`, a small FastAPI webapp, about 300 Rapa Nui words in `data/` (with topics and CEFR levels) and a static flashcard page in `web/`.

## Installation

Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/), then install the package with all extras and dependency groups:

```bash
make sync
```

`make help` lists every target.

## Checks

Run lint, type check and tests:

```bash
make check
```

Or one at a time:

```bash
uv run ruff check .
uv run ruff format .
uv run pyright
uv run pytest
```

## Flashcard page

The page is live at <https://pitrified.github.io/ite-rapa-nui/>.
To run it locally, build the page data from `data/` and serve the page:

```bash
make build
make web
```

Then open `http://localhost:8000`.
`make build` checks the data first and writes `web/data/lexicon.json` from the accepted rows only; the file is committed.
See [`docs/guides/web_page.md`](docs/guides/web_page.md) for the JSON and the page.

## Environment variables

Create a `.env` file at `~/cred/ite-rapa-nui/.env`; `nokeys.env` lists the variables with sample values:

```bash
# standard env var to check for env vars loading
ITE_RAPA_NUI_SAMPLE_ENV_VAR=sample

# read by SampleParams; the app does not start without it
SAMPLE_API_KEY=sample

# required in production, generated at startup in dev
SESSION_SECRET_KEY=some-secret-value
```

Never commit the `.env` file.
For VSCode to recognize the environment file, add the following line to the workspace settings file (`.vscode/settings.json`), with an absolute path:

```json
"python.envFile": "/home/<user>/cred/ite-rapa-nui/.env"
```

## Webapp

Start the development server:

```bash
uv run uvicorn ite_rapa_nui.webapp.app:app --reload
```

The app has no login.
See [`docs/guides/webapp_setup.md`](docs/guides/webapp_setup.md) for the endpoints and settings.

## Pre-commit

Install the hooks:

```bash
uv run pre-commit install
```

Run them against all the files:

```bash
uv run pre-commit run --all-files
```

## Docs

Guides live in [`docs/`](docs/index.md), as plain Markdown.

## License

The code is under the MIT License, in [`LICENSE`](LICENSE).
The Rapa Nui language data (words, glosses, sentences, conversations) is under Creative Commons Attribution-ShareAlike 4.0 International, in [`LICENSE-DATA`](LICENSE-DATA), as the Wiktionary content it may draw on requires.
Each data row records its source, for attribution.
