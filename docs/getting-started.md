# Getting Started

This guide will help you set up your development environment and get started with the project.

## Prerequisites

- Python 3.14
- [uv](https://docs.astral.sh/uv/) package manager

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Pitrified/ite-rapa-nui.git
cd ite-rapa-nui
```

### 2. Install Dependencies

```bash
# Install all dependencies (extras and groups)
make sync

# Or install specific groups
uv sync --group test    # Testing only
uv sync --group lint    # Linting only
```

### 3. Verify Installation

```bash
# Lint, type check and test
make check
```

## Development Workflow

`make help` lists every target; see the [Makefile guide](guides/makefile.md).

### Running Tests

```bash
uv run pytest
uv run pytest -v              # Verbose output
uv run pytest tests/config/   # Run specific test directory
```

### Code Quality

```bash
# Lint and format
uv run ruff check .
uv run ruff format .

# Type checking
uv run pyright
```

### Pre-commit Hooks

Pre-commit hooks are configured to run automatically on each commit:

```bash
# Install hooks (first time only)
uv run pre-commit install

# Run manually on all files
uv run pre-commit run --all-files
```

## Environment Configuration

The project expects environment variables to be stored in `~/cred/ite-rapa-nui/.env`.
`nokeys.env` lists them with sample values; the webapp needs `SAMPLE_API_KEY` to start.

Never commit `.env` files or secrets to the repository.

## Running the Webapp

```bash
uv run uvicorn ite_rapa_nui.webapp.app:app --reload
```

See the [webapp setup guide](guides/webapp_setup.md) for the endpoints and settings.
