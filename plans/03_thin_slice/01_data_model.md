---
status: planned
---

# Phase 1 - Data model and checker

## Overview

The row types and the checks every later phase writes against.
Context: [`00_start.md`](00_start.md), Q1, Q2, Q5 and Q6; compatibility with lang-tools in [`01.1_langtools_compat.md`](01.1_langtools_compat.md).

## Goals

1. Pydantic models for `Source`, `Concept`, `Lemma`, `Sense`, `Gloss`, `Sentence`, `Conversation`, with the provenance fields of Q2.
2. A loader that reads `data/<table>.jsonl` and validates each row through its model, naming the file and line of a bad row.
3. Cross-row checks: ids unique per table, every reference resolves (sense to lemma and concept, gloss to concept, sentence to lemmas, conversation turn to sentence, row to source), `sourced` rows name at least one source, `ai_generated` rows name a model and a batch.
4. The checks run in `make check`.

## Plan

- Add `pydantic` to the core dependencies (it is imported by core code today but only arrives through the `webapp` extra).
- A package `src/ite_rapa_nui/lexicon/` with one module per row type and a `load.py`; models extend the project's `BaseModelKwargs` only if a row is passed as kwargs somewhere, else plain `BaseModel` (decide when writing, say why).
- Fields and ids follow [`01.1_langtools_compat.md`](01.1_langtools_compat.md): the lang-tools tables, field names and id functions, with ite's additions and divergences stated and justified there.
  - `lemmas.jsonl` (`Lemma`): `id` = `sha1("rap::{NFC text}")[:16]` as lang-tools' `lemma_id`, `text` (standard spelling), `language` = `rap`, `normalized` (accents stripped, lowercased, as lang-tools), `part_of_speech`, `topics`, `examples`, `sources`; plus `variants` (each a form with its source), `ipa`, provenance.
  - `concepts.jsonl` (`Concept`): `id` = `c__{slug}__{sha1(source_key)[:12]}` as lang-tools' `concept_id`, reusing lang-tools' id when it has the concept, else `manual:<slug>` as the key; `definitions`, `definition_sources`, `lexfile`, `examples`, `topics`; plus `source_key`, `concepticon_id`, provenance.
  - `senses.jsonl` (`Sense`): `id` = `sha1("{lemma_id}::{concept_id}")[:16]` as lang-tools' `sense_id`, `lemma_id`, `concept_id`, `is_best`, `form_note`; plus provenance.
  - `glosses.jsonl` (`Gloss`, Q6): `id` = `sha1("{concept_id}::{language}::{text}")[:16]`, `concept_id`, `language` (`en` / `es`), `text`, `is_lead`, provenance; at most one lead per concept and language.
  - `sources.jsonl` (`Source`): `id`, `title`, `url`, `license`, `retrieved`, `notes`.
  - `sentences.jsonl` (`Sentence`): `id`, `text` (standard spelling), `translations` (`{"en": ..., "es": ...}`), `lemma_ids` (the lemmas it uses, in order, so a drill can point back to the vocabulary), provenance.
  - `conversations.jsonl` (`Conversation`): `id`, `title`, `turns` (ordered; each `speaker` and `sentence_id`), provenance.
  - Provenance: `origin` (`sourced` / `ai_generated`), `source_ids`, `ref`, `model`, `batch`, `status` (`proposed` / `accepted` / `rejected`).
- Ids are stored in the rows. The checker recomputes the lemma, sense and gloss ids and fails on a mismatch, so a row lang-tools loads keeps the id ite wrote.
  A concept row also stores its `source_key` (`ili::i35545` or `manual:moai`, an added field: lang-tools keeps it only inside the hash), so the checker can recompute the hash half of the concept id too.
  Sentence and conversation ids, which lang-tools has no function for, are readable slugs (`s__iorana`, `v__greeting`).
- The id functions are reimplemented here (a few lines each, standard library), not imported: lang-tools is not a dependency, and a test pins them to known lang-tools outputs (`e42e5d21a26532fb` for `hare`, `c__house__762eda493121` for `manual:house-rap`).
- Errors: named exceptions (`DataRowError`, `DataReferenceError`) carrying file, line and id.
- Tests: valid and invalid rows per model, each cross-row check, and one test that loads the real `data/` (empty tables pass).
- `make data-check` prints counts per table and the first errors.
- A short guide `docs/guides/data_model.md`: the tables, the fields, provenance, how to run the check, and the compatibility with lang-tools with its divergences (the guide is the as-is home of `01.1_langtools_compat.md`'s content).

## Out of scope

- Audio (a later folder).
- The spelling rules (phase 2) beyond a check that `form` uses no character outside the standard alphabet, which phase 2 supplies.

## Done when

- `make check` is green with tests for every model and check.
- `make data-check` runs on the empty tables.

## What the implementation found
