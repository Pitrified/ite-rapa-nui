---
status: in progress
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
- `github.com/Pitrified/ite-rapa-nui` was then created by the user, empty (`git ls-remote` lists nothing); `origin` points to it over SSH.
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

1. Clean what should not be public (Q3, Q7) and the merged branches (Q4); no history rewrite (Q1).
2. Add a CI workflow: `uv sync`, the Playwright browser, `make check`, `make data-check`, `pre-commit run --all-files`.
3. Add a Pages workflow deploying `web/` as it is (the built JSON is committed and CI checks it is fresh).
4. The user creates the repo and pushes; Pages is enabled in the repo settings; the README gets the page link and a CI badge.

## Open questions

- Q1: All 26 commits carry the personal email as author and committer.
  - a. Rewrite the history before the first push, with the GitHub no-reply address (`<id>+Pitrified@users.noreply.github.com`, shown in GitHub's email settings), and set it as this repo's `user.email`; commit ids change, the feature branches are rebuilt or deleted.
  - b. Keep the personal email.
  - Recommended: a, because nothing is pushed yet, so a rewrite costs nothing now and is impossible to make clean later.
  - ANS: b, keep the personal email, as every other public repo of the user already shows it; no rewrite. The remote and this repo's `user.name` / `user.email` are set as in the user's other repos (SSH remote `git@github.com:Pitrified/ite-rapa-nui.git`).
- Q2: The `Claude-Session:` links in the commit messages.
  - a. Keep them: they only open for the user and record which session made a commit.
  - b. Strip them in the same rewrite as Q1.
  - Recommended: a, because they hold no private content and are the attribution the tooling asks for.
  - ANS: a, keep the links.
- Q3: The location detail ("the user, on Rapa Nui, in December 2026") in `data/lemmas.jsonl` and the plan.
  - a. Keep it as written.
  - b. Reword to "confirmed by Rapa Nui speakers" with no mention of the maintainer's trip, in the data and the plan; the old wording stays in the history unless Q1's rewrite also edits it.
  - c. As b, and the rewrite (Q1 a) changes the old commits too.
  - Recommended: b, the data keeps its provenance; the trip is not needed to judge it.
  - ANS: b, reword in the data and the plan; the history keeps the old wording.
- Q4: Which branches to push.
  - a. `main` only; delete the merged feature branches locally (they are ancestors of `main`).
  - b. `main` and every `feat/*` branch.
  - Recommended: a, because the merged branches add no commits, and the plans folders keep the record.
  - ANS: a, push `main` only; delete the merged feature branches locally.
- Q5: Pages source.
  - a. A GitHub Actions workflow that uploads `web/` on each push to `main`.
  - b. Deploy from a branch: Pages only serves the root or `/docs` of a branch, so `web/` would have to move.
  - Recommended: a, `web/` stays where it is and `docs/` stays plain Markdown.
  - ANS: a, an Actions workflow uploads `web/`.
- Q6: CI scope.
  - a. One workflow on push and pull request: `make check` (including the Playwright page tests), `make data-check`, and `pre-commit run --all-files`.
  - b. Only `make check`.
  - Recommended: a, the pre-commit hooks include tool-pins and detect-secrets, which `make check` does not run.
  - ANS: a, `make check`, `make data-check` and `pre-commit run --all-files`.
- Q7: Local paths in plan files (`~/repos/...`, the `/tmp/claude-1000/...` scratch path).
  - a. Leave them: plans are a diary of how the work was done on this machine.
  - b. Replace them with repo links (`github.com/Pitrified/lang-tools`) and drop the scratch path.
  - Recommended: b for the scratch path (it points nowhere for a reader), a for the `~/repos` mentions, which read as "a checkout of lang-tools".
  - ANS: b for the scratch path, a for the `~/repos` mentions.

## Decisions

- No history rewrite: the personal email stays (Q1), the session links stay (Q2).
- Only `main` is published (Q4); the plans folders keep the record of the feature branches.
- Pages deploys `web/` through an Actions workflow (Q5); CI runs every gate (Q6).
