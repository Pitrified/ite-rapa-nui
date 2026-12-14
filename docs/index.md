# ʻite

ʻite is Rapa Nui for "to know, to recognize, to see".
This repo is for learning very basic Rapa Nui, with something a little more interactive than a word list.

Today it holds a Python package, `ite_rapa_nui`, a small FastAPI webapp, a first slice of Rapa Nui data and a static flashcard page built from it.

## Features

- **Modern Python**: Python 3.14, managed with [uv](https://docs.astral.sh/uv/)
- **Code quality**: Ruff, Pyright and pre-commit hooks
- **Testing**: Pytest
- **Webapp**: FastAPI on top of `fastapi-tools`, with Jinja2 templates and HTMX, without a login
- **Params**: a Singleton params system that separates the shape of settings from their values

## Quick Start

```bash
git clone https://github.com/Pitrified/ite-rapa-nui.git
cd ite-rapa-nui

# Install dependencies
make sync

# Run lint, type check and tests
make check
```

## Project Structure

```
ite-rapa-nui/
├── src/ite_rapa_nui/     # Main application code
│   ├── config/           # Pydantic models for typed settings
│   ├── data_models/      # Pydantic base models
│   ├── lexicon/          # Language data rows, loader and checks
│   ├── metaclasses/      # Custom metaclasses
│   ├── params/           # Parameters and paths
│   └── webapp/           # FastAPI app, routers, services
├── data/                 # Rapa Nui language data, JSONL tables
├── web/                  # Static flashcard page and its built data
├── templates/            # Jinja2 pages and partials
├── static/               # Project CSS and images
├── tests/                # Test suite
├── docs/                 # Guides (you are here)
├── scripts/              # Helper scripts
├── scratch_space/        # Experimental notebooks
└── plans/                # Numbered feature plans
```

## Next Steps

- [Getting Started](getting-started.md) - Set up your development environment
- [Guides](guides/uv.md) - Learn about the tools used in this project
- [Params / Config pattern](guides/params_config.md) - The settings architecture; the reference code is `src/ite_rapa_nui/config/sample_config.py` and `src/ite_rapa_nui/params/sample_params.py`
- [Data model](guides/data_model.md) - The language data tables, ids, provenance and the data check
- [Web page](guides/web_page.md) - Build the lexicon JSON and open the static flashcard page
- [Webapp setup](guides/webapp_setup.md) - Run and extend the webapp
- [Continuous integration](guides/ci.md) - What the GitHub Actions workflows run
- [Contributing](contributing.md) - How to contribute to this project
