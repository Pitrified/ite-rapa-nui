---
status: done
---

# Phase 1 - Model, checker and build

## Overview

The fields, the topic vocabulary and the rubric, before any row is tagged.
Context: [`00_start.md`](00_start.md).

## Goals

1. `Sense.cefr_level` (`A1` ... `C2` or null) and `Sense.cefr_is_estimated` (default false), as lang-tools.
2. A topic vocabulary constant (lang-tools' 26 plus `culture`); the checker reports an unknown topic on a concept and any topic on a lemma (derived, not stored).
3. The build puts `cefr_level` and `topics` (the concept's) on each card, and a conversation's `cefr_level` (the highest of its words' cards; null if any is null).
4. Docs: the rubric, the topics and the `culture` divergence in `docs/guides/data_model.md`.

## Plan

- Tests: model validation of the level; unknown topic and lemma topic reported by the checker; the card and conversation fields in the build; the pinned lang-tools ids unaffected.
- Existing rows stay valid (no level yet): rebuild, the freshness test passes.

## Done when

- `make check` and `make data-check` green; the rebuilt JSON has the new keys (null / empty until phase 2).

## What the implementation found

- Topic and stored-lemma-topic rules sit in the model validators, so they surface as row errors through the loader like the other single-row rules.
- Tests: 219 to 223 (concept topics, lemma topics, sense level, card and conversation fields); committed in c4f3796.
