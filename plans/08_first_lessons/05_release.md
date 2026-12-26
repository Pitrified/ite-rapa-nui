---
status: done
---

# Phase 5 - Release 0.5.0

## Overview

Ships the lessons as 0.5.0 once phase 4 is done, before the speaker check (`00_start.md` Q15): unconfirmed phrases carry the AI generated mark, as all such rows do now.
Context: [`00_start.md`](00_start.md), depends on [`04_look.md`](04_look.md).

## Plan

Reviewed 2026-12-26: the version lives in `pyproject.toml` and `uv.lock`, the built JSON carries it as `app_version`, and `docs/guides/web_page.md` shows it in its footer example.

- Version 0.5.0 in `pyproject.toml`, `uv lock`, `make build`, the docs example; `make check`.
- Merge `feat/08_first_lessons` into `main` and push: both are the user's call, asked for, not done by the loop.
- After the push, read the Actions runs through the public API and check the live page in headless Chromium.

## Done when

- The version is 0.5.0 and `make check` passes.
- After the user's push: CI and Pages green, and the live page checked in a headless browser (path, one lesson, both languages, the drill at `words/`).

## What the implementation found
- `main` fast-forwarded to `6d616b1` at the user's go; the user pushed it.
- CI and Pages green on `6d616b1`.
- The live page, checked in headless Chromium at 390x844 with an English and a Spanish browser: footer `v0.5.0 · 6d616b1`, 13 path entries, lesson 1 run through to 13 of 13 in each language ("Acertaste 13 de 13 preguntas."), the drill at `words/` showing a card, no console error.
