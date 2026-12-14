---
status: planned
---

# Phase 2 - Tag the existing rows

## Overview

Give the 23 concepts their topics and the 23 senses their levels, by the rubric.
Context: [`00_start.md`](00_start.md); after [`01_model.md`](01_model.md).

## Goals

1. Every concept reviewed for topics: lang-tools' topics copied where it has them (its store, read only), ite's own otherwise, `culture` where it fits.
2. Every sense has a level from the rubric, `cefr_is_estimated: true`.

## Plan

- A short table in this phase's findings: sense, gloss, level, topics, and where lang-tools disagreed.
- The main agent does it: 23 rows do not need a subagent; the 07 folder reuses the same rubric at scale.
- Rebuild, `make data-check`.

## Done when

- No sense without a level; the checker green; the page shows levels after a rebuild.
