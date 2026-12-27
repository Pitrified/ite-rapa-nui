---
status: in progress
---

# Phase 7 - Language picker in the header, as 0.5.1

## Overview

Before the user sends the site to the speaker, the language choice moves from the Settings view to the header, where a visitor sees it on landing.
The message to the speaker says "solo hay que cambiar el idioma"; today that needs a visit to Settings.
In the user's words: a drop-down with the flag emoji, in the header of every page, so more languages can be added easily later.
It ships as 0.5.1, ahead of phase 6, which waits on the speaker and becomes 0.5.2 or later.
Context: [`00_start.md`](00_start.md) Q16 to Q18, the language settings of [`03_lesson_page.md`](03_lesson_page.md).

## Current state

- `web/js/settings.js` holds `LANGUAGES = ["en", "es"]`, the stored setting and the browser default.
- `web/index.html` holds two hand-written language radio buttons in the Settings view; `web/js/settings-view.js` keeps them in step and calls `onLanguage` in `web/js/main.js`, which reloads the strings and renders the view again.
- Language names are i18n keys (`language.en`, `language.es`), so today each name is translated into the page language.
- The header (`.site-header`) holds the title, the tagline and the nav; inside a lesson it shrinks (`body[data-view="lesson"]`).
- The drill at `web/words/` has its own English-only interface and a separate setting for the gloss languages.

## Goals

1. A native `<select>` in the header, on every view of the lesson page (path, lesson, settings, about), showing a flag emoji and the language's own name for each option, for example `🇬🇧 English`, `🇪🇸 Español` (Q16).
2. One list is the only place a language is declared: code, flag, own name.
   The select's options are built from it; adding a language is that list entry plus its `web/i18n/<code>.json`.
3. Changing the select saves the setting and swaps the interface and the meanings at once, as the radio buttons do now, and the choice survives a reload.
4. A tab icon for both pages, asked by the user on 2026-12-27: the reimiro of the Rapa Nui flag, as there is no flag emoji for it.
5. The header stays one row high enough on a 390 px wide phone, and inside a lesson it does not push the stage down.

## Plan

- `web/js/settings.js`: `LANGUAGES` becomes a list of `{code, flag, name}`, with `name` in the language itself (an endonym, so a reader finds their own language whatever the page language is).
  `readSettings` and the browser default read the codes from it.
- `web/index.html`: a `<select id="language-picker">` in `.site-header`, beside the nav, with a translated `aria-label` (`data-i18n-aria`, key `settings.language`); its options are filled by the code, not written in the HTML.
- A small module, `web/js/language-picker.js`, or a few functions in `settings-view.js` if that stays clearer: fill the options once from `LANGUAGES`, set the selected one, and on `change` save and call `onLanguage`.
- The Settings view: the language radio buttons and their code go (Q17); the hint "the meanings are shown in this language too" moves to the About view as its own line.
- `web/style.css`: the select styled to the palette (border, radius, min height 2.75 rem as the buttons), both themes; the header lays the nav and the picker on one line with wrapping on narrow screens; the compact lesson header keeps it.
- A change during a lesson redraws the current screen in the new language, at the same step, through a `redrawRun()` exported by `web/js/player.js` and called from `onLanguage`:
  the label and title, and the current part's render function.
  Two cases need care, because a render today has side effects or loses state:
  the end screen calls `recordRun` when drawn, so the record moves to where the end part is entered and a redraw does not record twice;
  an answered practice question, redrawn, would take a second answer and count it, so the run keeps the answer of the current screen (`run.answered`, cleared when the run moves on), a redraw restores its feedback and the Continue button, and the exercise's answer callback ignores any answer once the screen is answered.
- `web/i18n/{en,es}.json`: drop the `language.*` keys if nothing uses them any more; the hint "the meanings are shown in this language too" goes where Q17 puts it.
- Tests in `tests/web/test_lessons_page.py`:
  the picker is visible on each of the four views;
  its options come from the list (two now, in order, with flag and name);
  choosing Español swaps the nav, `<html lang>` and the meanings, and survives a reload (the existing test, moved to the picker);
  the browser-default test still passes.
- `docs/guides/web_page.md`: the module table, the settings part, and "to add a language" become: add `web/i18n/<code>.json` and an entry in `LANGUAGES`, plus glosses in that language in the data for the meanings.
- Release: version 0.5.1 in `pyproject.toml`, `uv.lock`, the build and the docs footer example, as in phase 5; then the user pushes and merges, and the live page is checked as in phase 5, with the picker on each view.

## Out of scope

- A third language: the meanings come from the glosses in `data/`, which hold English and Spanish only; a new interface language with no glosses would need a fallback decision of its own.
- The drill at `web/words/`, per Q18.
- Images instead of emoji for the flags.

## Pitfalls

- Windows does not draw flag emoji: it shows the two letters (`GB`, `ES`) instead.
  The language name beside the flag keeps each option clear there; nothing is shown by flag alone.
- A flag stands for a country, not a language (Q16); the name beside it is what a reader goes by.
- The select's own font: emoji in `<option>` follow the system font, so the flags look a little different per phone; acceptable.
- The view must render again after a change without losing a lesson in progress: today the change happens in Settings, outside a lesson, so a change in the middle of a lesson is new.
  The run state lives in the player; check that `onLanguage` re-renders the current step rather than restarting or dropping the lesson, and test it.

## Done when

- The picker is in the header on all four views, at 390x844 and on a desktop width, in both themes.
- Changing it mid-lesson keeps the lesson at its step, with the interface and meanings in the new language.
- `make check` passes, with the new tests.
- The user has looked at it on a phone before the release.
- After the user's push: 0.5.1 live and checked as in phase 5.

## What the implementation found

- The plan's layout put the picker beside the nav; the Spanish nav plus the picker is wider than a 390 px screen, so on the landing the picker took a row of its own.
  It now sits at the right of the title on every view (`.header-top`), which is also the most visible place.
- `onLanguage` now also redraws the path, since the picker can change the language while the path is shown.
- A redrawn question that was not yet answered is a fresh exercise: the choices are shuffled again, and a half-built order or match starts over.
  A redrawn answered one is locked with the right choice marked; order and match show their starting layout, disabled, rather than the solved one. Score and feedback are right in both cases.
- Built in `fd3fdce`; 314 tests pass. Waiting for the user's look on a phone before the 0.5.1 release.
- The tab icon: a drawn reimiro of our own did not come close, so at the user's word the icon is the public-domain Commons file "Flag of Rapa Nui, Chile.svg", cropped to a square around the reimiro, red `#e3342f` as on the flags in photos, numbers rounded to one decimal: 8.4 KB down to 5 KB.
  The source packs numbers with no separator (`1.2.5`), so rounding first broke the shape until each number got a space before it.
