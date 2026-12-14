---
status: planned
---

# Phase 1 - Inventory of candidates

## Overview

Fetch the sources once and list every candidate lemma, before any curation.
Context: [`00_start.md`](00_start.md).

## Goals

1. The full English Wiktionary Rapa Nui lemma list with each page's Rapa Nui section (MediaWiki API, 50 titles a request, 10 s between requests), and the Spanish Wiktionary list (`Categoría:RAP:Lemas`) with sections.
2. A candidate table: source form, `to_standard` form, part of speech, English glosses, references, matching IDS forms, Spanish Wiktionary match, already in `data/`, excluded and why.
3. The raw responses and the table committed under this phase as side data (`01.2_inventory/`), with a header naming source and license; a summary side-doc (`01.1_inventory.md`) with the counts.

## Plan

- One subagent does the fetch and the table; the main agent checks the counts against the category sizes and reads a sample.
- IDS from the survey's local copy if still present, else re-downloaded from its CLDF release (one request).

## Done when

- Every category member is in the table or listed as unreadable; the exclusions are counted by reason.
