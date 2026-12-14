---
status: done
---

# Phase 4 - Build, page and release

## Overview

Ship the larger vocabulary.
Context: [`00_start.md`](00_start.md).

## Goals

1. `pyproject.toml` to `0.4.0`, rebuild, the page drills the new cards with the 06 filters.
2. README and docs counts updated; the sources list on the page names every source used.
3. Hand the user the merge and the push; the user checks the live page.

## Plan

- Check the page with a few hundred cards: load time, the filters' counts, a card from each level.

## Done when

- `make check` green; the user has seen the live page.

## What the implementation found

- Local check with headless Chromium on 382 cards: loads in 0.04 s, footer `v0.4.0 · local`, "382 of 382 cards match", level counts A1 77, A2 150, B1 68, B2 47, C1 30, C2 10, and a card of each level renders its level and topic.
- The sources list needed no change: the page builds it from `sources.jsonl`, which already names the three sources used.
- Left for the user: the merge of `feat/05_page_polish`, `feat/06_topics_cefr` and `feat/07_vocabulary_pass` into `main`, the push, and a look at the live page.
- The user pushed `a69521e`; CI and Pages passed, and the live page showed `v0.4.0 · a69521e` with 382 cards.
