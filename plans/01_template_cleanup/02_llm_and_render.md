---
status: done
---

# Phase 2 - Remove LLM extras and Render

## Overview

Roadmap Q8: no LLM calls from the repo's code, no Render deploy.
No source file imports an LLM library, so this is mostly dependencies, config and text.
Context: [`00_start.md`](00_start.md), after [`01_baseline.md`](01_baseline.md).

## Goals

1. No LLM dependency in `pyproject.toml` or `uv.lock`.
2. No Render config or `RENDER` location in code, tests, env files or docs.

## Plan

- `pyproject.toml`: remove `chroma-haystack`, `haystack-ai`, `ollama-haystack`, `openai`, `tiktoken`; then `make sync` to update the lock.
- Delete `render.yaml`.
- `params/env_type.py`: remove `EnvLocationType.RENDER`.
  If `LOCAL` is then the only location, keep the enum anyway: the params pattern dispatches on it, and removing the location axis is a larger change than this cleanup.
- Remove the Render branches: `load_render_config` in `params/ite_rapa_nui_paths.py`, the Render redirect URI and `PORT` override in `params/webapp/webapp_params.py`, the Render case in `params/sample_params.py`.
- Update the tests that cover those branches.
- Grep for `render`, `haystack`, `openai`, `ollama`, `tiktoken`, `chroma` outside `plans/`; fix what is left in code and tests here, leave prose in docs and instructions to phase 4.

## Out of scope

- The Google login (phase 3).
- Rewriting docs and instructions (phase 4).

## Done when

- `make check` is green.
- The grep finds no hit in `src/`, `tests/`, `pyproject.toml`, `nokeys.env`, or the top-level config files.

## What the implementation found

- The two prod tests in `test_webapp_params.py` used the Render location only incidentally; they now run on `LOCAL`. Three Render-only tests went: 78 tests to 75.
- `uv.lock` lost about 1250 lines with the LLM packages.
- `ruff format --check .` reports 8 Markdown files (the agent files, the copilot instructions, three docs pages) that ruff 0.17 would reformat; `make check` and the pre-commit hook do not run that check on Markdown. Phase 4 rewrites or deletes all 8.
