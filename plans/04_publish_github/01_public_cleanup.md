---
status: done
---

# Phase 1 - Public cleanup

## Overview

Remove the details that should not be public before the first push, and the branches that will not be pushed.
Context: [`00_start.md`](00_start.md) Q3, Q4, Q7.

## Goals

1. The māuru-uru provenance says "confirmed by Rapa Nui speakers" with no mention of the maintainer's trip, in `data/lemmas.jsonl` and in `plans/03_thin_slice/00_start.md` Q7.
2. The scratch path in `plans/02_source_survey/03.1_word_site.md` is gone.
3. The merged branches `feat/01_template_cleanup`, `feat/02_source_survey`, `feat/03_thin_slice` are deleted locally.

## Plan

- Edit the lemma `ref`; `make build` (the `ref` is not in the built JSON today, so `web/data/lexicon.json` should not change: check), `make data-check`.
- In the done plan file, the answer is reworded in place with a note under it naming this folder, as a correction of wording, not of the decision.
- Replace the scratch path line with "raw downloads were kept outside the repo".
- `git branch -d` each merged branch (the lowercase `-d` refuses an unmerged one); this branch stays.
- Grep the tracked files once more for `/tmp/claude`, the trip wording, and the email outside `LICENSE` and the git config.

## Out of scope

- Rewriting history (Q1).

## Done when

- The greps find nothing unwanted; `make check` and `make data-check` pass; only `main` and `feat/04_publish_github` remain.

## What the implementation found

- The trip was also in `plans/03_thin_slice/tracking.md`'s log; reworded there too, the one edit to an append-only log, for privacy.
- The `ref` is not in the built JSON, so `web/data/lexicon.json` did not change.
- Branches deleted with `-d`: `feat/01_template_cleanup` (b73ba84), `feat/02_source_survey` (9c316b3), `feat/03_thin_slice` (0ee9279).
- The final grep finds only generic text ("linguists who worked on the island", `/home/<user>` in the README).
