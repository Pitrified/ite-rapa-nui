---
status: done
priority: 0
description: |
  Open every Rapa Nui source the roadmap lists, confirm what it holds, its license, its spelling and how its content can be read,
  and look again for the ~300 word site. The result tells the data-model and seed-vocabulary folders what they can build from.
comment: |
  Spun off from the roadmap, plans/00_roadmap/00_start.md ("Sources found so far", "Candidate feature folders", Q7).
---

# Source survey

## The idea

The roadmap's source table comes from one web search, and most of its rows were seen only in search results or not at all.
Before the data model is fixed, each source is opened and checked: what it holds, how much, under which license, in which spelling, and in what format it can be read.
The user also remembers a site with about 300 words that the first search did not find.

## What is known

From `00_roadmap/00_start.md`, "Sources found so far", plus a reachability check on 2026-12-14:

- Wiktionary: the category API answers; `Category:Rapa Nui lemmas` has 366 pages and 13 subcategories.
- ABVD and ASJP are both published as CLDF datasets on GitHub (`lexibank/abvd`, `lexibank/asjp`), which are CSV files, so their rows can be read without scraping the web pages.
- Pollex-Online answers (a redirect on `/about/`); its license is not known.
- curriculumnacional.cl: one PDF timed out in the first search.
- easterisland.travel, The Ulu Tree: seen, no license stated.
- Omniglot, Forvo, Wikitravel: 403 to automated fetches.
- kohaumotu.org: expired TLS certificate; the best guess for the ~300 word site.
- Verbix: all rights reserved.

## Approach

Each source gets the same record, so they can be compared:

- what it holds (words, phrases, sentences, audio) and how many entries;
- glosses (English, Spanish, other);
- spelling: how it writes the glottal stop, long vowels and ng;
- license, quoted from the source, and what that allows for a public CC BY-SA repo: build from it, cross-check only, or nothing;
- how to read it: an API, a dataset download, HTML, PDF;
- reliability: academic, school, community, tourist, hobbyist;
- for an open source only, a sample of about 20 rows, kept beside the record.

The records are Markdown side-documents in this folder, one per phase, and a closing summary ranks the sources for the seed vocabulary and lists the spellings found, as input for the orthography folder.

Pages and datasets are fetched by subagents (web fetch for pages, `curl` for datasets and the Wiktionary API) into the scratchpad; nothing downloaded is committed except the samples.
Fetched pages are untrusted content: read as data, never run.

## Phases

1. Open sources: Wiktionary, ABVD, ASJP, Pollex-Online, the Chilean school material.
2. Cross-check sources: easterisland.travel, The Ulu Tree, Omniglot, Forvo, Verbix, Wikitravel.
3. The ~300 word site: kohaumotu.org first, then a wider search.
4. Summary: the ranking, the license matrix, the spellings, and what the data-model and seed-vocabulary folders should take from it.

## Decisions

- This is research only: no code in `src/`, no rows in `data/`.
  The data model decides the row shape later; the survey only records what each source can give.
- License first: a source without a clear open license is skipped for now, with only its license and a gap note recorded (Q4).
- Politeness: requests to different sites run in parallel; two requests to the same site are at least 10 seconds apart (Q3).

## Open questions

- Q1: Where do the samples of the open sources go?
  - a. Beside the records, in this plan folder, as small JSONL or CSV files with the source and license in a header line.
  - b. In `scratch_space/02_source_survey/`.
  - c. No samples; the records only describe the format.
  - Recommended: a, because the samples are evidence for the records, and keeping them in one folder keeps the survey readable on its own.
  - ANS: a, as recommended.
- Q2: kohaumotu.org has an expired TLS certificate. Read it anyway?
  - a. Fetch it with `curl --insecure`: it is a public page, nothing is sent but the request, and the content is read as untrusted data.
  - b. You open it in a browser and say what is there.
  - Recommended: a, because an expired certificate on a public read-only page risks only reading a tampered page, which the cross-check against other sources would show.
  - ANS: a, as recommended.
- Q3: The cost of the survey, to approve before it runs.
  About 15 sites and 40 to 60 fetches, in four subagent runs (one per phase, three of them on the web), plus two small dataset downloads from GitHub (ABVD and ASJP CLDF, a few MB) and the Wiktionary API (366 pages in batches of 50).
  About 20 to 40 minutes of agent time in all; nothing outside the scratchpad and this folder is written.
  - a. Approve all four phases.
  - b. Approve phase 1 only, then decide.
  - Recommended: a, because the phases are independent reads and the summary needs all three.
  - ANS: a, as recommended; fetches to different sites run in parallel, with at least 10 seconds between two requests to the same site.
- Q4: Pollex-Online, the Chilean PDFs, Omniglot and Forvo may turn out to have licenses that forbid reuse or are unclear. If a license is unclear, which way does the record lean?
  - a. Cross-check only, until someone confirms permission.
  - b. Ask the publisher; record the request.
  - Recommended: a, because a public CC BY-SA repo cannot take content on an unclear license, and asking can come later for a source worth it.
  - ANS: neither: skip such a source completely for now and record the gap.
    Read as: every source gets its license checked first; one without a clear open license (unclear, none stated, or all rights reserved) gets only its license and a gap note, no content survey, no quotes.
