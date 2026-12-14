# implementation tracking

Strip what the project template brought that ʻite does not use, keeping a login-free FastAPI webapp.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- Render goes entirely, the `RENDER` location included.
- The sample params/config stay as the pattern reference until a real params class exists.

## Phases

| #  | Phase                            | Plan                                                     | Status  |
| -- | -------------------------------- | -------------------------------------------------------- | ------- |
| 1  | Baseline install and checks      | [`01_baseline.md`](01_baseline.md)                       | done    |
| 2  | Remove LLM extras and Render     | [`02_llm_and_render.md`](02_llm_and_render.md)           | planned |
| 3  | Webapp without the Google login  | [`03_webapp_no_login.md`](03_webapp_no_login.md)         | planned |
| 4  | Docs, instructions, leftovers    | [`04_docs_and_leftovers.md`](04_docs_and_leftovers.md)   | planned |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : bootstrapped the folder from the roadmap's Q8; inventoried the template; raised Q1-Q5; phases 3 and 4 wait on them.
- 2026-12-14 : folded in Q1-Q5, all as recommended (Q1 b, Q2-Q5 a); phases 3 and 4 planned; folder in progress.
- 2026-12-14 : bootstrap commit 0df4de4 on main (template as generated, plus plans and CLAUDE.md); cut feat/01_template_cleanup.
- 2026-12-14 : phase 1 - reviewed (added the .gitignore static fix); installed; only CPY001 failed lint, ignored it; static assets now tracked; pre-commit tool-pins failed, pinned ruff/pyright/nbstripout to the lock; all gates green (003e1ef). Found: data/ is git-ignored; no LICENSE (roadmap Q9).
