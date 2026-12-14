---
status: planned
---

# Phase 1 - Data model and checker

## Overview

The row types and the checks every later phase writes against.
Context: [`00_start.md`](00_start.md), Q1, Q2 and Q5.

## Goals

1. Pydantic models for `Source`, `Concept`, `Word`, `Sense`, `Sentence`, `Conversation`, with the provenance fields of Q2.
2. A loader that reads `data/<table>.jsonl` and validates each row through its model, naming the file and line of a bad row.
3. Cross-row checks: ids unique per table, every reference resolves (sense to word and concept, sentence to words, conversation turn to sentence, row to source), `sourced` rows name at least one source, `ai_generated` rows name a model and a batch.
4. The checks run in `make check`.

## Plan

- Add `pydantic` to the core dependencies (it is imported by core code today but only arrives through the `webapp` extra).
- A package `src/ite_rapa_nui/lexicon/` with one module per row type and a `load.py`; models extend the project's `BaseModelKwargs` only if a row is passed as kwargs somewhere, else plain `BaseModel` (decide when writing, say why).
- Field sketch, to be fixed in the review of this phase:
  - `Source`: `id`, `title`, `url`, `license`, `retrieved`, `notes`.
  - `Concept`: `id`, `gloss_en`, `gloss_es`, `concepticon_id` (optional), `omw_synset` (optional), provenance.
  - `Word`: `id`, `form` (standard spelling), `pos`, `variants` (each a form with its source), `ipa` (optional), provenance.
  - `Sense`: `id`, `word_id`, `concept_id`, provenance (the sources that attest this word for this meaning).
  - `Sentence`: `id`, `text` (standard spelling), `translation_en`, `translation_es`, `word_ids` (the words it uses, in order, so a drill can point back to the vocabulary), provenance.
  - `Conversation`: `id`, `title`, `turns` (ordered; each `speaker` and `sentence_id`), provenance.
  - Provenance: `origin` (`sourced` / `ai_generated`), `source_ids`, `ref`, `model`, `batch`, `status`.
- Ids: readable slugs (`w__hare`, `c__house`), checked unique; no hashes until a collision needs one.
- Errors: named exceptions (`DataRowError`, `DataReferenceError`) carrying file, line and id.
- Tests: valid and invalid rows per model, each cross-row check, and one test that loads the real `data/` (empty tables pass).
- `make data-check` prints counts per table and the first errors.
- A short guide `docs/guides/data_model.md`: the tables, the fields, provenance, how to run the check.

## Out of scope

- Audio (a later folder).
- The spelling rules (phase 2) beyond a check that `form` uses no character outside the standard alphabet, which phase 2 supplies.

## Done when

- `make check` is green with tests for every model and check.
- `make data-check` runs on the empty tables.

## What the implementation found
