---
status: done
---

# Phase 1 - Baseline install and checks

## Overview

Nothing has been installed or checked in this repo yet.
Run the template's own gates before removing anything, so a failure later can be told apart from one the template already had.
Context: [`00_start.md`](00_start.md).

## Goals

1. A working `.venv` and a `uv.lock`.
2. A record of what `make check` and `make docs-build` report on the untouched template.

## Plan

- `make sync` (`uv sync --all-extras --all-groups`).
  It fetches `fastapi-tools` from GitHub over HTTPS at the `v0.1.0` tag.
- `make check` (ruff, pyright, pytest) and `make docs-build`; record the results in the Log.
- If ruff fails with CPY001 on every file (the template's known issue, `scratch_space/issue_ruff_cpy001.md`), ignore CPY001 in `ruff.toml` here, since it is a template defect and not part of this project.
  Any other failure is recorded, not fixed, unless the fix is equally local.
- Fix `.gitignore`: it ignores the directories `static/css` and `static/img`, so its `!static/css/app.css` and `!static/img/logo.svg` exceptions never apply (git does not re-include a file whose parent directory is excluded), and the bootstrap commit left both files out.
  Ignore the contents (`static/css/*`) instead and commit the two files.
- Install the pre-commit hooks (`uv run pre-commit install`) and run them once over all files; record the result.

## Out of scope

- Removing anything (phases 2 to 4).
- Changing the Python pin.

## Done when

- `uv.lock` exists and `make check` is green, or each failure is recorded in the Log with its cause.

## What the implementation found

- On the untouched template: pyright 0 errors, pytest 78 passed, `make docs-build` built (INFO notes about relative links into the API reference only); ruff failed with CPY001 on all 46 Python files and nothing else, under ruff 0.17.7.
- The bootstrap commit had left out `static/css/app.css` and `static/img/logo.svg` (the `.gitignore` defect above); tests passed only because the files were on disk.
- `pre-commit run --all-files` failed the template's own `tool-pins` hook: the hook revs (ruff 0.15.6, pyright 1.1.408, nbstripout 0.9.1) lagged what `uv.lock` resolved (0.17.7, 1.1.414, 0.9.2).
  Pinned the three with `==` in `pyproject.toml` and moved the hook revs to match; the hooks then all pass.
- `.gitignore` ignores `data/` and `cache/` (only their `.gitkeep` is tracked). The roadmap keeps the JSONL data in the repo, so the data-model folder has to pick a tracked location or change that rule.
- There is no `LICENSE` file, here or in the template, although the roadmap says the code keeps the template's license; raised as `00_roadmap/00_start.md` Q9.
