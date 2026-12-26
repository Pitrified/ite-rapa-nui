---
status: planned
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

- `Lesson` is a `ProvenanceRow`, like `Conversation`: `id` (`l__<slug>`), `number`, `title` per language (`{"en", "es"}`), `emoji`, `kind` (`lesson` or `review`), `items` (each a sense id or a sentence id, in order), `exchange` (a conversation id or none).
  A review lists the lessons it mixes instead of items.
- Respelling and emoji live on what they describe, not on the lesson item, so a word used in two lessons has one of each:
  an optional `respelling` on `Lemma` and `Sentence`, an optional `emoji` on `Concept`.
  Review this placement first: if it turns out to touch more of the model or the build than the lessons need, put both on the lesson item instead.
- Checks in `check.py`: every item and exchange id exists and is `accepted`; lesson numbers run 1, 2, 3 ... with no gap; a review names only earlier lessons; titles have both languages.
- Merge the new rows in one batch per lesson group through `scripts/add_rows.py`, with `--dry-run` first; write the spelling decisions of phase 1 (moʻai, ʻiŋoa) as accepted lemmas.
- `build.py` adds a `lessons` list to the built JSON: each lesson with its items resolved to what the page shows (text, meanings per language, respelling, emoji, origin mark).
- Tests in `tests/` for the model, the checks and the build, following the existing ones.
- Document the table in `docs/guides/data_model.md`.

## Out of scope

- The page (phase 3); the drill reads the same JSON and must keep working, with no change to its fields.

## Done when

- `make data-check`, `make build` and `make check` pass; the built JSON has the lessons, with no build warnings.
- The drill page still loads and its tests pass unchanged.

## What the implementation found
