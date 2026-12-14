---
status: in progress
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

## Done when

- The inventory's usable candidates are all curated; counts of accepted, proposed and excluded are logged.
