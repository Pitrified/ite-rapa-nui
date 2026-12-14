---
status: done
---

# Phase 3 - Curation batches

## Overview

Curate the candidates in batches of about 50, each reviewed before the next.
Context: [`00_start.md`](00_start.md); the inventory and the writer before it.

## Goals

1. Every usable candidate curated into a batch file (`03.N_batch_<n>.json` side data) with its notes.
2. Each batch reviewed and merged by the main agent; doubtful rows `proposed`.

## Plan

- Subagent prompt (one shared spec file in this folder, `03.1_curation_spec.md`): the row rules, the spelling, the concept lookup in lang-tools' store (read only), glosses, topics, the CEFR rubric, the exclusions, the doubt notes.
- Batches by theme where the inventory allows (numbers and time, body, nature, people and family, food, verbs, particles, culture), so topics and levels are consistent within a batch.
- Two batches may run at once (disjoint candidates, side files only); the merge is the main agent's, one batch at a time.
- After each merge: `make data-check`, `make build`, `make check`, commit.

- Review of 2026-12-14: the inventory grouping gives seven batches (54, 55, 55, 55, 55, 55, 10; `03.2_batches/batch_<n>_candidates.jsonl`), 339 candidates: the usable English pages, the four proper nouns, and the three `g` loans; `lali` and `lau` (l) stay out.
  Batch 2 runs on a smaller model than batch 1, as a comparison; the review decides the model for the rest.
  Parallel batches may create the same concept or a second lead gloss on a shared concept: the merge refuses both, and the main agent edits the later batch.

## Done when

- The inventory's usable candidates are all curated; counts of accepted, proposed and excluded are logged.

## What the implementation found

- Totals over the seven batches: 339 candidates, 279 accepted, 58 proposed, 2 skipped (`agi`, no IDS form with ŋ; a duplicate of `paiheŋa`).
  The data now holds 357 lemmas (299 accepted), 421 concepts, 457 senses (382 accepted) and 1002 glosses; the page builds 382 cards.
  Accepted senses by level: A1 77, A2 150, B1 68, B2 47, C1 30, C2 10.
- Sonnet did the curation as well as opus (batch 2 against batch 1); batches 3 to 7 ran on sonnet, batch 7 at medium effort.
- Parallel batches collided twice, both on a shared concept (boat, cut); the prompt telling the later batch to add the sense only and leave the glosses to the other worked, and one sense went in as a follow-up batch (`batch_4_followup.json`).
- The spec said nothing about adult vocabulary: the main agent held back ʻai and komari as proposed; later prompts said so.
- `.gitignore`'s `*.json` and `*.log` had kept the plans' side data out of git since folder 03; `plans/` is excepted now.
- The 58 proposed lemmas are recorded, grouped by doubt with how to resume them, in [`03.3_held_back.md`](03.3_held_back.md).
