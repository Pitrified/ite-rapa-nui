---
status: done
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

### Step 1: move the drill (done, `8821b15`)

`web/index.html`, `app.js`, `style.css` are now `web/words/`, with `../build.json` and `../data/lexicon.json`;
the page tests are `tests/web/test_words_page.py`, opening `words/`, and the server and browser fixtures are in `tests/web/conftest.py`.

### Step 2: the lesson page

Files, all new, plain ES modules (`<script type="module">`), no build step, no dependency, no CDN:

- `web/index.html`: the shell: header, `<main>` with one section per view (path, lesson, settings, about), footer with `#version`; every visible string carries a `data-i18n` key.
  The same inline `<head>` script as the drill sets the stored theme before the first paint, from the lesson settings key.
- `web/style.css`: the lesson page's own styles, with the drill's light and dark palettes copied as the start (phase 4 redoes the look); usable on a 360 px wide phone, tap targets at least 44 px.
- `web/i18n/en.json`, `web/i18n/es.json`: flat `{key: string}` maps with `{name}` placeholders; plural keys as `key.one` / `key.other`.
- `web/js/i18n.js`: `loadLanguage(lang)` fetches the strings, `t(key, values)` returns one string (falls back to English, then to the key, and logs a console warning on a missing key), `plural(key, n, values)` picks the form with `Intl.PluralRules`, `applyStrings(root)` fills every `[data-i18n]` element's text (and `[data-i18n-aria]` for `aria-label`), and sets `<html lang>`.
  Every visible string of the lesson page goes through it; no string is built inline in the rendering code.
- `web/js/data.js`: loads `data/lexicon.json`; indexes cards, sentences, conversations and lessons by id; `meaning(item, lang)` returns a card's lead gloss or a sentence's translation in the page language.
- `web/js/progress.js`: `localStorage` key `ite-rapa-nui:lessons:v1`, `{lessonId: {done: true, best: <right answers>, total: <questions>}}`; read, write, reset; a broken stored value is dropped, as the drill does.
- `web/js/settings.js`: `localStorage` key `ite-rapa-nui:lessons-settings:v1`, `{language: "en" | "es", theme: "system" | "light" | "dark"}`.
  The language defaults to `es` when `navigator.language` starts with `es`, else `en`.
  The interface language is also the meaning language (`00_start.md` Q14).
- `web/js/path.js`: the path view: lessons and reviews in `number` order, each a button with its emoji, its label ("Lesson 3" counts lessons only, a review reads "Review"), its title, and a done mark; the first lesson not done is marked "next".
  Nothing is locked.
- `web/js/exercises.js`: the exercise types, each one function of the same shape, `(question, ui) -> void`, rendering into a container and calling `ui.answer(isRight)` once.
  The types: pick the meaning (a Rapa Nui card or sentence, four meanings to choose from), pick the Rapa Nui (a meaning, four Rapa Nui choices), match pairs (up to four cards and their meanings in two shuffled columns, tap one then its pair), put in order (a sentence's words as shuffled tiles, tap them into a line; punctuation stays on its word), pick the reply (a line of the exchange, choose the next line among three).
  Wrong choices (distractors) come from the same lesson first, then from earlier lessons, never the right answer twice.
- `web/js/player.js`: one lesson run, in three parts.
  Meet: each item one at a time, Rapa Nui large (`lang="rap"`), the respelling with an "AI" mark, the emoji, the meaning; "Next".
  Practice: a queue built from the items: per card a pick-the-meaning and a pick-the-Rapa-Nui, one match-pairs when the lesson has four cards or more, per sentence of two words or more a put-in-order, per exchange line after the first a pick-the-reply; shuffled, about 12 to 16 questions.
  A wrong answer shows the right one, and the question comes back once at the end.
  Exchange: the closing conversation, line by line on tap, each line with its translation and respelling.
  End: right answers out of questions, saved to progress; "Back to the path" and "Next lesson".
  A review has no meet and no exchange: its practice draws from the items and exchanges of the lessons it covers, about 16 questions.
- `web/js/main.js`: loads settings, strings and data, wires the views and the URL hash (`#/`, `#/lesson/<id>`, `#/settings`, `#/about`), so the browser back button works.
- Settings view: language (English, Español), theme (system, light, dark), reset progress.
- About view: what the page is, the sources and licenses from the data, and what the "AI" mark means; the footer shows `v<version> · <commit>` as the drill does (from `build.json`, absent locally).
- AI marks: a card or sentence whose `origin` is `ai_generated` shows a small "AI" badge; every respelling shows one.

Tests, `tests/web/test_lessons_page.py`, using the `conftest.py` fixtures:
the path lists 13 entries in order with the right labels; a full run through lesson 1 by always choosing the right answer (the test reads the right answer from the data or from a `data-right` attribute the page sets for this purpose) ends with the full score and marks the lesson done, which survives a reload; one wrong answer brings the question back; each exercise type renders and accepts the right answer; the language switch to Español changes the interface and the meanings and survives a reload; the hash route opens a lesson directly; no console error during a run.

Docs: `docs/guides/web_page.md` rewritten for the two pages: the lesson page as the landing, the drill at `words/`, the strings files and how to add one, the storage keys, the tests.
## Out of scope

- Colors, type and layout past what is needed to use it (phase 4).
- Any link from the lessons to the drill.

## Done when

- `make check` passes, with the new page tests and the moved drill tests.
- A run through lesson 1 in a headless browser, in English and in Spanish, works with no console error.
- The user has tried it on a phone (served locally or from the branch) and said it works.

## What the implementation found
- Step 2 went to a subagent with this sub-plan as its spec; the main agent reviewed the modules, the screenshots at 390x844 and reran `make check` (304 tests: 39 drill, 21 lesson page).
- `.gitignore` ignored `*.json`, so `web/i18n/*.json` needed an exception, as `web/data/lexicon.json` has.
- Choices made where the spec was open: sentences also get a pick-the-meaning; distractors never share a text or a meaning with the answer (so the two ʻiorana senses never meet in one question); only first tries score; finishing marks a lesson done whatever the score; reviews show "Lessons 1 to 4" as their title; the respelling shows only with the English interface (Q12); the AI badge reads "IA" in Spanish; the exchange shows "Speaker A" rather than the conversation title, which the data has in English only.
- A module the spec did not list, `questions.js`, builds the queue apart from `exercises.js`, which only renders.
- Lesson 1 asks 13 questions; a review draws 16 from its pool (about 55 for review 1).
- The user tried it on a phone (served from the box over Tailscale): it works and the exercises look good; the closing exchange makes the page scroll, which goes to phase 4.
