# Continuous integration

The repo is public at `github.com/Pitrified/ite-rapa-nui`, and GitHub Actions runs its gates on GitHub's machines.
Nothing here runs locally: the same checks run locally through `make check` and the pre-commit hooks.

## CI workflow

`.github/workflows/ci.yml` runs on every push to `main`, on every pull request, and by hand from the Actions tab.
It installs uv and Python 3.14, syncs every extra and group from `uv.lock` (`--locked`, so a lock out of date with `pyproject.toml` fails), installs the Playwright Chromium build, then runs:

- `make check`: ruff, pyright and pytest, including the page tests in headless Chromium;
- `make data-check`: the language data checker;
- `pre-commit run --all-files`: the hooks, which add the tool pins check and detect-secrets to what `make check` covers.

A clean machine catches what a local run cannot: a file used but never committed, or a dependency that installs here but not from scratch.
The badge at the top of the README shows the state of `main`.

## Action versions

Each action is pinned to its major tag, except `astral-sh/setup-uv`, which publishes no major tag and is pinned to a release.
Bump them by reading each action's latest release on GitHub.
