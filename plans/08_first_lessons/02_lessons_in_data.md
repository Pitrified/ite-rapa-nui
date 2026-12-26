---
status: done
---

# Phase 2 - Lessons in the data model and build

## Overview

Writes the approved syllabus into `data/`, with a lessons table, its checks and its place in the built JSON.
Context: [`00_start.md`](00_start.md), depends on [`01_syllabus_and_phrases.md`](01_syllabus_and_phrases.md).

## Goals

1. A `data/lessons.jsonl` table and a `Lesson` model in `src/ite_rapa_nui/lexicon/`, loaded and checked like the other tables.
2. The new phrase, sense and gloss rows of the syllabus merged through `scripts/add_rows.py`.
3. `web/data/lexicon.json` carries the lessons, ready for the page.

## Plan

Corrected at the review (2026-12-26), against the code as it is:
`merge_batch` adds only concepts, lemmas, senses and glosses, and refuses to change an existing row;
the built JSON already carries every accepted card and sentence, so lessons can point at them by id instead of copying them.

### Code (`src/ite_rapa_nui/lexicon/`, `scripts/`, `tests/`, `docs/`)

- `lesson.py`: `Lesson(ProvenanceRow)` with
  - `id`: `l__<slug>` (pattern `^l__[a-z0-9_-]+$`);
  - `number`: int, from 1;
  - `kind`: `lesson` or `review` (a `StrEnum`);
  - `title`: `dict[GlossLanguage, str]`, no blank value;
  - `emoji`: `str | None`;
  - `items`: `list[str]`, each a sense id or a sentence id, in teaching order (a review has none);
  - `covers`: `list[str]`, the lesson ids a review mixes (a lesson has none);
  - `exchange`: `str | None`, a conversation id.
  A model validator refuses a `lesson` with no items or with `covers`, and a `review` with items or no `covers`, each with a named exception.
- `Lemma.respelling` and `Sentence.respelling`: optional `str`, a pronunciation for English readers; always written by a model, so the page labels it AI generated whatever the row's origin.
  `Concept.emoji`: optional `str`.
- `load.py`: a `lessons` table (`data/lessons.jsonl`), last in `tables()`.
- `check.py`, cross-row checks on lessons:
  every item is a known sense or sentence id, every `covers` id a known lesson, every `exchange` a known conversation;
  the numbers are 1, 2, 3 ... with no gap or repeat;
  a review covers only lessons with a lower number;
  both `en` and `es` titles are present.
- `merge.py`: `MERGED_TABLES` also takes `sentences`, `conversations` and `lessons`, after the four it has, in dependency order.
- `build.py`:
  cards carry `respelling` (from the lemma) and `emoji` (from the concept), `None` when absent; sentences carry `respelling`;
  a `lessons` list, sorted by number: `id`, `number`, `kind`, `title`, `emoji`, `items`, `covers`, `exchange`, `origin`.
  An accepted lesson whose item, cover or exchange was not built (a proposed row, a sense with no gloss) is a build error, not a warning: a lesson with a hole would mislead.
  `main` prints the lesson count too.
- Tests mirroring the existing ones: the model's validators, each new check, the merge of the new tables, the new built fields and the build error.
- `docs/guides/data_model.md`: the lessons table, the new fields, and the rule that respellings are AI generated.

### Data (`data/`)

- Existing rows edited in place by a one-off script in the phase folder (`02.2_edit_rows.py`), since the merge never changes a row:
  accept ʻiŋoa (lemma `e398287682e91c7c`, sense `648ffff369a0bd6e`, concept `c__name-language-unit__65af9b147543` and its glosses);
  reject the moʻai rows (lemma `cd33fa36986b9349`, sense `fdcc3db005b78f17`), kept as history, and accept the statue concept and its glosses for the new moai.
- New rows in one batch, `02.1_batch.json`, merged with `scripts/add_rows.py` (`--dry-run` first):
  the new lemmas, concepts (`manual:<slug>` source keys), senses and glosses of `01.1_syllabus.md`;
  the respellings on the lemmas the lessons use (a lemma row's respelling is set by the edit script when the lemma exists);
  the emoji on the concepts (also by the edit script for existing concepts);
  the new sentences, conversations and the 13 lessons.

The code goes first, then the data, so the data is checked by the new checks.
## Out of scope

- The page (phase 3); the drill reads the same JSON and must keep working, with no change to its fields.

## Done when

- `make data-check`, `make build` and `make check` pass; the built JSON has the lessons, with no build warnings.
- The drill page still loads and its tests pass unchanged.

## What the implementation found
- The code went to a subagent with this sub-plan as its spec; the main agent reviewed the diff and reran the checks.
  Choices it made where the plan was open: `LessonNotBuiltError` subclasses `LexiconBuildError` and lists every hole; rejected lessons do not count in the numbering; a review may cover an earlier review; `respelling` and `emoji` must be non-blank when given.
- The rows were written by `02.1_make_rows.py` (ids from `ite_rapa_nui.lexicon.ids`) into `02.1_batch.json` and `02.2_edits.json`, merged with `scripts/add_rows.py`, then `02.2_edit_rows.py` changed 46 lemmas, 2 senses, 46 concepts, 6 glosses and 4 sentences in place.
  Result: 390 cards (382 + 7 new senses + ʻiŋoa), 21 sentences, 7 conversations, 13 lessons; no build warning.
- "Tomás" in the lesson 5 exchange failed the standard spelling (no s, no á); it became Hotu.
- The drill page tests did not pass unchanged: they assumed the first conversation was the four-line Greeting, and with seven conversations sorted by id the first is now "After a meal".
  The tests now pick Greeting by name; the page code is unchanged.
- detect-secrets flagged the sense ids in `02.1_make_rows.py`; the exclude now covers plan scripts (`plans/.*\.py`) beside the plan JSON, since naming one plan file from the config breaks the no-citation rule.
- The proposed particle ko stays proposed: the name phrases link to it, and it gets no card, as `00_start.md` Q9 asked.
