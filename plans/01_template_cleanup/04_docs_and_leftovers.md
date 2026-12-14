---
status: planned
---

# Phase 4 - Docs, instructions, leftovers

## Overview

After phases 2 and 3 the code is what it will be; this phase makes the text match it and removes the template's leftovers.
It follows `00_start.md` Q3 a, Q4 a and Q5 a.
Context: [`00_start.md`](00_start.md), after [`03_webapp_no_login.md`](03_webapp_no_login.md).

## Goals

1. Instructions and README describe ʻite, not the template.
2. No template-only file left.

## Plan

- `.github/copilot-instructions.md`: rewrite the overview and the architecture table for ʻite (Q4 a); keep the style, testing and lint sections.
  `CLAUDE.md` imports it, so check it reads well as Claude's instructions too.
- Delete `.github/agents/` and `.github/prompts/` (Q4 a).
- MkDocs (Q3 a): delete `mkdocs.yml` and `.github/workflows/docs.yml`, the `docs` dependency group, and the `docs`/`docs-build` Makefile targets; keep `docs/` as Markdown, update `docs/index.md` and `docs/getting-started.md`; in `docs/guides/webapp_setup.md` and `docs/guides/params_config.md`, remove the parts about Google, Render and the AI layer.
- `README.md`: what ʻite is, how to install and run the checks and the webapp.
  It describes the project in its own words and does not link into `plans/`.
- Delete `README_POST_CREATE.md`.
- `Makefile`: remove `dev-sample-lib`, `undev` and the DEPS notes if no internal library is installed from a local path.
- `nokeys.env`: remove `SAMPLE_API_KEY` only if the sample params no longer read it; otherwise leave it with the sample.
- `pyproject.toml`: a real description.
- `scratch_space/` (Q5 a): delete the two sample folders, the post-rename checklist and the CPY001 issue draft.
- Run `uv run --no-sync ruff format --check .` and format the Markdown files that remain, so the check is clean (phase 2 found 8 flagged).
- Final grep for `template`, `Haystack`, `OpenAI`, `Render`, `Google`, `rename-project` outside `plans/`.

## Out of scope

- Docs for features that do not exist yet (data model, site).

## Done when

- `make check` is green.
- The final grep finds only intended hits.

## What the implementation found
