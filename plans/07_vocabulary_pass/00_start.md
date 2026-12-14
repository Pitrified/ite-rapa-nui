---
status: in progress
priority: 0
description: |
  A broad pass on new words: every usable Rapa Nui lemma of English Wiktionary, checked against IDS, with Spanish glosses, topics and CEFR levels, curated by agents in batches and reviewed by the main agent.
  Grows the 20-word slice to a few hundred words.
depends_on: [06_topics_cefr]
comment: |
  Asked by the user on 2026-12-14: "a broad pass on new terms to learn". The roadmap's "Seed vocabulary" candidate.
---

# Vocabulary pass

## Idea

The roadmap's seed vocabulary: the first few hundred words from the openly licensed sources, curated by agents.
The survey (`02_source_survey/04.1_summary.md`) ranks English Wiktionary first, IDS second (to confirm forms and fill gaps), Spanish Wiktionary for Spanish glosses.

## Current state

- 20 lemmas, 23 senses, 59 glosses in `data/`; the seed's proposal and its write script (`03_thin_slice/03.1_seed_proposal.md`, `03.2_seed/`) show the row shape the curation produces.
- English Wiktionary's Rapa Nui lemma category held 366 pages at the survey; Spanish Wiktionary's 85; IDS 1319 forms over 1075 concepts (CC BY 4.0, a local copy from the survey).
- The checker, the spelling functions, and (after 06) the topic vocabulary and the CEFR rubric exist.
- Requests to a site are spaced by at least 10 s (the survey's rule).

## Decisions

Taken by the main agent under the user's request; each is reversible.

- Scope: the English Wiktionary Rapa Nui lemmas, every one usable, plus IDS forms for the core concepts English Wiktionary lacks, up to about 300 new lemmas in this folder.
  Proper nouns are kept only for the island's own places and figures a learner meets (`culture`), at most a handful.
- Excluded, counted, and left to a later folder: loanwords that need letters outside the standard alphabet (f, s, c, z, g, ...; the spelling rule has no place for them yet), entries whose only reference is the kohaumotu copy of Englert's dictionary, and senses the curator cannot pin to one meaning.
- Each new row: the lemma in the standard spelling (`to_standard` plus marks IDS attests), its senses on lang-tools' concepts where they exist (else `manual:<slug>`), English glosses from Wiktionary, Spanish from Spanish Wiktionary or AI generated (marked), topics and a CEFR level by 06's rubric.
- Status: a row the curator and the checks are sure of is `accepted`; a row with a doubt stays `proposed`, so the build leaves it out, and its doubt is written in the batch notes.
- Curation in batches of about 50 lemmas, each by a subagent, then reviewed by the main agent: the checker, a read of every doubt, and a read of a sample of the accepted rows (at least one in five) against the raw entry.
- A script turns a reviewed batch into rows (`scripts/add_rows.py`, from the seed's write script): it refuses an id that already exists with different content, so a batch cannot overwrite earlier rows.
- No new sentences or conversations in this folder.

## Out of scope

- Loanword spelling, audio, sentences, frequency.

## Scope after the inventory

- The inventory ([`01.1_inventory.md`](01.1_inventory.md)) has 332 usable English Wiktionary pages and 671 IDS-only core concepts.
  The 332 pages alone reach the folder's size, so this pass curates them and leaves the IDS-only concepts as the next pass's reserve.
- Three pages excluded for loan letters write `g` for ŋ (`agi`, `pagaha'a`, `tiga'i`; IDS has `paŋahaʔa`, `tiŋaʔi`): the curator may take them back with the IDS spelling.
- The four proper nouns (`Makemake`, `Rapa Nui`, `Tapati`, `Ŋoꞌe`) come back under `culture`, as the decisions allow.
- 209 of the 332 pages cite no reference: the IDS match, where there is one, is the second witness; a page without one and with a doubtful meaning stays `proposed`.

## Open questions

- Q1: 58 lemmas are `proposed`, so they are in `data/` but not on the page.
  Each one's reason is in its batch file's `notes`: grammar particles with descriptive glosses (e, ka, ko, haka, ana, mai), spellings the sources disagree on (moʻai, ʻiŋoa, ʻomo, ʻuri ʻuri, ...), single unreferenced entries (tea, hoki, kumi, ...), meanings in doubt (tō rise or set, kume undo or pull), and two adult words (ʻai, komari).
  - a. Leave them proposed for now; a later folder reviews them, ideally with a speaker's or a dictionary's help.
  - b. Go through them now, one by one, before the release.
  - c. Accept a group wholesale (say which), leave the rest.
  - Recommended: a, because each needs a judgment the sources here cannot settle, and the release does not depend on them.
  - ANS: a. Leave them proposed; the record to resume them is [`03.3_held_back.md`](03.3_held_back.md), grouped by the kind of doubt with each curator's note.
