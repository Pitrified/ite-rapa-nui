---
status: draft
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

- A path of about ten short lessons (3 to 5 minutes, 4 to 8 items each), grouped into a few steps that split A1 and A2 finer.
- Phrases are learned whole, as chunks: "Ko ... toʻoku ʻiŋoa" is one item, with its words linked, not a grammar lesson; that keeps the particles off the cards.
- Each lesson: meet the items, practise them in tap-only exercises, finish with a two- to four-line exchange that uses them.
- A review lesson after each step mixes what came before.
- Progress per lesson in `localStorage`, as now; no accounts.
- A visual pass: a lesson path that reads at a glance on a phone, larger type, a palette of its own.

### Draft syllabus

A starting point for Q2, to be cut or reordered:

| Step | Lesson | Items (examples) | Ends with the exchange |
| ---- | ------ | ---------------- | ---------------------- |
| A1.1 First words | 1 ʻIorana | hello, goodbye, how are you?, fine, and you? | the greeting we have |
| | 2 Thanks and yes | thank you, yes, no, please, sorry | thanking for something |
| | 3 Who I am | I, you, my name is ..., what is your name?, I come from ... | meeting someone |
| | Review 1 | | |
| A1.2 Out and about | 4 Numbers 1 to 5 | tahi to rima | |
| | 5 Numbers 6 to 10 | ono to hoʻe ʻahuru, how much? | buying something |
| | 6 At the table | eat, drink, water, fish, the food was good, delicious | after a meal |
| | Review 2 | | |
| A2.1 The island | 7 Words you will see | moʻai, ahu, Rapa Nui, Tapati, Makemake, taŋata manu, umu | |
| | 8 Sea and land | sea, land, sun, moon, island, cave, big, small | |
| | 9 People | friend, child, man, woman, mother, father | |
| | 10 Getting around | go, come, where is ...?, here, there | asking the way |
| | Review 3 | | |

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
- The general-knowledge direction (the broad lexicon for learners and speakers keeping the culture) is a parked folder, [`09_culture_keeping`](../09_culture_keeping/00_start.md).
- Links to Rapa Nui culture are a parked folder after this one, [`10_culture_links`](../10_culture_links/00_start.md).
- 09 and 10 were free on every ref (`plans.py branches` lists 00 to 07, on `main` and `origin/main` only).

## Phases

Drafted in [`tracking.md`](tracking.md); the sub-plans are written once the questions below are answered.

## Open questions

- Q1: What happens to the 382-card drill on the page?
  - a. Removed from the page; the code stays in git, marked by a tag (say `lexicon-drill-v0.4.1`); the data and the build stay, since the lessons use them.
  - b. Kept as a secondary "All words" view, reached from Settings.
  - c. Moved to its own page (`web/words/`), linked from the footer.
  - Recommended: a, because "parked, kept in git" reads that way, and one clear path is the point of the change; b or c keeps two products to maintain.
  - ANS: keep the drill working and ready, just unlink it from the main landing; how to serve it is decided later.
- Q2: The draft syllabus above: keep it as the starting point, or change the lessons, their order or the steps?
  Phase 1 turns it into an item-by-item list for you to review before any data is written.
  - NEW_ANS:
- Q3: How finely to split the levels?
  - a. Named steps (A1.1, A1.2, A2.1, ...) on the lessons only; the senses keep their A1 to C2 level.
  - b. A sublevel field on every sense as well.
  - Recommended: a, because the lesson order is the fine grain a visitor follows, and a sense-level field would be a second ranking to keep in step.
  - NEW_ANS:
- Q4: Which exercise types (several allowed)?
  - a. meet; b. pick the meaning; c. pick the Rapa Nui; d. match pairs; e. put a phrase in order; f. pick the reply in an exchange.
  - Recommended: all six; each is a tap, and together they move from recognising to producing.
  - NEW_ANS:
- Q5: Pronunciation, with no licensed audio yet?
  - a. A simple respelling for English and Spanish readers ("ee-oh-RAH-nah"), written from the IPA by an agent and marked as AI generated, plus one short note on the glottal stop.
  - b. IPA only, as now.
  - c. Look for audio first (Wikimedia Commons recordings, or recordings made on the island with consent).
  - Recommended: a now, c as a later folder, because a visitor cannot read IPA and audio needs a source and a license.
  - NEW_ANS:
- Q6: Can you read the lesson phrases with a speaker while you are on the island?
  - a. Yes: phase 1 produces a one-page check sheet (Rapa Nui, English, Spanish, a box for "confirmed" and a note), and confirmed phrases become `sourced` with the speaker as a source (by role, not by name, unless they wish to be named).
  - b. No: the phrases ship marked as AI generated where no open source has them.
  - Recommended: a if you can, because it is the only confirmation of spoken usage available to this repo.
  - NEW_ANS:
- Q7: The language of the page itself (buttons, instructions)?
  - a. English, with the Spanish glosses as now.
  - b. English and Spanish, switched in Settings.
  - Recommended: b, because many visitors come from Chile and the rest of Latin America, and the strings are few; if it grows the scope, a.
  - NEW_ANS:
- Q8: Pictures for the lessons and items?
  - a. An emoji per lesson and per concrete item (🗿 for moʻai, 🐟 fish, 🌊 sea).
  - b. None, type only.
  - c. Drawn SVG illustrations.
  - Recommended: a, because it is cheap, renders everywhere and helps memory; c costs a designer's time.
  - NEW_ANS:
- Q9: The held-back words the lessons need: moʻai or moai, ʻiŋoa or iŋoa, and the particles inside phrases.
  - a. Decide each spelling in phase 1 from the sources (and the speaker, per Q6); the particles appear only inside whole phrases, not as cards.
  - b. Leave them out of the lessons.
  - Recommended: a, because moʻai and "my name is" are among the most useful items for a visitor.
  - NEW_ANS:
