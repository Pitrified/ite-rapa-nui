# implementation tracking

The page becomes a short path of first lessons for a visitor: A1 and A2 split into small ordered lessons, tap-only exercises, a nicer look; the broad drill keeps working, unlinked from the landing.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- The lessons draw on the 07 data; nothing is deleted.
- The general-knowledge direction and the culture links are parked folders (09, 10).
- Lessons are numbered Lesson 1, 2, ...; the order follows usefulness, not CEFR (`00_start.md` Q2, Q3).
- The whole interface swaps between English and Spanish (`00_start.md` Q7).

## Phases

| #  | Phase                                  | Plan                                                               | Status  |
| -- | -------------------------------------- | ------------------------------------------------------------------ | ------- |
| 1  | Syllabus and phrases, for review       | [`01_syllabus_and_phrases.md`](01_syllabus_and_phrases.md)         | done    |
| 2  | Lessons in the data model and build    | [`02_lessons_in_data.md`](02_lessons_in_data.md)                   | done    |
| 3  | Lesson path and exercises on the page  | [`03_lesson_page.md`](03_lesson_page.md)                           | done    |
| 4  | Look: palette, type, layout            | [`04_look.md`](04_look.md)                                         | done    |
| 5  | Release 0.5.0                          | [`05_release.md`](05_release.md)                                   | done    |
| 6  | Speaker check, as 0.5.x                | [`06_speaker_check.md`](06_speaker_check.md)                       | draft   |
| 7  | Language picker in the header, 0.5.1   | [`07_language_picker.md`](07_language_picker.md)                   | in progress |

Phase 1 stops for the user's review of the syllabus; phase 3 stops for a try on a phone; phase 4 for the user's read of the look.

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-26 : bootstrapped from the user's note; current state read (A1 77 cards, 4 sentences, 1 conversation); open phrase sources searched: the Italian Wikivoyage phrasebook is the one openly licensed lead; Q1 to Q9 raised; 09 and 10 created as parked drafts.
- 2026-12-26 : folded in `00_start.md` Q1: the drill stays working, unlinked from the landing; serving it is decided later.
- 2026-12-26 : folded in `00_start.md` Q2 to Q9: numbers split into one-two-three (lesson 3, ordering) and four-to-ten (lesson 8); lessons numbered, no CEFR steps; the interface in English and Spanish; the rest as recommended; raised Q10 to Q14 (how to swap the language, reviews, respelling readers, where the drill lives, one language setting).
- 2026-12-26 : folded in `00_start.md` Q10 to Q12: interface strings with no dependency, one clean module; reviews after lessons 4, 7, 10; respelling for English readers only.
- 2026-12-26 : folded in `00_start.md` Q13 and Q14 (drill to `web/words/`; one language setting); wrote sub-plans 01 to 03 in full, 04 and 05 as drafts; raised Q15 (release before or after the speaker check).
- 2026-12-26 : folded in `00_start.md` Q15: release first, then check; phase 5 split into 05 release and 06 speaker check.
- 2026-12-26 : phase 1 review: the sub-plan claimed Wiktionary usage examples, but no row has examples; corrected to the phrasebook entries. Then read the sources: Wikivoyage it is a redirect with no phrasebook; Wiktionary only thanks, yes, how are you; IDS filled no, how much, where, cave, name, statue, food. Wrote `01.1_syllabus.md` (moai without ʻ and ʻiŋoa with it, per IDS) and `01.2_check_sheet.md` (16 phrases, 10 questions); waiting for the user's review.
- 2026-12-26 : phase 1 closed: the user approved the syllabus as written; the check sheet gained a Spanish column for the questions. Closing review: the syllabus ids were read from `data/` and the built JSON; the sentence count is left to phase 2 as stated.
- 2026-12-26 : phase 2 review: `merge_batch` takes only four tables and never edits a row, so it gains sentences, conversations and lessons, and the ʻiŋoa and moʻai changes go through a one-off edit script; lessons point at built cards and sentences by id rather than copying them; a lesson with an unbuilt item is a build error. Sub-plan corrected.
- 2026-12-26 : phase 2 done. Code (`278ed3a`): lessons table and model, respelling and emoji fields, lesson checks, merge of sentences, conversations and lessons, lessons in the build with `LessonNotBuiltError`; 283 tests. Data (`5166945`): 6 concepts, 8 lemmas, 7 senses, 15 glosses, 17 sentences, 6 conversations, 13 lessons; ʻiŋoa accepted, moʻai rejected for moai; 390 cards. Found: the drill tests assumed one conversation (fixed in the tests); Tomás failed the spelling check (now Hotu). Closing review: docs carry no stale counts; `make check` green.
- 2026-12-26 : phase 3 review: the sub-plan holds against the code; added the page design (files, modules, exercise generation, storage keys, hash routes, tests) as the spec for the code step. Step 1 done (`8821b15`): the drill at `web/words/`, its 39 tests passing there, fixtures in `tests/web/conftest.py`.
- 2026-12-26 : phase 3 step 2 (`0869a19`): the lesson page at `web/`: path, player (meet, practice, exchange, end), five exercise types, English and Spanish interface through `web/js/i18n.js`, hash routes; 21 page tests, 304 in all. Waiting for the user's try on a phone before closing the phase.
- 2026-12-26 : phase 3 done: the user's phone check passed (exercises look good); the exchange scrolls, carried to phase 4. Closing review: drill at `words/` and lessons at `/` both served; no doc cites a plan.
- 2026-12-26 : phase 4 detailed from the phase 3 screenshots and the phone check: exchange as chat bubbles with one AI badge per line, a sticky action bar, a progress bar, a compact header in a lesson, a sand and basalt palette checked for AA contrast, larger Rapa Nui type.
- 2026-12-26 : phase 4 built (`d2a91a5`): sand and basalt palette at AA in both themes, chat-bubble exchange with one AI mark per line, bottom action bar, progress bar, compact lesson header, larger Rapa Nui type; the lesson 1 exchange fits a 390x844 screen. Waiting for the user's look on a phone, light and dark.
- 2026-12-26 : phase 4 done: the user approved the look on a phone. Phase 5 started: version 0.5.0 in `pyproject.toml`, `uv.lock`, the build and the docs example; `make check` 304 passed. The merge and the push wait for the user.
- 2026-12-26 : phase 5 done: 0.5.0 live at `6d616b1`; CI and Pages green; live check in both languages passed (path, lesson 1 at full score, drill at `words/`, no console error). Phase 6 waits for the user's sitting with a speaker.
- 2026-12-27 : main fast-forwarded to `f7eaa0c` by the user's request. Phase 7 planned at the user's request before sending the site to a speaker: a flag drop-down language picker in the header of every view, built from one language list, as 0.5.1 ahead of phase 6; raised Q16 to Q18 (flags, the Settings radios, the drill).
- 2026-12-27 : folded in `00_start.md` Q16 to Q18 as recommended (🇬🇧 and 🇪🇸; the Settings radios go, the hint moves to About; the drill left out). Phase 7 review: `onLanguage` redraws no lesson today, `renderEnd` records the run when drawn, and an answered question redrawn would count twice; the sub-plan now says how the redraw handles both.
- 2026-12-27 : phase 7 built (`fd3fdce`): flag drop-down from one `LANGUAGES` list beside the title on every view, the Settings radios gone, the hint in About, a mid-lesson switch redraws at the same step with no double score or record; 314 tests. Waiting for the user's look on a phone.
- 2026-12-27 : tab icon added to phase 7: the public-domain Commons Rapa Nui flag, cropped to the reimiro and compacted to 5 KB, as `web/icon.svg` on both pages; a first hand-drawn reimiro was dropped. 315 tests.
- 2026-12-27 : the user's phone look at the picker and the icon passed ("works"). Version 0.5.1 in `pyproject.toml`, `uv.lock`, the build and the docs example; 315 tests. The merge and the push wait for the user.
