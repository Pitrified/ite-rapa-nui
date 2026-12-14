# implementation tracking

A broad pass on new words from English Wiktionary, IDS and Spanish Wiktionary, curated by agents in batches with topics and levels. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- About 300 new lemmas; loans outside the alphabet and doubtful rows are left out (counted, or `proposed`).
- Batches of about 50 by subagents; the main agent reviews every doubt and a sample of the rest.

## Phases

| #  | Phase                          | Plan                                       | Status  |
| -- | ------------------------------ | ------------------------------------------ | ------- |
| 1  | Inventory of candidates        | [`01_inventory.md`](01_inventory.md)       | done |
| 2  | Row writer                     | [`02_row_writer.md`](02_row_writer.md)     | done |
| 3  | Curation batches               | [`03_batches.md`](03_batches.md)           | done |
| 4  | Build, page and release        | [`04_release.md`](04_release.md)           | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : planned with 05_page_polish and 06_topics_cefr.
- 2026-12-14 : phase 1 - inventory: 1003 usable candidates; this pass takes the 332 English Wiktionary pages, the 671 IDS-only concepts are the next pass's reserve; curation spec written (`03.1_curation_spec.md`).
- 2026-12-14 : phase 2 reviewed: the writer goes in the package (`ite_rapa_nui.lexicon.merge`) with a thin script, since it validates, merges and checks.
- 2026-12-14 : phase 2 - row writer with conflict refusal and a pre-write check; 243 tests.
- 2026-12-14 : batch 2 (body, people; claude-sonnet-5-5) reviewed: 15 accepted senses sampled against the entries, the 7 proposed read; merged: 55 lemmas, 62 concepts (58 from lang-tools), 73 senses, 137 glosses; 87 cards. A page test that counted the one A2 card now reads the counts from the data.
- 2026-12-14 : batch 1 (numbers, time, particles; claude-opus-5-5) reviewed: 12 accepted senses sampled, the 12 proposed lemmas read (grammar particles, moʻai spelling, single unreferenced entries stay proposed); merged: 54 lemmas, 61 concepts, 70 senses, 141 glosses; 137 cards.
- 2026-12-14 : batch 3 (nature, animals, plants; claude-sonnet-5-5) reviewed: 12 accepted senses sampled, 6 proposed lemmas read; merged: 54 lemmas, 70 concepts, 72 senses, 162 glosses; 201 cards.
- 2026-12-14 : batch 4 (objects, food, culture, the island's names; claude-sonnet-5-5) reviewed: 12 accepted senses sampled, 8 proposed read, `agi` skipped (no IDS form with ŋ); merged: 54 lemmas, 61 concepts, 61 senses, 154 glosses; plus a follow-up batch adding vaka's boat sense, held back to avoid clashing with batch 3; 252 cards.
- 2026-12-14 : batch 6 (verbs, adjectives, other; claude-sonnet-5-5) reviewed: 10 accepted senses sampled, 10 proposed read; the main agent held back ʻai and komari (adult vocabulary) as proposed for the user to decide; merged: 55 lemmas, 61 concepts, 66 senses, 142 glosses; 303 cards; vahi's cut sense waits for a gloss from batch 5.
- 2026-12-14 : batch 5 (verbs; claude-sonnet-5-5) reviewed: 12 accepted senses sampled, 10 proposed read (spelling disagreements, oka kept apart from ʻoka as proposed); merged: 55 lemmas, 75 concepts, 81 senses, 187 glosses; its cut glosses give vahi's sense from batch 6 a card.
- 2026-12-14 : batch 7 (last 10 words; claude-sonnet-5-5) reviewed: 3 proposed read (tuuai, tō rise or set, ŋaʻatu totora); merged: 10 lemmas, 8 concepts, 10 senses, 20 glosses; 382 cards, every built sense has a gloss.
- 2026-12-14 : phase 3 done: 279 accepted, 58 proposed, 2 skipped over 339 candidates; 382 cards. Q1 raised in `00_start.md` on the proposed rows.
- 2026-12-14 : phase 4 reviewed: the sources list on the page is built from `sources.jsonl`, which already names all three sources used; no page change needed for it.
- 2026-12-14 : phase 4 - 0.4.0, README line, footer example in the web page guide; page checked locally on 382 cards; waits for the user's merge, push and look at the live page.
- 2026-12-14 : Q1 answered (a): the proposed lemmas stay proposed; `03.3_held_back.md` records all 58, grouped by doubt (particles 6, spelling 17, one word or two 6, meaning 17, single source 10, adult 2), with how to resume them.
- 2026-12-14 : the user pushed `a69521e`; CI and Pages green; the live page checked in headless Chromium (footer `v0.4.0 · a69521e`, 382 cards, level counts match) and by the user. Phase 4 and the folder done.
