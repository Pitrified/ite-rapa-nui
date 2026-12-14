---
status: done
---

# Phase 2 - Settings view and theme

## Overview

A Settings tab with the theme switch and the drill preferences.
Context: [`00_start.md`](00_start.md); after [`01_version.md`](01_version.md).

## Goals

1. Settings tab: theme (System / Light / Dark), card direction, gloss languages shown (English, Spanish, at least one stays on), Reset my progress, version line.
2. The theme applies before the first paint (no flash of the wrong theme), and follows the system when set to System.
3. Settings persist across reloads in `ite-rapa-nui:settings:v1`; a bad or old stored value falls back to the defaults.

## Plan

- CSS: keep the variables; `:root[data-theme="dark"]` and `:root[data-theme="light"]` set them explicitly; `@media (prefers-color-scheme: dark)` applies only when `data-theme` is absent.
- A small inline script in `<head>` reads the stored theme and sets `data-theme` before CSS paints.
- Controls are native: radio buttons for the theme and direction, checkboxes for languages, with labels; keyboard and screen-reader usable.
- Page tests: switching theme sets `data-theme` and survives a reload; turning off English hides English glosses; the last language cannot be turned off; the direction survives a reload; reset clears progress.
- Contrast check of both themes' text and accent colors (WCAG AA 4.5:1), computed, not eyeballed.
- Docs: the Settings view in `docs/guides/web_page.md`.

## Done when

- `make check` green including the new page tests; the user sees both themes after the push.

## What the implementation found

- Tab order: Cards, Conversation, Sources, Settings; the cards' direction button and the Settings radios write the same setting.
- Contrast computed for both palettes: every text and accent pair is 6.1:1 or more; the decorative `--border` outlines are under 3:1 and were left (not controls).
- Conversation translations ignore the language setting, as documented.
- Tests: 203 to 219, by a subagent; reviewed and rerun by the main agent.
