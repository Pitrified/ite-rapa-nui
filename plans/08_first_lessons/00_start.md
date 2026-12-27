---
status: planned
priority: 1
description: |
  The page becomes a short path of first lessons for a visitor's few days on the island: greetings, thanks, numbers, food, the words seen everywhere.
  A1 and A2 broken into small ordered lessons with simple, tap-only exercises and a nicer look; the 382-card drill stays working, unlinked from the landing.
comment: |
  Asked by the user on 2026-12-26, after 07: "think broadly in what is actually useful in such a language, so small".
---

# First lessons

## Idea

In the user's words, condensed:
a language this small is useful in two ways, tourists learning the minimal phrases and natives keeping their culture.
The two split.
The general-knowledge side (the broad lexicon of 07) could go somewhere in a different direction; it is not ours now, kept in git but parked.
We develop the entry levels: break A1 and A2 down further and curate a precise set of lessons, leaning on the topics we have but free to mix them.
Easy conversation snippets are good, but a tourist can only be expected to manage little more than "hi / how are you / thanks / the food was good" and an easy exchange after a few days.
So: pare the content down, make it very easy, interactive and nice to look at.
Links to Rapa Nui culture are a bonus, parked, after this.

## Current state

- The page is one drill over 382 cards, in no order but "unseen first", with level and topic filters in Settings.
- A1 holds 77 cards: pronouns and question words 16, body 13, people 14, numbers 10, nature 7, communication 5 (ʻiorana hello and goodbye, ʻēē yes, kī say, māuru-uru thank you), food 4, movement 3, and a few more.
- Phrases: 4 sentences and 1 conversation ("Greeting": ʻIorana! Pe hē koe? / Riva riva, ʻe koe? / Riva riva, māuru-uru. / ʻIorana!).
- No audio; IPA on about half the cards.
- Words a visitor needs that are held back as `proposed` in 07 (`07_vocabulary_pass/03.3_held_back.md`): moʻai (spelling), ʻiŋoa "name" (spelling), the particles e, ka, ko.

## Who it is for

A visitor with a few days on the island, on a phone, a few minutes at a time, in English or Spanish.
The goal is a handful of phrases said with confidence, the words seen on every sign and tour (moai, ahu, Rapa Nui, Tapati), numbers to ten, and the pleasure of a greeting answered.
Not the goal: grammar, a large vocabulary, typing Rapa Nui.

## Proposed shape

- A path of about ten short lessons (3 to 5 minutes, 4 to 8 items each), named plainly Lesson 1, Lesson 2, and so on (Q3).
  The order follows what a visitor needs first, not the CEFR level: a harder word comes early when it is useful, and the senses keep their A1 to C2 level only as data.
- Phrases are learned whole, as chunks: "Ko ... toʻoku ʻiŋoa" is one item, with its words linked, not a grammar lesson; that keeps the particles off the cards.
- Each lesson: meet the items, practise them in tap-only exercises, finish with a two- to four-line exchange that uses them.
- A review lesson every few lessons mixes what came before (placement in Q11).
- Progress per lesson in `localStorage`, as now; no accounts.
- A visual pass: a lesson path that reads at a glance on a phone, larger type, a palette of its own.

### Draft syllabus

The starting point, reordered per Q2: one, two, three come early as the numbers needed to order something, and four to ten are a later lesson.
Phase 1 turns it into an item-by-item list for review.

| Lesson | Items (examples) | Ends with the exchange |
| ------ | ---------------- | ---------------------- |
| 1 ʻIorana | hello, goodbye, how are you?, fine, and you? | the greeting we have |
| 2 Thanks and yes | thank you, yes, no, please, sorry | thanking for something |
| 3 One, two, three | tahi, rua, toru, "two, please", how much? | ordering something |
| 4 At the table | eat, drink, water, fish, the food was good, delicious | after a meal |
| Review | lessons 1 to 4 | |
| 5 Who I am | I, you, my name is ..., what is your name?, I come from ... | meeting someone |
| 6 Words you will see | moʻai, ahu, Rapa Nui, Tapati, Makemake, taŋata manu, umu | |
| 7 Sea and land | sea, land, sun, moon, island, cave, big, small | |
| Review | lessons 5 to 7 | |
| 8 Numbers four to ten | hā to hoʻe ʻahuru | counting something |
| 9 People | friend, child, man, woman, mother, father | |
| 10 Getting around | go, come, where is ...?, here, there | asking the way |
| Review | lessons 8 to 10 | |

"How much?" is taught to be asked; the answer, a price in thousands of pesos, is not expected in Rapa Nui.

### Exercise types

All by tap, since a phone keyboard has no ʻ or ŋ:
meet (the item, its meaning, a pronunciation hint), pick the meaning, pick the Rapa Nui, match pairs, put a phrase's words in order, pick the reply to a line of the exchange.

### Sources for the phrases

- Openly licensed: the Italian Wikivoyage phrasebook ([it.wikivoyage.org/wiki/Rapanui](https://it.wikivoyage.org/wiki/Rapanui), CC BY-SA, not yet read), Wiktionary usage examples, the 07 rows.
- Cross-check only, no open license: [Omniglot phrases](https://omniglot.com/language/phrases/rapanui.htm), [easterisland.travel "Learn"](https://easterisland.travel/easter-island-facts-and-info/rapa-nui-language/learn).
- AI-written phrases are allowed and marked, as for the rest of the data; a phrase stays marked until a source or a speaker confirms it.
- The user is on the island: a short check sheet of the lesson phrases, to read with a speaker, would confirm more than any source here.

## Decisions so far

- The lessons draw on the data of 07; nothing there is deleted.
- The 382-card drill stays working and ready, but the landing no longer links to it (Q1); where and how it is served is decided later, not in this folder.
- Lessons are numbered, not grouped into CEFR steps; the lesson order is the only fine grain (Q2, Q3).
- One, two, three are in lesson 3, to order something; four to ten are lesson 8 (Q2).
- All six tap-only exercise types (Q4).
- A respelling as the pronunciation hint, AI-written and marked, plus one note on the glottal stop; audio is a later folder (Q5).
- The user reads the lesson phrases with a speaker on the island; phase 1 writes the check sheet (Q6).
- The whole page interface swaps between English and Spanish in Settings (Q7), with no dependency: one strings file per language, `data-i18n` keys on the elements, `Intl.PluralRules` for counts (Q10).
  Kept clean: one small module owns the lookup and the swap, every visible string goes through it, and no string is built inline in the rendering code.
- Reviews come after lessons 4, 7 and 10, shown in the path like a lesson (Q11).
- The drill moves to `web/words/`, unchanged but for its paths; the lessons take `web/` (Q13).
- In the lessons the interface language also picks the meaning language: one setting; the drill keeps its own (Q14).
- 0.5.0 ships when the look is done, before the speaker check; the confirmations follow as 0.5.x (Q15).
- The respelling is for English readers; Spanish readers get the word as written plus the note on ʻ and ŋ (Q12).
- An emoji per lesson and per concrete item (Q8).
- moʻai and ʻiŋoa are decided in phase 1 from the sources and the speaker; the particles appear only inside whole phrases (Q9).
- The general-knowledge direction (the broad lexicon for learners and speakers keeping the culture) is a parked folder, [`09_culture_keeping`](../09_culture_keeping/00_start.md).
- Links to Rapa Nui culture are a parked folder after this one, [`10_culture_links`](../10_culture_links/00_start.md).
- 09 and 10 were free on every ref (`plans.py branches` lists 00 to 07, on `main` and `origin/main` only).

## Phases

In [`tracking.md`](tracking.md): six phases, sub-plans 01 to 06.

## Open questions

- Q1: What happens to the 382-card drill on the page?
  - a. Removed from the page; the code stays in git, marked by a tag (say `lexicon-drill-v0.4.1`); the data and the build stay, since the lessons use them.
  - b. Kept as a secondary "All words" view, reached from Settings.
  - c. Moved to its own page (`web/words/`), linked from the footer.
  - Recommended: a, because "parked, kept in git" reads that way, and one clear path is the point of the change; b or c keeps two products to maintain.
  - ANS: keep the drill working and ready, just unlink it from the main landing; how to serve it is decided later.
- Q2: The draft syllabus above: keep it as the starting point, or change the lessons, their order or the steps?
  Phase 1 turns it into an item-by-item list for you to review before any data is written.
  - ANS: move the numbers around: one, two, three stay as the basic start, to order something; the other seven are a later, harder step, not with them.
- Q3: How finely to split the levels?
  - a. Named steps (A1.1, A1.2, A2.1, ...) on the lessons only; the senses keep their A1 to C2 level.
  - b. A sublevel field on every sense as well.
  - Recommended: a, because the lesson order is the fine grain a visitor follows, and a sense-level field would be a second ranking to keep in step.
  - ANS: neither as written: call them Lesson 1, Lesson 2, and so on; the A1/A2 split is not prescriptive for the lessons, and a harder word can come earlier when it is useful.
- Q4: Which exercise types (several allowed)?
  - a. meet; b. pick the meaning; c. pick the Rapa Nui; d. match pairs; e. put a phrase in order; f. pick the reply in an exchange.
  - Recommended: all six; each is a tap, and together they move from recognising to producing.
  - ANS: as recommended, all six.
- Q5: Pronunciation, with no licensed audio yet?
  - a. A simple respelling for English and Spanish readers ("ee-oh-RAH-nah"), written from the IPA by an agent and marked as AI generated, plus one short note on the glottal stop.
  - b. IPA only, as now.
  - c. Look for audio first (Wikimedia Commons recordings, or recordings made on the island with consent).
  - Recommended: a now, c as a later folder, because a visitor cannot read IPA and audio needs a source and a license.
  - ANS: as recommended, a now and audio later (for which readers, Q12).
- Q6: Can you read the lesson phrases with a speaker while you are on the island?
  - a. Yes: phase 1 produces a one-page check sheet (Rapa Nui, English, Spanish, a box for "confirmed" and a note), and confirmed phrases become `sourced` with the speaker as a source (by role, not by name, unless they wish to be named).
  - b. No: the phrases ship marked as AI generated where no open source has them.
  - Recommended: a if you can, because it is the only confirmation of spoken usage available to this repo.
  - ANS: as recommended, a.
- Q7: The language of the page itself (buttons, instructions)?
  - a. English, with the Spanish glosses as now.
  - b. English and Spanish, switched in Settings.
  - Recommended: b, because many visitors come from Chile and the rest of Latin America, and the strings are few; if it grows the scope, a.
  - ANS: b; the whole page interface swaps neatly from English to Spanish; use a dependency for it if a custom swapper would be reinventing the wheel (assessed in Q10).
- Q8: Pictures for the lessons and items?
  - a. An emoji per lesson and per concrete item (🗿 for moʻai, 🐟 fish, 🌊 sea).
  - b. None, type only.
  - c. Drawn SVG illustrations.
  - Recommended: a, because it is cheap, renders everywhere and helps memory; c costs a designer's time.
  - ANS: as recommended, a.
- Q9: The held-back words the lessons need: moʻai or moai, ʻiŋoa or iŋoa, and the particles inside phrases.
  - a. Decide each spelling in phase 1 from the sources (and the speaker, per Q6); the particles appear only inside whole phrases, not as cards.
  - b. Leave them out of the lessons.
  - Recommended: a, because moʻai and "my name is" are among the most useful items for a visitor.
  - ANS: as recommended, a.

Raised while folding in Q1 to Q9:

- Q10: How to swap the interface language (Q7)?
  The page has no build step and no npm: three static files, one fetch of `data/lexicon.json`, about 25 strings in `index.html` and a few more in `app.js` (the about text, the empty and error messages).
  - a. A strings file per language (`web/i18n/en.json`, `es.json`), `data-i18n` keys on the elements, and the browser's own `Intl.PluralRules` for the two or three counts; about 30 lines of code.
  - b. i18next, vendored as one file (about 40 KB minified) beside `app.js`, with the same strings files.
  - c. i18next from a CDN.
  - Recommended: a, because what i18next adds (namespaces, lazy loading, fallback chains, backends, ICU messages) has no case here, and the platform already does plurals and number formats; b if the strings grow interpolation and plural rules a dictionary cannot carry. c adds an outside request to a page that has none today.
  - ANS: a, no dependency, kept clean: no spaghetti.
- Q11: Where do the reviews go, now that there are no steps?
  - a. A review after lessons 4, 7 and 10, as in the draft, shown in the path like a lesson.
  - b. No fixed reviews: each lesson opens with two or three items from earlier ones, picked by what was missed.
  - c. Both.
  - Recommended: a, because it is simple to build and to see in the path; b can come later from the same progress data.
  - ANS: a.
- Q12: The respelling (Q5): for which readers?
  Rapa Nui spelling reads almost as Spanish does (vowels, r, no silent letters); the glottal stop ʻ and ŋ ("ng" as in "singer") are the two things a Spanish reader needs told.
  - a. One respelling for English readers only; Spanish readers get the word as written plus the note on ʻ and ŋ.
  - b. A respelling for each language.
  - Recommended: a, because a Spanish respelling would mostly repeat the word, and one set halves what the speaker check and the marking cover.
  - ANS: a.
- Q13: Where the drill lives once unlinked (Q1), so it keeps working.
  Today `web/index.html`, `app.js` and `style.css` are the drill, and the page tests drive them.
  - a. Move them to `web/words/` (loading `../data/lexicon.json`), unchanged but for the path; the lessons get new files at `web/`; the drill tests follow the move and keep passing.
  - b. Keep one page with a hidden route (`#words`) into the drill.
  - Recommended: a, because the two stay independent and the drill is reachable by its URL, which leaves "how to serve it" open as Q1 asks; b ties the lesson code to the drill's.
  - ANS: a.
- Q14: The meaning language in the lessons, now that the interface has one (Q7).
  The drill has a "Glosses" setting with English and Spanish checkboxes, both allowed at once.
  - a. The interface language picks the meaning language too; one setting.
  - b. Keep the two settings apart (an English interface showing Spanish meanings, or both).
  - Recommended: a, because a visitor wants one language, and one setting is easier on a phone; the drill keeps its own setting.
  - ANS: a.

Raised while writing the sub-plans:

- Q15: Release 0.5.0 before or after the speaker check?
  The check depends on when you can sit with a speaker; phases 1 to 4 do not.
  - a. Release when phase 4 is done, with the unconfirmed phrases marked AI generated as now; fold the confirmations in later as 0.5.x.
  - b. Hold the release until the check is folded in.
  - Recommended: a, because the page is useful to visitors before the check, and the AI mark already tells them what is unconfirmed.
  - ANS: a: release first, then check.

Raised while planning phase 7, the language picker the user asked for on 2026-12-27 before sending the site to a speaker:

- Q16: Which flag for each language?
  A flag stands for a country; the language name sits beside it in every option, so the flag is a quick cue rather than the label.
  - a. 🇬🇧 English, 🇪🇸 Español: the flags most sites use for the two languages.
  - b. 🇬🇧 English, 🇨🇱 Español: Chile, since Rapa Nui is part of Chile and most Spanish-speaking visitors come from there.
  - c. 🇺🇸 English, 🇨🇱 Español.
  - Recommended: a, because it is what readers expect from a language menu; b is a reasonable local choice if you prefer it.
  - ANS: as recommended, a.
- Q17: The language radio buttons in the Settings view, once the header has the picker.
  - a. Remove them: the header picker is the one control; the hint "the meanings are shown in this language too" moves to the About view.
  - b. Keep them beside the picker, two controls for one setting kept in step.
  - Recommended: a, because two controls for one setting is more code and more to test for nothing a visitor needs.
  - ANS: as recommended, a.
- Q18: The drill at `web/words/` has an English-only interface and its own gloss-language setting.
  - a. Leave it out: it is unlinked, and a picker there would need its interface translated first.
  - b. Add the picker there too, changing only its gloss languages.
  - Recommended: a, because "every page" a visitor can reach is the lesson page, and the drill's serving is still open (Q1).
  - ANS: as recommended, a.
