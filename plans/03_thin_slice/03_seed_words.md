---
status: done
---

# Phase 3 - The 20 words and the conversation

## Overview

The first real rows, curated by an agent from the open sources, so the model and the drill meet real data.
Context: [`00_start.md`](00_start.md), Q3 and Q4; after [`01_data_model.md`](01_data_model.md) and [`02_spelling.md`](02_spelling.md).

## Goals

1. About 20 words with concepts and senses, every row valid under phase 1's checks.
2. One conversation of four turns (greeting and "how are you?"; "all is well, and you?"; "fine, thanks"; "goodbye"), as four sentences and one conversation row; every word it uses is among the words.
3. The sources table filled for the sources used (English Wiktionary, Spanish Wiktionary, IDS).

## Plan

- Write the conversation first, since it fixes part of the word list: look for each phrase in the sources (Wiktionary greeting and phrase entries, Spanish Wiktionary, IDS); compose the turns from attested words and phrases where possible; mark the sentences and the conversation `ai_generated`, status `proposed`, and name in `ref` the entries each phrase rests on.
- Pick the rest of the list (Q3, expanded): from English Wiktionary's Rapa Nui lemmas, a spread of everyday nouns (house, water, fish, person, ...), a few verbs (eat, go, see), pronouns, numerals 1 to 5, and a greeting, preferring entries with references and IPA; at least one homonym (`hā`).
  Show the list in this sub-plan before writing rows.
- For each word: fetch its English Wiktionary entry (and Spanish Wiktionary where it exists) through the API, 10 s between requests to one site; find its IDS form in the survey's downloaded IDS data or a fresh download.
- Concepts: look each meaning up in lang-tools' built lexicon, read only: `~/repos/lang-tools/data/lexicon/_store.sqlite` (open with `mode=ro`), English lemma (`lemmas.language = 'en'`) to `senses` to `concepts`, and pick the concept whose English definition matches the Rapa Nui sense (house: `c__house-living-quarters__e08dbea5a94f`, not the verb).
  Reuse its id verbatim with `source_key` null: the store keeps no ILI, so the hash cannot be recomputed (checked in the review).
  A meaning lang-tools lacks gets a `manual:<slug>` key.
  `definitions` stays empty in the slice: the glosses carry the learner meaning, and the reused id carries the link to lang-tools' definitions.
- Write the standard form through `to_standard`; add a missing glottal stop or macron only where IDS has it, and record the source spellings as variants.
- Glosses as rows of `glosses.jsonl`: English from Wiktionary, shortened for a flashcard where needed, keeping the meaning; Spanish from Spanish Wiktionary or AI generated per Q4; one lead per concept and language.
- Skip an entry whose only reference is the kohaumotu copy of Englert (survey provenance note).
- Every row carries its provenance; curated choices that are the agent's (a shortened gloss, a picked form) are recorded in `ref` or a note.
- The curation runs as a subagent on the main model at high effort, writing to the scratchpad; the main agent reviews every row before it goes into `data/`.

## Out of scope

- More than about 20 words (the seed-vocabulary folder).
- More sentences or conversations than the one.

## Done when

- `make data-check` reports the rows with no errors, and `make check` is green.
- Each word was reviewed by the main agent against its source entries.

## What the implementation found

## What the implementation found

- The proposal ([`03.1_seed_proposal.md`](03.1_seed_proposal.md), data in `03.2_seed/`) came from one research subagent in 5 requests; the main agent spot-checked the attestations and the user answered its doubts (`00_start.md` Q7-Q10).
- Rows written by a script over `03.2_seed/proposal.json`, all `accepted`: 3 sources, 20 lemmas, 23 concepts, 23 senses, 59 glosses (20 AI generated), 4 sentences and 1 conversation (AI generated); `make data-check` passes.
- Turn 2 says "fine", not "all is well": no open source gives "all" in this sense.
- 22 of 23 concepts reuse a lang-tools id; `ia` has `manual:pronoun-he-she`.
- English Wiktionary has no entry for ʻiorana or māuru-uru: both rest on translation tables, and māuru-uru on a speaker's confirmation too.
