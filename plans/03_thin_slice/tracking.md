# implementation tracking

One thin slice end to end: data model and checker, spelling, about 20 words, JSON build and a flashcard page.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- The slice holds about 20 words and one four-turn conversation; `Sentence` and `Conversation` are in the model from the start.
- Static page in `web/`, plain HTML/CSS/JS; publishing is out of scope.
- The data model follows lang-tools' tables, field names and id functions; divergences are listed and justified in [`01.1_langtools_compat.md`](01.1_langtools_compat.md).

## Phases

| #  | Phase                       | Plan                                         | Status |
| -- | --------------------------- | -------------------------------------------- | ------ |
| 1  | Data model and checker      | [`01_data_model.md`](01_data_model.md)       | done |
| 2  | Spelling                    | [`02_spelling.md`](02_spelling.md)           | done |
| 3  | The 20 words and the conversation | [`03_seed_words.md`](03_seed_words.md)       | done |
| 4  | Build and flashcard page    | [`04_build_and_page.md`](04_build_and_page.md) | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : bootstrapped from the roadmap's Q7 (thin slice) after the source survey; read lang-tools' models and the drill repos for reference; raised Q1-Q5.
- 2026-12-14 : folded in Q1-Q5 as recommended; Q3 expanded and the model widened with Sentence and Conversation for one four-turn conversation, at the user's request; phases planned.
- 2026-12-14 : compatibility check against lang-tools (8b8d086): aligned tables, field names and id functions; lang-tools' models load sample ite rows (checked in its venv); seven divergences written up with reasons; phase 2's function renamed `to_standard`; raised Q6 on the learner gloss.
- 2026-12-14 : Q6 answered: a separate `glosses` table (several glosses per concept and language, one lead), recorded in the plans and the compatibility note.
- 2026-12-14 : phase 1 reviewed: provenance uses lang-tools' `sources` field on every table (with the `llm` tag) instead of a second `source_ids` list; pinned lang-tools values for the id tests (lemma `hare` e42e5d21a26532fb, concept `manual:house-rap` c__house__762eda493121, their sense 6f0a83e83194f5f4, `normalized` of ʻāpī is ʻapi).
- 2026-12-14 : phase 1 - data model and checker (f3401ea): seven tables, lang-tools ids pinned and round-tripped through lang-tools' models, make data-check; 124 tests green.
- 2026-12-14 : phase 2 reviewed against IDS: letters confirmed, ng to ŋ safe outside loans, four loan forms with f/c/z/s left to a later rule.
- 2026-12-14 : phase 2 - to_standard and is_standard, wired into lemma and sentence text (19999b9); all IDS forms pass except four loans; 180 tests green.
- 2026-12-14 : phase 3 reviewed: concept lookup in lang-tools' store works read only (house, water, fish, eat, four, hello, goodbye, thanks, good, you all found); the store keeps no ILI, so reused ids carry source_key null; definitions stay empty in the slice.
- 2026-12-14 : phase 3 seed proposal by a research subagent (5 requests, 10 s spacing): a 4-turn conversation, 20 lemmas, 23 senses, 59 glosses, 20 doubts; main agent spot-checked the attestations (translation tables, IDS forms); four doubts raised as Q7-Q10, phase 3 waits on them.
- 2026-12-14 : Q7-Q10 answered (keep māuru-uru, confirmed by speakers on the island; POS on lemma; space for reduplication; accept the rest); phase 3 - seed rows written to data/, all accepted, data-check green.
- 2026-12-14 : phase 4 - build and page committed (9a4d49c); waits on the user's check of the page in a browser.
- 2026-12-14 : the user checked the page and approved it; phase 4 closed, folder done.
- 2026-12-14 : follow-up asked by the user after the page check: a card opened from a conversation word gets a "Back to the conversation" link, and the browser back button and Escape return there too (history entry per opened card); tested by a headless-Chrome click-through on a scratch copy.
- 2026-12-14 : follow-up: Playwright 1.63.0 in the test group (matches the cached Chromium 1243; 1.66 would have needed a new build), and tests/web/test_page.py drives the page in headless Chromium (2c27bba); 198 tests.
