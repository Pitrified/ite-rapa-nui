---
status: done
---

# Phase 4 - First push and checks

## Overview

The user pushes `main` and sets Pages to Actions; the checks on GitHub and the live page close the folder.
Context: [`00_start.md`](00_start.md); this box cannot push.

## Goals

1. `main` on GitHub, with the folder merged into it first (fast-forward, as before).
2. CI green on GitHub; the Pages deploy green; the page loads at its URL.

## Plan

- Merge `feat/04_publish_github` into `main` (a separate go-ahead from the user, as for every merge).
- Hand the user: `git -C /home/pmn/repos/ite-rapa-nui push -u origin main`, run from an `ssh -A` session.
- The user sets Settings > Pages > Source to "GitHub Actions" (before or after the push; the first deploy fails if after, and is re-run by hand).
- Read the runs from here without credentials: the public API (`api.github.com/repos/Pitrified/ite-rapa-nui/actions/runs`), and `curl` the page.

## Done when

- CI and Pages runs green; the page returns 200 and the user has opened it on their phone.

## What the implementation found

- The first push failed CI on a template test that read the developer's own `~/cred` file; fixed in fff44d5 (a `load_env` test with a temporary home).
- The first Pages run failed at `configure-pages` because Pages was not yet set to "GitHub Actions"; after the setting and the second push, it deployed.
- The user opened the live page on their phone on 2026-12-14.
