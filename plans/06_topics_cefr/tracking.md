# implementation tracking

Topics on concepts and CEFR levels on senses, as lang-tools has them, on ite's own learner scale; the page filters by both. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- lang-tools' names and places; lang-tools' 26 topics plus `culture`; every level AI-set from a written rubric and marked estimated.

## Phases

| #  | Phase                          | Plan                                       | Status  |
| -- | ------------------------------ | ------------------------------------------ | ------- |
| 1  | Model, checker and build       | [`01_model.md`](01_model.md)               | done |
| 2  | Tag the existing rows          | [`02_tag_rows.md`](02_tag_rows.md)         | done |
| 3  | Filters on the page            | [`03_page_filters.md`](03_page_filters.md) | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : planned with 05_page_polish and 07_vocabulary_pass.
- 2026-12-14 : phase 1 reviewed: plan stands; `Sense` gains the two lang-tools fields, the topic vocabulary is a code constant.
- 2026-12-14 : phase 1 - model, checks, build and rubric (c4f3796); 223 tests.
- 2026-12-14 : phase 2 - 23 senses levelled (22 A1, breathe A2), 23 concepts tagged from lang-tools with three changes; phase 3 reviewed, plan stands.
- 2026-12-14 : phase 3 - filters by level and topic, exclusions stored (84aa4c9); 236 tests; folder done.
