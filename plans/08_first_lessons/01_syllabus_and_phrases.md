---
status: done
---

# Phase 1 - Syllabus and phrases, for review

## Overview

Turns the draft syllabus of `00_start.md` into an item-by-item list, with the source of every phrase, before any data is written.
It is a paper phase: its output is two side-documents the user reads, and nothing in `data/` or `web/` changes.
Context: [`00_start.md`](00_start.md).

## Goals

1. Every lesson item has a Rapa Nui text, English, Spanish, a respelling for English readers, an emoji where the item is concrete, and its origin: an existing row id, an open source, or AI generated.
2. The held-back spellings the lessons need (moʻai, ʻiŋoa, and any other found in the list) are decided, with the reasons.
3. A check sheet the user can read with a speaker on the island.

## Plan

- Read the open sources for phrases: the Italian Wikivoyage phrasebook (https://it.wikivoyage.org/wiki/Rapanui, CC BY-SA) and the Wiktionary phrasebook entries' translation tables ("thank you", "what is your name", ...).
  Corrected at the review: the data holds no usage examples (no lemma or concept has `examples`), so the Wiktionary source is the phrasebook entries.
  Read Omniglot and easterisland.travel only to cross-check a form; copy nothing from them.
  The page reads go to a `web-fetch` subagent; the reading of what it found stays here.
- Match each draft item to the 07 rows first (`data/senses.jsonl`, `data/sentences.jsonl`), so an existing accepted sense is reused, not duplicated.
- For each missing phrase: take it from an open source with its ref, or write it and mark it AI generated, with the lemmas it uses.
- Write `01.1_syllabus.md`: one table per lesson (item, Rapa Nui, English, Spanish, respelling, emoji, origin, existing id or "new"), then the closing exchange as numbered lines, then the reviews (lessons 4, 7, 10).
- Decide the spellings in `01.1_syllabus.md`, each with its evidence; the lemma stays `proposed` in the data until phase 2 writes the decision.
- Write `01.2_check_sheet.md`: the lesson phrases only, grouped by lesson, with Rapa Nui, English, Spanish, a "confirmed" box and a note column, short enough for one sitting.
- Raise as new questions in `00_start.md` whatever the list cannot settle alone (a phrase with two competing forms, an item with no form anyone attests).

## Out of scope

- Any write to `data/` or `web/` (phase 2 and 3).
- Lessons past 10, and words the lessons do not use.

## Done when

- `01.1_syllabus.md` and `01.2_check_sheet.md` exist, and every item has an origin.
- The user has read the syllabus and approved it, or the changes asked for are in it.

## What the implementation found

- The Italian Wikivoyage `Rapanui` page is a redirect to the Easter Island article, with no phrasebook; English Wikivoyage has none either.
- English Wiktionary has Rapa Nui only for thank you, yes and how are you, all already in `data/`.
- The IDS Rapa Nui list (CC BY 4.0, used in 07) filled most gaps; the 07 local copy was in a scratch folder since cleared, so a fresh copy of the lexibank CLDF was read (scratch only, 38 MB).
- No source has "please", a polite "sorry", "delicious" or "I come from"; they went to the check sheet as questions.
- At the user's review the check sheet gained the questions in Spanish, for a speaker who reads Spanish more easily.
