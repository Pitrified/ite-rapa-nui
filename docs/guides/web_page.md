# Web page

The learning page is a static site in `web/`: plain HTML, CSS and JavaScript, with no framework, no CDN and no build step for the page itself.
It loads one file, `web/data/lexicon.json`, which is built from the `data/*.jsonl` tables.

## Build the data

```bash
make build
```

`make build` runs `python -m ite_rapa_nui.lexicon.build`, the code is in `src/ite_rapa_nui/lexicon/build.py`.
It loads the tables and runs the data checker first; if the checker reports errors, it prints them and writes nothing.
Only rows with `status` `accepted` are built; `proposed` and `rejected` rows are left out.

The output is deterministic: sorted keys, rows sorted by id, UTF-8 without escapes, a trailing newline.
`web/data/lexicon.json` is committed, so the page works from a plain checkout.
A test rebuilds from `data/` and compares with the committed file, so a stale build fails `make check`: run `make build` after changing `data/`.

## Open the page

```bash
make web
```

This serves `web/` at `http://localhost:8000`.
The page fetches its data, so it does not work when `index.html` is opened from disk.

## Version

The footer shows the version and the deploy, as `v0.2.0 · abc1234`.
The version is `pyproject.toml`'s, which `make build` writes into the JSON as `app_version`; a test fails when the committed JSON carries an older one.
Bump the minor for each feature that changes the page and the patch for a fix, then run `make build`.
The commit comes from `build.json`, which only the Pages deploy writes (never committed) and the page fetches past the cache; a local copy shows `local`.
GitHub Pages caches files for about ten minutes, so after a push the commit in the footer is how to tell whether a reload got the new page.

## Deploy

`.github/workflows/pages.yml` publishes `web/` as it is to GitHub Pages on every push to `main`, at `https://pitrified.github.io/ite-rapa-nui/`.
There is no build step in the deploy: the committed `web/data/lexicon.json` is served, and the CI workflow fails when it differs from a fresh build (see [ci.md](ci.md)).
Every path in the page is relative, so it works under the `/ite-rapa-nui/` subpath.
The repo's Pages source is set to "GitHub Actions" in its settings.

## The JSON

- `data_license`: the license of the data, `CC BY-SA 4.0`.
- `sources`: each source with `id`, `title`, `url` and `license`.
- `cards`: one card per accepted sense, that is a lemma on a concept, not one card per lemma.
  A word with two meanings, such as `hā` (four, breathe), has two cards.
  A card has `id` (the sense id), `lemma_id`, `text`, `part_of_speech`, `ipa`, `glosses`, `origin` and `sources`.
  `glosses` is `{"en": {"lead": ..., "others": [...]}, "es": {...}}`: the lead gloss is the answer, the others are shown beside it.
  `origin` is `ai_generated` when the lemma, the sense or any accepted gloss of the concept is, else `sourced`.
  A sense whose concept has no accepted gloss builds no card.
- `sentences`: each with `id`, `text`, `translations`, `lemma_ids`, `origin` and `word_cards`.
  `word_cards` maps a lemma id to the card the word links to: the card of the lemma's `is_best` sense, else its first.
- `conversations`: each with `id`, `title`, `origin` and `turns` (`speaker` and `sentence_id`).
  A conversation is left out when one of its sentences is not accepted.

## The page

- Cards: one card at a time, in either direction (Rapa Nui to English and Spanish, or back).
  The answer shows the lead gloss in each language with the other glosses beside it.
  "Again" and "Knew it" record the answer, and the next card favors cards not yet seen and cards answered "again".
  Space flips the card, the left arrow answers "again" and the right arrow answers "knew it".
- Conversation: one line at a time, the Rapa Nui first.
  Tapping a line shows its translation, tapping a word opens its card.
  A card opened from a word shows a "Back to the conversation" link; the browser back button, Escape and the Conversation tab also return there, at the line reached.
  The link goes away once you answer the card or switch to another tab.
- Sources: each source with its license and link, the count of rows carrying the "AI generated" mark, the data license (CC BY-SA 4.0) and the code license (MIT).
  The mark is also shown on the cards and lines it applies to.

Progress is stored in `localStorage` under one key, keyed by sense id: how often a card was seen and known, and the last answer.
It lives in the browser only and may be lost; "Reset my progress" clears it.

Rapa Nui text is marked `lang="rap"`.
The font stack is `system-ui`, Noto Sans, then the platform defaults; check that the glottal stop `ʻ`, `ŋ` and the macron vowels render on a new device.

## Tests

`tests/web/test_page.py` serves `web/` on a free local port and drives the page in headless Chromium through Playwright, as part of `make check`.
It covers loading a card, flipping it, and every way back from a card opened in the conversation.
Playwright is pinned in the `test` dependency group, and its browser build comes from the shared cache in `~/.cache/ms-playwright`.
After changing the pin, run `uv run playwright install chromium` to fetch the build the new version needs.
