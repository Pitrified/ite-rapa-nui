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

The footer shows the version and the deploy, as `v0.4.1 · abc1234`.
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
  A card has `id` (the sense id), `lemma_id`, `text`, `part_of_speech`, `ipa`, `glosses`, `cefr_level`, `topics`, `origin` and `sources`.
  `cefr_level` is `A1` to `C2` or null, and `topics` is a sorted list that may be empty.
  `glosses` is `{"en": {"lead": ..., "others": [...]}, "es": {...}}`: the lead gloss is the answer, the others are shown beside it.
  `origin` is `ai_generated` when the lemma, the sense or any accepted gloss of the concept is, else `sourced`.
  A sense whose concept has no accepted gloss builds no card.
- `sentences`: each with `id`, `text`, `translations`, `lemma_ids`, `origin` and `word_cards`.
  `word_cards` maps a lemma id to the card the word links to: the card of the lemma's `is_best` sense, else its first.
- `conversations`: each with `id`, `title`, `cefr_level`, `origin` and `turns` (`speaker` and `sentence_id`).
  A conversation is left out when one of its sentences is not accepted.

## The page

- Cards: one card at a time, in either direction (Rapa Nui to English and Spanish, or back; the direction is set in Settings).
  Tapping the card shows the answer and tapping it again hides it; the card is a button for the keyboard and screen readers (`role="button"`, `aria-expanded`), and Enter or Space flips it.
  The answer shows the lead gloss in each language with the other glosses beside it, then the level and topics of the card as small muted text (for example `A1 · numbers`).
  They are on the answer side only, so a topic never gives the prompt away.
  "Show again" and "Knew it" record the answer, and the next card favors cards not yet seen and cards answered "show again".
  The left arrow answers "show again" and the right arrow answers "knew it".
- Conversation: one line at a time, the Rapa Nui first.
  The level of the conversation is shown after its title (for example `Greeting · A1`).
  Tapping a line shows its translation, tapping a word opens its card.
  A card opened from a word shows a "Back to the conversation" link; the browser back button, Escape and the Conversation tab also return there, at the line reached.
  The link goes away once you answer the card or switch to another tab.
- Sources: each source with its license and link, the count of rows carrying the "AI generated" mark, the data license (CC BY-SA 4.0) and the code license (MIT).
  The mark is also shown on the cards and lines it applies to.

- Settings: the theme, the card direction, the gloss languages, the level and topic filters and "Reset my progress", then the version line (the footer text again).
  See the Settings part below.

Progress is stored in `localStorage` under one key, keyed by sense id: how often a card was seen and known, and the last answer.
It lives in the browser only and may be lost; "Reset my progress" in Settings clears it.

## Settings

Cards and Conversation are the tabs at the top; Sources and Settings are the tabs at the bottom of the page, below the card.
Its choices are stored in `localStorage` under `ite-rapa-nui:settings:v1`, apart from the progress key, so resetting progress keeps them.
The controls are native radio buttons and checkboxes with labels.

- Theme: System (the default), Light or Dark.
  The choice sets `data-theme` on `<html>`; System leaves it off, and the CSS follows `prefers-color-scheme` only when `data-theme` is absent.
  `web/style.css` holds the light palette, the dark palette under `:root[data-theme="dark"]`, and the dark palette again inside the media query for System.
  `color-scheme` is set with each palette so form controls match.
  A small inline script in the `<head>` of `web/index.html`, before the stylesheet, sets `data-theme` from the stored value, so the page does not flash the wrong theme.
- Card direction: Rapa Nui to the glosses, or the glosses to Rapa Nui.
  It is kept across reloads.
- Glosses to show: English and Spanish.
  A language switched off disappears from the card answer and from the prompt of the glosses-to-Rapa Nui direction, which then shows the languages left on.
  At least one language stays on: the last checked box is disabled.
  The conversation translations are not affected.
- Levels: a checkbox for each of A1 to C2, all on by default.
  All six are always listed; a level with no cards shows `(0)`.
- Topics: a checkbox for each topic present in the data, sorted, then "No topic" for the cards that have none, all on by default.
  Each label shows the number of cards in it, and a card with two topics counts in both.
  Under the two groups, a line reads "N of M cards match".
- Reset my progress: asks for confirmation, then clears the progress key.
- Version: the same line as the footer, from the same single fetch of `build.json`.

The filters work like this:

- A card matches when its level is selected and it has a selected topic, or it has no topic and "No topic" is selected.
- A card with a null level is a hidden bucket that always matches; no card has one today.
- The drill picks only matching cards.
  With none, the card area says "No cards match your filters." with a button that opens Settings, and the card does not flip and the answer buttons and keys do nothing.
- Changing a filter picks a new card when the one on screen no longer matches.
- A card opened from a word of the conversation ignores the filters, since the user asked for that card; the next card after answering it does not.
- The settings store what is switched off: `excludedLevels` and `excludedTopics` in the settings key.
  The "No topic" entry is the empty string `""` in `excludedTopics`.
  A level or topic the data does not have is dropped on load, and a missing or non-list field means nothing is off.
  A level or topic the data gains later therefore starts on, also in a browser that already saved its filters.
  The first version of the filters stored `levels` and `topics` (what was on); those fields are ignored, so such a browser starts with everything on.

A stored value that cannot be parsed, or holds an unknown theme, direction, language, level or topic, falls back to the default of that field, so an old or damaged value never breaks the page.
The colors are checked against WCAG AA: 4.5:1 for text pairs and 3:1 for the accent borders, in both palettes.

Rapa Nui text is marked `lang="rap"`.
The font stack is `system-ui`, Noto Sans, then the platform defaults; check that the glottal stop `ʻ`, `ŋ` and the macron vowels render on a new device.

## Tests

`tests/web/test_page.py` serves `web/` on a free local port and drives the page in headless Chromium through Playwright, as part of `make check`.
It covers loading a card, flipping it, every way back from a card opened in the conversation, the footer version, the settings (theme, direction, languages, reset and bad stored values) and the level and topic filters.
Playwright is pinned in the `test` dependency group, and its browser build comes from the shared cache in `~/.cache/ms-playwright`.
After changing the pin, run `uv run playwright install chromium` to fetch the build the new version needs.
