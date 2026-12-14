---
status: planned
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
- Install the pre-commit hooks (`uv run pre-commit install`) and run them once over all files; record the result.

## Out of scope

- Removing anything (phases 2 to 4).
- Changing the Python pin.

## Done when

- `uv.lock` exists and `make check` is green, or each failure is recorded in the Log with its cause.

## What the implementation found
