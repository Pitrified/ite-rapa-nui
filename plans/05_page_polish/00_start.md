---
status: in progress
priority: 1
description: |
  Small page steps: a visible version (and the deployed commit) to tell a fresh deploy from a cached one, a light / dark theme switch, and a Settings view.
  The Settings view is where 06_topics_cefr adds its filters.
comment: |
  Asked by the user on 2026-12-14 with 06_topics_cefr and 07_vocabulary_pass: "plan all, commit, usual loop".
---

# Page polish

## Idea

The user's words: "a version like 0.0.1 on the page so we can see the live status while reloading; dark and light theme; a settings page".

## Current state

- `pyproject.toml` has `version = "0.1.0"`; nothing shows a version on the page.
- `web/style.css` already follows the system theme (`prefers-color-scheme`), with no way to choose.
- `web/app.js` stores progress in `localStorage` (`ite-rapa-nui:progress:v1`); the card direction resets on reload; "Reset my progress" sits under the cards.
- GitHub Pages serves files with a ten-minute cache, so a reload right after a push can show the old page: the version is how to tell.

## Decisions

Taken by the main agent under the user's "plan all ... usual loop"; each is reversible.

- One version for the project and the page: `pyproject.toml`'s `version`, copied by `make build` into the built JSON (`app_version`).
  Bump rule: the minor for each folder that changes the page (this one 0.2.0, then 0.3.0, 0.4.0), the patch for a fix in between.
  A test checks the built JSON carries the current version, so a bump without a rebuild fails `make check`.
- The deployed commit: the Pages workflow writes `web/build.json` (`{"commit": <sha>, "deployed": <UTC time>}`) into the uploaded folder, never committed; the page fetches it with `cache: "no-store"` and shows `v0.2.0 · abc1234`, or `v0.2.0 · local` when the file is missing.
  The commit is the live-status signal: it changes on every deploy, the version only on a bump.
- Theme: System (default), Light, Dark; the choice sets `data-theme` on `<html>`, CSS overrides the system colors for it; stored in settings.
- Settings is a fourth tab: theme, the card direction (kept across reloads), which gloss languages to show (English, Spanish, at least one), "Reset my progress" (moved here), and the version line.
  Settings live in `localStorage` under `ite-rapa-nui:settings:v1`, apart from progress.

## Out of scope

- Topic and level filters: `06_topics_cefr` adds them to this Settings view.
