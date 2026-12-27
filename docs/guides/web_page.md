# Web page

The site in `web/` is static: plain HTML, CSS and JavaScript, with no framework, no dependency, no CDN and no build step for the page itself.
It holds two pages, which share one data file, `web/data/lexicon.json`, built from the `data/*.jsonl` tables:

- the lesson page, `web/index.html`, the landing: a path of short lessons for a visitor, in English or Spanish;
- the word drill, `web/words/`, the flashcards over every card, working but not linked from the landing.

Both use `web/icon.svg` as the tab icon: the red reimiro of the Rapa Nui flag on a white square.
It is the Wikimedia Commons file "Flag of Rapa Nui, Chile.svg" (public domain), cropped to the reimiro, its red set to `#e3342f` as on the flags flown on the island, and its numbers rounded to one decimal (5 KB).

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

This serves `web/` at `http://localhost:8000`: the lessons at `/`, the drill at `/words/`.
The pages fetch their data, so they do not work when an `index.html` is opened from disk.

## Version

The footer shows the version and the deploy, as `v0.5.0 · abc1234`.
The version is `pyproject.toml`'s, which `make build` writes into the JSON as `app_version`; a test fails when the committed JSON carries an older one.
Bump the minor for each feature that changes the page and the patch for a fix, then run `make build`.
The commit comes from `build.json`, which only the Pages deploy writes (never committed) and the page fetches past the cache; a local copy shows `local`.
GitHub Pages caches files for about ten minutes, so after a push the commit in the footer is how to tell whether a reload got the new page.

## Deploy

`.github/workflows/pages.yml` publishes `web/` as it is to GitHub Pages on every push to `main`, at `https://pitrified.github.io/ite-rapa-nui/`.
There is no build step in the deploy: the committed `web/data/lexicon.json` is served, and the CI workflow fails when it differs from a fresh build (see [ci.md](ci.md)).
Every path in the pages is relative, so it works under the `/ite-rapa-nui/` subpath.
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
- `lessons`: each with `id`, `number` (the path order), `kind` (`lesson` or `review`), `title` (`en` and `es`), `emoji`, `items` (card and sentence ids, in teaching order), `exchange` (a conversation id or null), `covers` (the lessons a review draws on) and `origin`.
- Cards also carry `respelling` (the AI-written pronunciation hint) and `emoji`; sentences carry `respelling`.

## The lesson page

The landing is the path of lessons; a tap on one starts a run of it.
Its code is ES modules in `web/js/`, loaded by `<script type="module" src="js/main.js">`:

| Module | What it does |
| ------ | ------------ |
| `main.js` | Loads the settings, the strings and the data, wires the views, routes by the URL hash. |
| `i18n.js` | The strings: `loadLanguage`, `t`, `plural`, `applyStrings`. |
| `data.js` | Loads `data/lexicon.json`, indexes it by id, `meaning(item, lang)`, the replies of each line. |
| `progress.js` | The lesson progress in `localStorage`. |
| `settings.js` | The settings in `localStorage`, `LANGUAGES` (code, flag, own name), `applyTheme`. |
| `language-picker.js` | The header language picker: fills its options from `LANGUAGES`, saves the choice and reports it. |
| `settings-view.js` | The Settings controls (theme, reset), kept in step with the stored settings. |
| `path.js` | The path view, and the label and title of a lesson. |
| `questions.js` | Builds the practice queue of a lesson or review, with the wrong choices. |
| `exercises.js` | The five exercise types, one function each. |
| `player.js` | One run: meet, practice, exchange, end, and `redrawRun` for a language change. |
| `present.js` | The AI marks, the respelling and the notes on ʻ and ŋ. |
| `about.js` | The sources in About and the footer version line. |
| `dom.js` | `el`, `rap`, `byId`, `shuffled`. |

### Routes

`#/` is the path, `#/lesson/<id>` a run of that lesson, `#/settings` and `#/about` the two other views.
Each view is a `<section>` of `index.html`; the router shows one.
Since the views are hash routes, the browser back button moves between them; an unknown lesson id shows the path.
Opening a lesson route starts a new run, so leaving a run part way drops it.

### The path

The lessons and reviews in `number` order, each a link with its emoji, its label and its title.
The label counts lessons only ("Lesson 3"); a review reads "Review", with "Lessons 1 to 4" in place of its title, which would repeat the label.
A lesson done shows "Done"; the first entry not done shows "Next".
Nothing is locked.

### A run

- Meet: each item of the lesson in turn, with its emoji, the Rapa Nui (`lang="rap"`), the respelling, the meaning and a note on ʻ or ŋ when the word has one.
- Practice: the queue from `questions.js`, shuffled.
  A wrong answer marks the right one and puts the question at the end of the queue, once; the score counts first tries only.
- Exchange: the lesson's closing conversation, one line per tap, each with its respelling and translation, as chat bubbles (the first speaker's on the left, the other's on the right).
  Each new line scrolls into view.
  Lessons without an exchange skip it.
- End: the score, saved to progress when the part is entered, with "Back to the path" and "Next lesson".

A review has no meet and no exchange.

A language change in the middle of a run redraws the screen in place through `redrawRun()` in `player.js`, called from `onLanguage` in `main.js`: same part, same step, with the label, title, meanings and buttons in the new language.
The run keeps the answer of the question on screen (`run.answered`, cleared when the run moves on).
A redrawn answered question comes back locked, with the right choice marked, its feedback and the Continue button, and any answer to it is ignored, so the score is not counted twice.
A question not yet answered is redrawn fresh, so the choices are shuffled again and a half-built order or match is lost.
The record of the run is written when the end part is entered, not when it is drawn, so a redraw of the end screen does not record again.

### The questions

A lesson asks, from its items:

- per card, a pick-the-meaning (the Rapa Nui, four meanings) and a pick-the-Rapa-Nui (the meaning, four Rapa Nui choices);
- per sentence, a pick-the-meaning, and a put-in-order when it has two words or more (the words split on spaces, so punctuation stays on its word);
- one match-pairs (four cards and their meanings) when it has four cards or more;
- per line of its exchange after the first, a pick-the-reply (the line before, three choices).

That makes 11 to 17 questions a lesson; lesson 1 asks 13.
A review builds the same questions from all the lessons it covers, shuffles them and asks 16.

The wrong choices are of the same kind as the answer (a card for a card, a sentence for a sentence).
They come from the lesson itself (its items and exchange lines) first, then from earlier lessons, then from later ones, which lesson 1 needs to have enough.
No choice shares its Rapa Nui text or its meaning with the answer or with another choice, so the two cards of ʻiorana (hello, goodbye) never stand as each other's wrong choice.
A pick-the-reply never offers a line that follows the prompt in another conversation.

Each exercise in `exercises.js` has the shape `(question, ui) -> void`: it renders into `ui.root` and calls `ui.answer(isRight)` once.
For the tests, the right choice carries `data-right="true"`, the two tiles of a pair the same `data-pair`, and an order tile its place in the sentence as `data-order`.

### Pronunciation and the AI mark

A card or sentence whose `origin` is `ai_generated` shows a small "AI" badge ("IA" in Spanish).
Every respelling is AI-written and carries the badge too, except in an exchange bubble: there an AI line has one badge, by the speaker label, that covers the line and its respelling, and a sourced line keeps the respelling's badge only.
The respelling is for English readers only: in Spanish the page shows the word as written, with the notes on ʻ and ŋ.

### The look

`web/style.css` holds one palette of CSS variables per theme (sand and basalt: a sand background and a deep teal accent in light, basalt grey and a light sea blue in dark), with the AI badge in its own amber and the right and wrong colors unchanged in meaning.
Every text pair is at WCAG AA: 4.5:1 for text, 3:1 for the borders.
Check the pairs again when a color changes.
System fonts only, no web font.
Rapa Nui text is set one step larger than the meaning and the translation, which stay at the body size.

On a lesson, `main.js` sets `data-view="lesson"` on `<body>`: the tagline hides and the header shrinks so the stage starts higher.
On every view the language picker sits at the right of the title, on the header's top line (`.header-top`), with the tagline and the nav below.
The picker is a native `<select>` styled as the buttons are (2 px accent border, 0.5 rem radius, 2.75 rem high).
The feedback line and the next, continue and finish button sit in an action bar fixed to the bottom of the viewport, with room left under the content; the bar is hidden when there is no button.
A thin `<progress>` bar under the title shows "question n of N" for the practice part, and grows its N when a wrong answer queues a question again.
The longest exchange (four lines) fits a 390x844 phone screen without scrolling.

### Strings

Every visible string of the lesson page is in `web/i18n/en.json` and `web/i18n/es.json`, flat `{key: string}` maps.
`{name}` in a string is a placeholder; a counted string has `key.one` and `key.other` forms, picked by `Intl.PluralRules` (`plural(key, n, values)`, with `n` also a placeholder).
In `index.html` an element carries its key as `data-i18n` (its text) or `data-i18n-aria` (its `aria-label`), and `applyStrings()` fills them; the code calls `t(key, values)` and builds no string itself.
A key missing in Spanish falls back to English, then to the key, with a console warning.

To add a string: add the key to both files, then use it as `data-i18n` in `index.html` or with `t()` in the code.
To add a language: add `web/i18n/<code>.json` and one entry `{code, flag, name}` to `LANGUAGES` in `web/js/settings.js`, with `name` in the language itself; the picker, the stored setting and the browser default all read that list.
The meanings come from the glosses in `data/`, so the data needs glosses in that language too (English and Spanish only today).

### Storage

- `ite-rapa-nui:lessons:v1`: the progress, `{lessonId: {done: true, best: <right answers>, total: <questions>}}`, the best run kept.
  An unreadable value, or an entry of the wrong shape, is dropped.
- `ite-rapa-nui:lessons-settings:v1`: `{language: "en" | "es", theme: "system" | "light" | "dark"}`.
  The language defaults to `es` when the browser language starts with `es`, else `en`; it is also the language of the meanings.
  An unknown value falls back to the default of its field.

Both keys are apart from the drill's, so the two pages keep their own progress and settings.
The language is chosen in the header picker, on every view, and stored there.
Settings has the theme (as the drill's: `data-theme` on `<html>`, set before the first paint by an inline script in the `<head>`) and "Reset my progress", which asks first.

### About

What the page is, a line saying the meanings follow the interface language, what the AI mark means, a note on pronunciation, the sources and their licenses from the data, the data and code licenses.
The footer shows the version line, as the drill does.

## The word drill

The drill is `web/words/index.html`, `app.js` and `style.css`; it loads `../data/lexicon.json` and `../build.json`.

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

### Drill settings

Cards and Conversation are the tabs at the top; Sources and Settings are the tabs at the bottom of the page, below the card.
Its choices are stored in `localStorage` under `ite-rapa-nui:settings:v1`, apart from the progress key, so resetting progress keeps them.
The controls are native radio buttons and checkboxes with labels.

- Theme: System (the default), Light or Dark.
  The choice sets `data-theme` on `<html>`; System leaves it off, and the CSS follows `prefers-color-scheme` only when `data-theme` is absent.
  `web/words/style.css` holds the light palette, the dark palette under `:root[data-theme="dark"]`, and the dark palette again inside the media query for System.
  `color-scheme` is set with each palette so form controls match.
  A small inline script in the `<head>` of `web/words/index.html`, before the stylesheet, sets `data-theme` from the stored value, so the page does not flash the wrong theme.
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

The page tests serve `web/` on a free local port and drive it in headless Chromium through Playwright, as part of `make check`; the server and browser fixtures are in `tests/web/conftest.py`.

- `tests/web/test_lessons_page.py`: the path order and labels, the queue size of lesson 1, a full run of lesson 1 (full score, done after a reload), a wrong answer coming back at the end, all five exercise types, a review, the hash routes, the language picker (on every view, its options from the list, Spanish: strings, meanings, no respelling, kept after a reload, picked from the browser language; a change mid-meet and on an answered question keeps the step, the feedback and the score, and the end screen records once), the theme, reset, broken stored progress, the footer and About, and no console error in a lesson and a review in both languages.
- `tests/web/test_words_page.py`: the drill, at `words/`.

Playwright is pinned in the `test` dependency group, and its browser build comes from the shared cache in `~/.cache/ms-playwright`.
After changing the pin, run `uv run playwright install chromium` to fetch the build the new version needs.
