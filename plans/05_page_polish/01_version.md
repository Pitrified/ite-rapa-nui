---
status: done
---

# Phase 1 - Version and deployed commit

## Overview

Show which version and which deploy the page is, so a reload tells a fresh deploy from a cached one.
Context: [`00_start.md`](00_start.md).

## Goals

1. `pyproject.toml` at `0.2.0`; `make build` writes `app_version` from it into `web/data/lexicon.json`.
2. The Pages workflow writes `web/build.json` with the commit and the deploy time before the upload; `.gitignore` ignores it.
3. The page footer shows `v0.2.0 · <short commit>` (or `· local`), with the deploy time on hover/title.

## Plan

- Read the version with `importlib.metadata.version("ite-rapa-nui")`, the installed package's, which `uv sync` keeps in step with `pyproject.toml` (check it updates after a bump with `uv sync`; else read `pyproject.toml` with `tomllib`).
- Test: the built JSON's `app_version` equals the project version (the freshness test already compares the whole file; add the explicit check for a clear message).
- Workflow step: `printf '{"commit":"%s","deployed":"%s"}\n' "$GITHUB_SHA" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > web/build.json`.
- `fetch("build.json", {cache: "no-store"})`, failure means local.
- Page test: the footer shows the version from the JSON and `local` with no `build.json`.
- Docs: the version and bump rule in `docs/guides/web_page.md`.

## Done when

- `make check` green; the footer shows the version locally; after the push, the live footer shows the commit (checked in the last folder's push, or by the user).

## What the implementation found

- The version is read from `pyproject.toml` with `tomllib`, not from package metadata, which only follows a bump after `uv sync`; the uv-lock hook then updated `uv.lock` for the bump.
- Tests: the shape test checks `app_version`, a test fails when the committed JSON has an older version, two page tests cover `local` and a stamped commit (route-mocked `build.json`); 203 tests.
- The live footer is checked after the push.
