---
status: done
---

# Phase 3 - Pages workflow

## Overview

Serve `web/` at `https://pitrified.github.io/ite-rapa-nui/`.
Context: [`00_start.md`](00_start.md) Q5.

## Goals

1. `.github/workflows/pages.yml` on push to `main` (and by hand): `actions/configure-pages`, `actions/upload-pages-artifact` with `path: web`, `actions/deploy-pages`; permissions `pages: write`, `id-token: write`; one deploy at a time.
2. The README links the live page; `docs/guides/web_page.md` describes the deploy.

## Plan

- The page fetches `data/lexicon.json` by a relative path, so it works under the `/ite-rapa-nui/` subpath: check the page code for absolute paths.
- The deploy uploads the committed JSON; CI (phase 2) is what guarantees it is fresh. Run the deploy only after CI passes? Keep them separate for now: a stale JSON fails CI visibly, and the test that compares it runs in every `make check`.
- Pages must be switched to "GitHub Actions" as its source in the repo settings: a user step, in phase 4.

## Out of scope

- A custom domain.

## Done when

- The workflow file is committed and parses; the live page loads on the user's phone (phase 4).

## What the implementation found

- The page's three paths (`style.css`, `app.js`, `data/lexicon.json`) are relative: it works under the subpath.
- The deploy runs beside CI, not after it, as planned: a stale JSON fails CI on the same push.
- YAML parsed; the action inputs (`path`, the `page_url` output) checked against each action's `action.yml`.
- README and `docs/guides/web_page.md` link the live URL, which answers only after phase 4.
