---
status: done
---

# Phase 1 - Open sources

## Overview

The sources the repo may build from.
Context: [`00_start.md`](00_start.md), section "Approach" for the record each source gets.

## Goals

1. A record for Wiktionary, ABVD, ASJP, Pollex-Online and the Chilean school material.
2. A sample of about 20 rows from each one whose license allows it.

## Plan

- License first (`00_start.md` Q4): check each source's license before anything else; a source without a clear open license gets only its license, quoted with its URL, and a gap note, then the next source.
- Politeness (Q3): different sites in parallel; at least 10 seconds between two requests to the same site (`curl --rate 6/m` for a list of URLs on one site).
- Wiktionary: list `Category:Rapa Nui lemmas` and its 13 subcategories through the MediaWiki API; count lemmas by part of speech; fetch the wikitext of a sample of entries to see glosses, IPA, etymology, examples and spelling; quote the license terms.
  Note the dump and API options for a later full extraction.
- ABVD: read the Rapanui rows from the `lexibank/abvd` CLDF data (language `rapa1244` or ABVD id 264): count, concepts, spelling, sources cited, license.
- ASJP: the same from `lexibank/asjp`; note that it uses ASJP transcription.
- Pollex-Online: the three Rapa Nui sources (141 Kieviet, 220 Weber & Weber, 92 Churchill): entry counts, glosses, the site's license or terms of use.
  Check whether Pollex is in CLDF too.
- Chilean school material: find the Rapa Nui programs and vocabulary PDFs on curriculumnacional.cl; their license; what vocabulary they hold and with which glosses.
- The subagent writes the records and samples to the scratchpad; the main agent reviews them and copies them to `01.1_open_sources_records.md` and `01.2_samples/` (Q1).

## Out of scope

- Full extraction of any source (the seed-vocabulary folder does that).
- Deciding the data model.

## Done when

- Each of the five sources has a record with every field from "Approach" filled in or marked "not found", with the URL it came from.
- Each sample names its source and license in its first line.

## What the implementation found

- Wiktionary (English and Spanish), ABVD, ASJP: open, records and samples written.
- Pollex-Online: no license, gap; ABVD's Rapa Nui forms come from it.
- Chilean material: the site timed out from this box (confirmed by the main agent), gap.
- IDS (Key, Weber & Weber, CC BY 4.0, 1319 forms) was found by phase 3 and surveyed here by the main agent; it ranks second.
- Thompson 1891 (public domain), found by phase 3, has its sample here too.
