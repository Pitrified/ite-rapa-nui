---
status: planned
---

# Phase 3 - Lesson path and exercises on the page

## Overview

Makes the lesson path the landing of the page, with the lesson player, the six exercise types and the English and Spanish interface.
The drill moves to `web/words/`, unlinked and working.
Context: [`00_start.md`](00_start.md), depends on [`02_lessons_in_data.md`](02_lessons_in_data.md).

## Goals

1. The drill at `web/words/`, unchanged but for its paths (`../data/lexicon.json`, `../build.json`), with its tests following it.
2. A new `web/index.html` showing the path: lessons 1 to 10 and the three reviews, each with its emoji, title and done state.
3. A lesson player: meet each item, then the exercises (pick the meaning, pick the Rapa Nui, match pairs, put a phrase in order, pick the reply), then the closing exchange.
4. The interface in English or Spanish, picked in Settings; the same setting picks the meaning language.

## Plan

- Move the drill first, in its own commit, and check that `tests/web/test_page.py` passes against `web/words/` before any new page code.
- An interface strings module, `web/i18n.js`, with `web/i18n/en.json` and `es.json`: it loads the language, fills every `data-i18n` element and gives one `t(key, values)` call to the code; counts go through `Intl.PluralRules`.
  Every visible string of the lesson page goes through it, and no string is built inline in the rendering code.
- The lesson page code split by concern, in plain ES modules with no build step: data and progress, the path, the player and its exercise types, settings.
  Each exercise type is one function with the same shape (it takes the items, renders, reports right or wrong), so adding or removing one touches one place.
- Progress per lesson in `localStorage` under a new key, apart from the drill's.
- The footer keeps `v<version> · <commit>`; the Sources page carries over, translated.
- Playwright tests in `tests/web/` for the path, one run through a lesson, each exercise type, the language swap surviving a reload, and the drill at its new path.

## Out of scope

- Colors, type and layout past what is needed to use it (phase 4).
- Any link from the lessons to the drill.

## Done when

- `make check` passes, with the new page tests and the moved drill tests.
- A run through lesson 1 in a headless browser, in English and in Spanish, works with no console error.
- The user has tried it on a phone (served locally or from the branch) and said it works.

## What the implementation found
