# implementation tracking

Publish the repo on GitHub: clean what should not be public, add CI and a Pages deploy of `web/`, then the user pushes. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- No history rewrite; personal email and session links stay (`00_start.md` Q1, Q2).
- Only `main` is pushed (Q4); Pages through an Actions workflow (Q5); CI runs `make check`, `make data-check` and the pre-commit hooks (Q6).
- The box has no GitHub credentials: every push, and the repo settings, are the user's.

## Phases

| #  | Phase                       | Plan                                           | Status  |
| -- | --------------------------- | ---------------------------------------------- | ------- |
| 1  | Public cleanup              | [`01_public_cleanup.md`](01_public_cleanup.md) | done |
| 2  | CI workflow                 | [`02_ci.md`](02_ci.md)                         | done |
| 3  | Pages workflow              | [`03_pages.md`](03_pages.md)                   | done |
| 4  | First push and checks       | [`04_push.md`](04_push.md)                     | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : drafted the folder, Q1-Q7 raised and answered (keep the email, reword the trip, main only, Pages by Actions, full CI); `origin` set to the new empty GitHub repo over SSH, identity set in the repo config.
- 2026-12-14 : phase 1 - trip wording removed from the data and the plans, scratch path dropped, merged branches deleted; checks green.
- 2026-12-14 : phase 2 - CI workflow (checks, data check, pre-commit, Playwright Chromium), badge and guide; YAML parsed, actionlint not run (blocked), first run waits for the push.
- 2026-12-14 : phase 3 - Pages workflow deploying web/ as it is; README and guide link the live URL; waits for the push.
- 2026-12-14 : phase 4 - main fast-forwarded to this branch with the user's go-ahead; waits for the user's push and the Pages setting.
- 2026-12-14 : first push; CI failed on `tests/config/test_env_vars.py`, a template test that checked the developer's own `~/cred/ite-rapa-nui/.env` rather than code; replaced by `tests/params/test_load_env.py` (a temporary home with and without the file); the suite passes with an empty home, as on CI.
- 2026-12-14 : second push (fff44d5): CI and Pages runs green; the live page answers 200 with the committed JSON, and a headless-Chromium run on the live URL loads 23 cards and the way back from a card; waits for the user to open it on their phone.
- 2026-12-14 : the user checked the live page on their phone; phase 4 closed, folder done.
