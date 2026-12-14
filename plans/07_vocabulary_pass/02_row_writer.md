---
status: in progress
---

# Phase 2 - Row writer

## Overview

A tested script that merges a reviewed batch into `data/`.
Context: [`00_start.md`](00_start.md).

## Goals

1. `scripts/add_rows.py <batch.json>`: validates every row with the models, recomputes ids, merges into the tables keeping their order (new rows appended), and refuses (named error, nothing written) an existing id with different content or a reference the merged data cannot resolve; runs the checker on the result before writing.
2. Tests in `tests/scripts/` on a temporary data folder.

## Plan

- The batch format is the seed's (`03_thin_slice/03.2_seed/proposal.json`), trimmed to the rows; documented in `docs/guides/data_model.md`.
- If the code is more than a thin wrapper, it goes in the package (`ite_rapa_nui.lexicon.merge`) with the script calling it.

## Done when

- `make check` green; a dry run of the seed proposal against the current data changes nothing.
