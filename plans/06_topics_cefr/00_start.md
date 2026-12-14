---
status: in progress
priority: 1
description: |
  Topics and CEFR levels back in the model, as lang-tools has them: topics on the concept, a CEFR level on the sense, marked estimated.
  The levels are an arbitrary, AI-assigned learner scale for Rapa Nui; the page filters cards by topic and level.
depends_on: [05_page_polish]
comment: |
  Asked by the user on 2026-12-14: "completely arbitrary decision on your part on how to set the cefr. Like one two three are A1, a complex astronomical legend is C2."
---

# Topics and CEFR levels

## Idea

The thin slice left out frequency, CEFR and topic tagging (`docs/guides/data_model.md`, compatibility with lang-tools).
The user wants topics and CEFR levels back, with the levels set by the main agent on its own scale.

## Current state

- `Concept.topics` exists (lang-tools' field) and is empty on every row; `Lemma.topics` exists and is empty.
- `Sense` has no CEFR field. lang-tools' `Sense` has `cefr_level` (`"A1"` ... `"C2"`, or null) and `cefr_is_estimated` (bool).
- lang-tools' topic vocabulary (`data/curated/topics.json`, read only): 26 topics, `activities animals art body communication emotions events food materials medical money movement music nature numbers objects people places plants senses shapes society sports thinking time weather`.
  Its store tags 22 of ite's reused concepts with some of these (house: `objects`, fish: `animals`, hello: `communication`; eat: none).
- lang-tools' CEFR levels are for English (fish B1, hello B1): not a Rapa Nui learner's scale.

## Decisions

Taken by the main agent, as the user asked; each is reversible.

- Field names and places as lang-tools: `topics` on `Concept`, `cefr_level` and `cefr_is_estimated` on `Sense`; a lemma's topics are derived from its senses' concepts by the build, not stored twice (lang-tools does the same), so `Lemma.topics` stays empty.
- Topic vocabulary: lang-tools' 26 topics plus one of ite's own, `culture` (the island's history, legends, ceremonies, moai and ahu), which lang-tools has no place for.
  The vocabulary is a constant in the code, checked by the data checker; `culture` is a divergence listed in the compatibility section.
- Topics: copied from lang-tools' concept where it has one, then reviewed; set by the agent elsewhere. A concept may have no topic: topics are a filter, no topic beats a meaningless one (lang-tools' rule).
- CEFR: every sense gets a level from ite's rubric, `cefr_is_estimated: true`; lang-tools' English levels are not copied.
  The rubric (in `docs/guides/data_model.md`):
  - A1: numbers one to ten, greetings and thanks, personal pronouns, yes and no, the most common nouns of home, family, food, body and nature, the most common verbs (eat, go, see, come).
  - A2: other everyday words: days and time, colors, common animals and plants, places on the island, daily activities, simple adjectives.
  - B1: abstract everyday words, feelings, work and fishing, travel, most particles and connectors beyond "and".
  - B2: specialised everyday words: tools, crafts, kinship terms beyond the core, weather and sea detail.
  - C1: cultural and historical vocabulary: ceremonies, social roles, the moai and ahu, older or rare words.
  - C2: the language of legends and ritual: names and words of the creation and astronomical stories, rongorongo, archaic forms.
- Conversations get a `cefr_level` too, the highest level of the words they use, computed by the build (not stored).
- The page: Settings adds a level filter (checkboxes A1 ... C2) and a topic filter; the drill takes only the matching cards and says how many match; the card shows its level and topics.

## Out of scope

- Frequency (no Rapa Nui corpus); lookalikes and relations.
