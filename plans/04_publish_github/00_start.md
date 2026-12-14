---
status: draft
priority: 1
description: |
  Publish the repo on GitHub as a public repo, with CI running the checks and the flashcard page on GitHub Pages.
  Before the first push: decide what personal details the history and the files carry, since a public history is permanent.
comment: |
  Asked by the user after merging 03_thin_slice; the roadmap's site ideas name GitHub Pages.
---

# Publish to GitHub

## Idea

The repo has no remote yet.
Publish it as `Pitrified/ite-rapa-nui` (public), run the checks in CI, and serve `web/` on GitHub Pages so the page works on any phone.

## Current state

Checked on 2026-12-14, read only:

- `main` is at `0ee9279`, 26 commits, `.git` is 5.1 MB; branches `feat/01_template_cleanup`, `feat/02_source_survey` and `feat/03_thin_slice` are all ancestors of `main` (merged by fast-forward).
- `github.com/Pitrified/ite-rapa-nui` returns 404: the name is free.
  `Pitrified/fastapi-tools` (a git dependency pinned at `v0.1.0`), `Pitrified/lang-tools` and `Pitrified/python-project-template` are public, so CI can install the dependency and the docs can link lang-tools.
- **Every commit's author and committer email is the user's personal address.** On a public repo it is readable by anyone, in every commit, for good.
- Every commit message ends with a `Claude-Session:` link to a claude.ai session; the links open only for the user.
- Tracked files with personal or local details:
  - `data/lemmas.jsonl` (māuru-uru `ref`) and `plans/03_thin_slice/00_start.md` Q7 say the user was on Rapa Nui and confirmed the word with speakers there, in December 2026.
  - Local paths in plans: `~/repos/lang-tools`, `~/repos/fastapi-tools`, a `/tmp/claude-1000/...` scratch path in `plans/02_source_survey/03.1_word_site.md`.
  - `~/cred/ite-rapa-nui/.env` in the README and docs: a generic convention, not a secret.
- No secrets found so far: detect-secrets runs on every commit (baseline `.secrets.baseline`), and the app's only key, `SAMPLE_API_KEY`, lives outside the repo; tests set a dummy value.
- Third-party content committed: the survey samples in `plans/02_source_survey/01.2_samples/` (Wiktionary CC BY-SA 4.0, IDS CC BY 4.0, ABVD CC BY 4.0, ASJP CC BY 4.0, Thompson 1891 public domain), each file with a header naming source and license; and the data rows under `LICENSE-DATA`.
- `.github/` holds only `copilot-instructions.md`: no workflows.
- `site/` (old MkDocs output) is untracked and ignored, still on disk.
- This box has no GitHub credentials: the user creates the repo and pushes from the trusted machine.

## Approach

1. Clean what should not be public (Q1-Q3), rewriting the history if Q1 says so; this is the only cheap moment, before the first push.
2. Add a CI workflow: `uv sync`, the Playwright browser, `make check`, `make data-check`, `pre-commit run --all-files`.
3. Add a Pages workflow deploying `web/` as it is (the built JSON is committed and CI checks it is fresh).
4. The user creates the repo and pushes; Pages is enabled in the repo settings; the README gets the page link and a CI badge.

## Open questions

- Q1: All 26 commits carry the personal email as author and committer.
  - a. Rewrite the history before the first push, with the GitHub no-reply address (`<id>+Pitrified@users.noreply.github.com`, shown in GitHub's email settings), and set it as this repo's `user.email`; commit ids change, the feature branches are rebuilt or deleted.
  - b. Keep the personal email.
  - Recommended: a, because nothing is pushed yet, so a rewrite costs nothing now and is impossible to make clean later.
  - NEW_ANS:
- Q2: The `Claude-Session:` links in the commit messages.
  - a. Keep them: they only open for the user and record which session made a commit.
  - b. Strip them in the same rewrite as Q1.
  - Recommended: a, because they hold no private content and are the attribution the tooling asks for.
  - NEW_ANS:
- Q3: The location detail ("the user, on Rapa Nui, in December 2026") in `data/lemmas.jsonl` and the plan.
  - a. Keep it as written.
  - b. Reword to "confirmed by Rapa Nui speakers" with no mention of the maintainer's trip, in the data and the plan; the old wording stays in the history unless Q1's rewrite also edits it.
  - c. As b, and the rewrite (Q1 a) changes the old commits too.
  - Recommended: b, the data keeps its provenance; the trip is not needed to judge it.
  - NEW_ANS:
- Q4: Which branches to push.
  - a. `main` only; delete the merged feature branches locally (they are ancestors of `main`).
  - b. `main` and every `feat/*` branch.
  - Recommended: a, because the merged branches add no commits, and the plans folders keep the record.
  - NEW_ANS:
- Q5: Pages source.
  - a. A GitHub Actions workflow that uploads `web/` on each push to `main`.
  - b. Deploy from a branch: Pages only serves the root or `/docs` of a branch, so `web/` would have to move.
  - Recommended: a, `web/` stays where it is and `docs/` stays plain Markdown.
  - NEW_ANS:
- Q6: CI scope.
  - a. One workflow on push and pull request: `make check` (including the Playwright page tests), `make data-check`, and `pre-commit run --all-files`.
  - b. Only `make check`.
  - Recommended: a, the pre-commit hooks include tool-pins and detect-secrets, which `make check` does not run.
  - NEW_ANS:
- Q7: Local paths in plan files (`~/repos/...`, the `/tmp/claude-1000/...` scratch path).
  - a. Leave them: plans are a diary of how the work was done on this machine.
  - b. Replace them with repo links (`github.com/Pitrified/lang-tools`) and drop the scratch path.
  - Recommended: b for the scratch path (it points nowhere for a reader), a for the `~/repos` mentions, which read as "a checkout of lang-tools".
  - NEW_ANS:
