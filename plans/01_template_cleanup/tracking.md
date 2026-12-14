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
| 2  | Remove LLM extras and Render     | [`02_llm_and_render.md`](02_llm_and_render.md)           | done    |
| 3  | Webapp without the Google login  | [`03_webapp_no_login.md`](03_webapp_no_login.md)         | done    |
| 4  | Docs, instructions, leftovers    | [`04_docs_and_leftovers.md`](04_docs_and_leftovers.md)   | done    |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : bootstrapped the folder from the roadmap's Q8; inventoried the template; raised Q1-Q5; phases 3 and 4 wait on them.
- 2026-12-14 : folded in Q1-Q5, all as recommended (Q1 b, Q2-Q5 a); phases 3 and 4 planned; folder in progress.
- 2026-12-14 : bootstrap commit 0df4de4 on main (template as generated, plus plans and CLAUDE.md); cut feat/01_template_cleanup.
- 2026-12-14 : phase 1 - reviewed (added the .gitignore static fix); installed; only CPY001 failed lint, ignored it; static assets now tracked; pre-commit tool-pins failed, pinned ruff/pyright/nbstripout to the lock; all gates green (003e1ef). Found: data/ is git-ignored; no LICENSE (roadmap Q9).
- 2026-12-14 : phase 2 - removed the LLM deps, render.yaml and the RENDER location (2c69603); 75 tests green; the leftover grep hits are Jinja "render" verbs only. Found 8 Markdown files failing `ruff format --check`, moved to phase 4.
- 2026-12-14 : phase 3 reviewed against fastapi-tools v0.1.0: default lifespan kept (GoogleAuthService validates nothing), session settings kept (required by the library), template and fixture steps made specific.
- 2026-12-14 : phase 3 - login surface removed, placeholder Google config for fastapi-tools (6b639c7); 53 tests green; smoke test 200 on /, /health, vendor and static assets with no Google or session vars. Library /auth routes stay mounted. Removed 9 uncollected library tests.
- 2026-12-14 : phase 4 reviewed: API reference links, docs targets and MkDocs text in the instructions added; Makefile DEPS target retargeted to fastapi-tools; SAMPLE_API_KEY stays (read by SampleParams).
- 2026-12-14 : phase 4 - MkDocs, agent files, post-create readme and samples removed; README, copilot instructions and docs rewritten; Makefile dev target now fastapi-tools; meta/* ruff ignore dropped (7d3b4ea). make check, ruff format --check and pre-commit all green, 53 tests. Left: the ignored site/ build folder (delete blocked here).
- 2026-12-14 : folder done; all four phases closed. Open elsewhere: roadmap Q9 (license), data/ is git-ignored (for the data-model folder), fastapi-tools optional OAuth (its own repo).
- 2026-12-14 : after closing: added LICENSE (MIT) and LICENSE-DATA (CC BY-SA 4.0), roadmap Q9 (21666f6); un-ignored data/ so the language data can be tracked there.
