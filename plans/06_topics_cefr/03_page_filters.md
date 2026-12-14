---
status: done
---

# Phase 3 - Filters on the page

## Overview

Drill by level and topic.
Context: [`00_start.md`](00_start.md); the Settings view from `05_page_polish`.

## Goals

1. Settings: level checkboxes (A1 ... C2, all on by default) and topic checkboxes (the topics present in the data, plus "no topic"), with a count of matching cards.
2. The drill picks only matching cards; with none, it says so and points to Settings.
3. A card shows its level and topics; the conversation shows its level.
4. `pyproject.toml` to `0.3.0`, rebuild.

## Plan

- Filters stored with the other settings; a stored level or topic that no longer exists is dropped.
- Page tests: a level filter narrows the cards; an empty selection shows the message; the filter survives a reload.
- Docs: `docs/guides/web_page.md`.

## Done when

- `make check` green including the new page tests.

## What the implementation found

- The first version stored the selected levels and topics, so topics added later (07) would start off on a browser that had saved; the main agent's review sent it back to store the exclusions instead (`excludedLevels`, `excludedTopics`).
- Level and topics show on the answer side only: shown before, the topic is a hint.
- Tests: 223 to 236; version 0.3.0; committed in 84aa4c9.
