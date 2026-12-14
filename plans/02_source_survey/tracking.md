# implementation tracking

Check every Rapa Nui source from the roadmap by hand: content, size, license, spelling, format, and find the ~300 word site.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- Research only: no code, no `data/` rows; records and samples live in this folder.
- No content is copied from a source without an open license.

## Phases

| #  | Phase                         | Plan                                               | Status |
| -- | ----------------------------- | -------------------------------------------------- | ------ |
| 1  | Open sources                  | [`01_open_sources.md`](01_open_sources.md)         | done |
| 2  | Cross-check sources           | [`02_crosscheck_sources.md`](02_crosscheck_sources.md) | done |
| 3  | The ~300 word site            | [`03_word_site_hunt.md`](03_word_site_hunt.md)     | done |
| 4  | Summary                       | [`04_summary.md`](04_summary.md)                   | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : bootstrapped the folder from the roadmap; checked that Wiktionary's API (366 pages), the ABVD and ASJP CLDF repos and Pollex answer; raised Q1-Q4.
- 2026-12-14 : folded in Q1-Q4 (Q4: skip non-open sources, record the gap; phase 2 is now license checks only); phases 1-3 started in parallel.
- 2026-12-14 : phases 1-3 ran as six parallel subagents (Wiktionary, ABVD+ASJP, Pollex, Chile, cross-check licenses, word site), 10 s per-site spacing; each result checked (counts recounted, license quotes found in saved pages). Main agent added Spanish Wiktionary content and surveyed IDS, found by the search.
- 2026-12-14 : phase 4 - summary written (04.1_summary.md): open sources are en/es Wiktionary, IDS, ABVD, ASJP, Thompson 1891; Pollex, Chile, kohaumotu and the cross-check sites are gaps; ~300 word site not found. Roadmap table superseded by the summary; roadmap Q10-Q12 raised. Folder done.
- 2026-12-14 : roadmap Q10-Q12 answered: the remembered site is not Wiktionary but the search stops; ŋ is the standard for ng; all gaps stay gaps, the Chilean material included (its site showed a plain-HTTP warning in the user's browser and times out from this box).
