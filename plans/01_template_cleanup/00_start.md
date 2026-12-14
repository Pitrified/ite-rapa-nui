---
status: in progress
priority: 1
description: |
  Strip what `python-project-template` brought that ʻite does not use:
  the Haystack/OpenAI extras, the Render deploy, the Google login, the old agent files,
  and the template's own docs and samples. Keep the FastAPI webapp, login-free.
comment: |
  First folder spun off from the roadmap, plans/00_roadmap/00_start.md (Q8 and "Candidate feature folders").
---

# Template cleanup

## The idea

The repo was created from `python-project-template` and nothing has been changed yet.
The roadmap (`00_roadmap/00_start.md` Q8) decided what stays:

- keep the FastAPI webapp, for when the site stops being static, but without the Google login;
- remove the Render config and the LLM extras;
- AI-generated content is made by agents in a Claude Code session, so the repo's code needs no LLM library.

The template ships its own checklist for this step, `scratch_space/00_vibes/01-post-rename-cleanup.md`.
This folder follows it, with the answers the roadmap already gave.

## Current state

Read on 2026-12-14.

- The repo has no commits; every file is untracked.
  There is no `uv.lock` and no `.venv`, so `make check` has never run here.
- `pyproject.toml`: `requires-python = "==3.14.*"`, `.python-version` is 3.14, ruff targets `py313`.
  Runtime dependencies: `chroma-haystack`, `haystack-ai`, `ollama-haystack`, `openai`, `tiktoken` (LLM extras), plus `python-dotenv`, `loguru`.
  Extra `webapp`: `fastapi-tools` from `git+https://github.com/Pitrified/fastapi-tools@v0.1.0`.
  Description is still "Add your description here".
- No source file imports haystack, openai, ollama, tiktoken or chroma; they are dependencies only.
  The copilot instructions and the docs still describe a "Haystack 2.x + OpenAI AI layer".
- Render: `render.yaml`; `EnvLocationType.RENDER` in `params/env_type.py`;
  `load_render_config` in `params/ite_rapa_nui_paths.py`; a Render branch and a Render redirect URI in `params/webapp/webapp_params.py`;
  the location dispatch in `params/sample_params.py`; and the tests and docs that cover them.
- Google login, ours: `webapp_params.py` (Google client id, secret, redirect, the prod check that requires a client id),
  `routers/pages_router.py` (landing redirects a logged-in user, `/dashboard`, the user-card partial, the OAuth error messages),
  `api/v1/api_router.py` (`/protected`), `services/user_service.py`,
  templates `dashboard.html`, `landing.html` (login link), `navbar.html`, `user_card.html`,
  tests `test_auth.py` (12), `test_security.py` (9), most of `test_pages.py` (22),
  `nokeys.env` (Google and session secrets), `docs/guides/webapp_setup.md`.
- Google login, in `fastapi-tools` v0.1.0 (`~/repos/fastapi-tools/src/fastapi_tools/factory.py`):
  `create_app` always mounts the auth router, `WebappConfig.google_oauth` is a required field,
  and the default lifespan always builds a `GoogleAuthService`.
  A custom `lifespan` can be passed; the auth router cannot be left out.
  `fastapi-tools` has a TODO note to make OAuth optional (`scratch_space/vibes/05-oauth-optional.md` there), not started.
  It also serves Bulma, HTMX and Swagger at `/vendor/`, which `templates/base.html` uses.
- Old agent shape: `.github/agents/` (7 files, `meta-agent.md` points at the deleted `AGENTS.md`),
  `.github/prompts/plan-staticFolRelocation.prompt.md` (a template-era plan, already done in the template).
  `.github/copilot-instructions.md` describes the template, and `CLAUDE.md` imports it.
- Docs: MkDocs (`mkdocs.yml`, `docs/`, `.github/workflows/docs.yml`), deployed to GitHub Pages on push to `main`.
  The roadmap also wants GitHub Pages for the drill site (see Q3).
- Template leftovers: `README.md` (generic setup), `README_POST_CREATE.md` (template rename instructions, points at `meta/` which is not here),
  `scratch_space/01_feature_sample/`, `scratch_space/02_ite_rapa_nui_sample/` (sample notebooks),
  `scratch_space/issue_ruff_cpy001.md` (an issue draft about the template, from `abyss`),
  the `dev-sample-lib` target in the `Makefile`, `SAMPLE_API_KEY` in `nokeys.env`.
- The sample params/config (`params/sample_params.py`, `config/sample_config.py`) are the template's reference for the Config/Params pattern,
  and `docs/guides/params_config.md` explains them.

## Approach

Four phases, cheapest first, each ending with `make check` green:

1. Baseline: install, run the checks on the untouched template, record what fails before anything is removed.
2. Remove the LLM extras and Render.
3. Webapp without the Google login.
4. Docs, instructions and leftovers.

Phase 3 follows Q1, phase 4 follows Q3 to Q5.

## Decisions

- Render goes entirely, the enum value included, not only `render.yaml` (roadmap Q8).
- The sample params/config stay for now: the webapp params follow the same pattern and the guide explains it.
  They can go when the first real params class exists.
- The Python pin (3.14, ruff at `py313`) is left as the template set it; it is not part of this cleanup.

## Open questions

- Q1: How does the webapp drop the Google login, given that `fastapi-tools` v0.1.0 always mounts its auth routes and requires a Google config?
  - a. Drop `fastapi-tools`: a plain FastAPI app with the health route, the landing page and the error page.
    Bulma and HTMX then have to be vendored here (the template's `cdn_load.sh` is known to be faulty, `fastapi-tools` `02_vendor_fetch`), and the security middleware is lost.
  - b. Keep `fastapi-tools` v0.1.0; remove our login surface (dashboard, user card, `/protected`, user service, Google params, login links, their tests);
    pass a placeholder Google config and a lifespan that builds no auth service.
    The library's `/auth/...` routes stay mounted and unused. A workaround: the real fix is c.
  - c. First make OAuth optional in `fastapi-tools` (its own folder and a new tag, in that repo), then use it here.
    Blocks this phase on another repo.
  - Recommended: b, because it keeps the vendored assets and middleware, needs no other repo now, and moves to c by changing one tag and one call when `fastapi-tools` gets optional OAuth.
  - ANS: b, as recommended.
- Q2: The repo has no commits. Commit the template as it is now, before cleaning?
  - a. Yes: one bootstrap commit on `main` (the template, plus `plans/`, `CLAUDE.md`, the `AGENTS.md` removal), then cut `feat/01_template_cleanup`.
  - b. No: do the cleanup first and make the first commit from the cleaned tree.
  - Recommended: a, because then every removal is a reviewable diff, and the branch convention needs a `main` to cut from.
  - ANS: a, as recommended.
- Q3: MkDocs deploys to GitHub Pages, and the roadmap wants GitHub Pages for the drill site; a repo has one Pages site.
  - a. Drop MkDocs and its workflow; keep `docs/` as plain Markdown, which GitHub renders; Pages is free for the site.
  - b. Keep MkDocs and serve the drill site from a subpath of the same Pages build.
  - c. Keep MkDocs untouched for now and decide in the build-and-site folder.
  - Recommended: a, because the learner site is the product, the docs are a few guides, and one build to maintain is simpler than two merged ones.
  - ANS: a, as recommended.
- Q4: The old agent shape: remove `.github/agents/` and `.github/prompts/` entirely, as `AGENTS.md` was?
  - a. Remove both; rewrite `.github/copilot-instructions.md` for ʻite (keep its style, testing and lint sections).
  - b. Rewrite the agent files for this project.
  - Recommended: a, because they describe a workflow (prototype notebooks, agents per role) that the `plans/` folders replace.
  - ANS: a, as recommended.
- Q5: The template leftovers in `scratch_space/`: the two sample notebook folders, the post-rename checklist, the CPY001 issue draft.
  - a. Delete all four once this folder is done; the issue draft belongs to the template repo.
  - b. Keep the notebooks as examples.
  - Recommended: a, because nothing here will use them, and the template still has its own copies.
  - ANS: a, as recommended.
