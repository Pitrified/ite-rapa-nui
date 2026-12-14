---
status: done
---

# Phase 4 - Build and flashcard page

## Overview

Turn the rows into one JSON and drill them on a static page.
Context: [`00_start.md`](00_start.md); after [`03_seed_words.md`](03_seed_words.md).

## Goals

1. `make build` writes `web/data/lexicon.json` from the accepted rows only.
2. A static page `web/index.html` with flashcards Rapa Nui to English and back (Spanish shown too), progress in `localStorage`.
3. A conversation view: step through the turns one at a time, the Rapa Nui first and the translation on tap, each word linked to its card.
4. An attribution section on the page: each source with its license, the AI-generated mark on rows that carry it, and the data license.

## Plan

- Build module `src/ite_rapa_nui/lexicon/build.py` and a `make build` target; the JSON holds the cards (lemma, text, part of speech, the accepted lead gloss per language of each concept with the other glosses beside it, origin, sources), the conversation with its sentences, and a sources list; a test checks its shape and that non-accepted rows are left out.
  Whether the built JSON is committed: yes for now, so the page works from a plain checkout and later from GitHub Pages without a build step.
- `web/index.html`, `web/app.js`, `web/style.css`: one card at a time, flip on tap, "knew it" / "again", direction toggle, a count of cards seen; progress keyed by word id in `localStorage` (it may be lost, nothing important lives there).
  Fonts must render ʻ, ŋ and the macrons: check on the page.
- Review of 2026-12-14, against the seed data:
  - A card is a sense (lemma + concept), not a lemma: `hā` and `rima` have two senses each, and glosses hang on the concept; progress is keyed by sense id. 23 cards from 20 lemmas.
  - The conversation links each word to the card of the lemma's `is_best` sense (else its first).
  - The build runs the checker first and refuses to write when it reports errors.
  - The output is deterministic (sorted keys and rows, `ensure_ascii=False`, trailing newline), and a test rebuilds from `data/` and compares with the committed `web/data/lexicon.json`, so a stale build fails `make check`.
  - The committed JSON carries the sha1 ids, so `web/data/lexicon.json` joins `data/*.jsonl` in the detect-secrets exclude.
- Serve locally with `python3 -m http.server -d web`; a `make web` target.
- Accessibility basics: buttons are buttons, keyboard works (space to flip, arrows to answer), text contrast.
- Document the build and the page in the README and `docs/`.

## Out of scope

- GitHub Pages deploy (no remote yet).
- Other drills (pair matching, sentence reconstruction of the conversation turns).
- Serving the page from the FastAPI webapp.

## Done when

- `make check` green including the build test.
- The page works on the user's phone or desktop browser: the user checks it, so the phase stays in progress until they have.

## What the implementation found

- Built by a subagent, reviewed and committed in 9a4d49c: 23 cards, 4 sentences, 1 conversation; 191 tests.
- `.gitignore` ignores `*.json`, so the built file needed `!web/data/lexicon.json`; `IteRapaNuiPaths` gained `web_fol`.
- A card is marked AI generated when its lemma, sense or any shown gloss is, so many cards carry the mark (an AI Spanish gloss or an AI synonym is enough).
- One IPA value lacked the slashes the others have (`koe`); fixed in the data.
- A headless browser run checked the page logic (flip, answer, direction, conversation, links); the look on a real screen waits for the user.
- The user checked the page in a browser on 2026-12-14 and approved it. A word opened from the conversation lands on the Cards tab; the way back is the Conversation tab, which keeps the line reached. There is no back button on the card and no browser-history support.
