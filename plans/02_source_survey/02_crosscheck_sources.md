---
status: done
---

# Phase 2 - Cross-check sources

## Overview

Sources with no open license, used only to check what the open sources say: a gloss, a spelling, a phrase.
Context: [`00_start.md`](00_start.md); runs independent of phase 1.

## Goals

1. A license check and gap note for easterisland.travel, The Ulu Tree, Omniglot, Forvo, Verbix and the Wikitravel phrasebook.

## Plan

- `00_start.md` Q4 changed this phase: these sources had no open license in the first search, so each gets a license check only.
- For each: find the license or terms of use (footer, terms page, about page) and quote it with its URL, or record that none is stated.
  If the license turns out to be clearly open, record that and flag the source for a full record like phase 1's; otherwise write a gap note: what the source seemed to hold (from the roadmap) and that it is skipped for now.
- For the 403 sites (Omniglot, Forvo, Wikitravel), try once more with a plain fetch; if still refused, record that and do not work around it.
- No content is copied or quoted.
- Politeness (Q3): different sites in parallel; at least 10 seconds between two requests to the same site.
- The subagent writes to the scratchpad; the main agent copies the result to `02.1_crosscheck_records.md`.

## Out of scope

- Any copy of content.

## Done when

- Each of the six sources has its license quoted or recorded as not stated, or a note of why it could not be read.

## What the implementation found

- easterisland.travel, The Ulu Tree, Omniglot, Verbix: not open, gaps.
- Forvo, Wikitravel: 403 twice, unreadable.
- Wikivoyage: CC BY-SA 4.0 but no Rapa Nui phrasebook page.
