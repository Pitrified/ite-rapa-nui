---
status: done
priority: 0
description: |
  One thin slice end to end: a minimal JSONL data model with a checker, the standard spelling as code,
  about 20 Rapa Nui words curated from the open sources, one four-turn conversation, a JSON build, a flashcard drill and a conversation view on a static page.
  It tests the model against a real drill before hundreds of rows depend on it; later folders widen each layer.
comment: |
  Chosen from the roadmap's Q7 (option c) after the source survey, plans/02_source_survey/04.1_summary.md.
---

# Thin slice

## The idea

Roadmap Q7 recommended a thin slice, and the user chose it once the source survey was done:
a tiny model, about 20 words, and one drill, end to end, then widen each layer.
The point is to find out what the data model gets wrong while it is still cheap to change.

## Inputs

- Roadmap (`00_roadmap/00_start.md`): data model ideas (source, concept, word, sense, sentence, conversation, provenance on every row), site ideas, decisions:
  standard spelling ʻ (U+02BB), macrons and ŋ (Q5, Q11), glosses in English and Spanish (Q6), AI-generated content allowed and marked (Q3), language data CC BY-SA 4.0 (Q2, Q9).
- Source survey (`02_source_survey/04.1_summary.md`): English Wiktionary first (CC BY-SA 4.0, English glosses, POS, some IPA), IDS second to confirm forms (CC BY 4.0, phonemic ʔ, combining macron, ŋ), Spanish Wiktionary for Spanish glosses (85 lemmas, ʻ).
  Wiktionary spells the glottal stop as ꞌ, ' or not at all, and ng as ng or ŋ.
- `lang-tools` as inspiration, not a format to copy: pydantic models per row type (`Lemma`, `Concept`, `Sense`), curated JSONL rows with `status` (proposed / accepted / rejected), `model`, `batch`; every row validated through its model on read.
- `convo_craft` and `acerta-word-drills` show the later drills (sentence reconstruction, pair matching); `acerta-word-drills` is a Flutter app, not a web page, so the static page here starts from nothing.

## Current state

- `data/` is tracked and empty except `.gitkeep`.
- The package has the template's params, config and the login-free webapp; no language code yet.
- `pydantic` is imported by `data_models/basemodel_kwargs.py` and `config/sample_config.py` but is not a declared dependency: it arrives only through the `webapp` extra (`fastapi-tools`).
  The data model needs it in the core dependencies.
- A git-ignored `site/` folder (old MkDocs output) is on disk, so the static page cannot use that name.

## Approach

Four phases, each ending with `make check` green:

1. Data model and checker: pydantic models for the row types the slice needs, a loader for `data/*.jsonl`, cross-row checks (ids unique, references resolve, sources exist), run by `make check` through a test.
2. Spelling: a `normalize` function that maps the source spellings to the standard (ʻ, ŋ; macrons kept, not invented), tested on the survey samples.
3. The 20 words: curated by an agent from English Wiktionary, cross-checked with IDS, Spanish glosses from Spanish Wiktionary or AI generated and marked; written as rows, validated by phase 1.
4. Build and drill: `make build` writes one JSON for the page; a static page under `web/` with flashcards both ways, progress in `localStorage`, and the attribution the licenses need.

## Decisions

- Language code `rap` (ISO 639-3) wherever a language is named.
- The slice holds words and one short conversation of four turns, added at the user's request with the Q1-Q5 answers:
  a greeting and "how are you?", "all is well, and you?", "fine, thanks", "goodbye".
  So the model gets `Sentence` and `Conversation` rows from the start: a sentence has its Rapa Nui text, English and Spanish translations and the ids of the words it uses; a conversation is an ordered list of turns, each a speaker and a sentence id.
  No open source holds dialogues (survey summary), so the conversation is AI generated and marked, using phrases from the sources where they exist (for example a greeting entry on Wiktionary).
- The static page is plain HTML, CSS and JavaScript with no build tool, until a need for one appears.
- Publishing the page (GitHub Pages) is out of scope: the repo has no remote yet.

## Open questions

- Q1: Which row types does the slice model?
  - a. The roadmap's layers: `sources`, `concepts`, `words`, `senses` (a sense links a word to a concept and carries the sources that attest it), each a JSONL file.
  - b. Flat: one `words` file with glosses inline, split into layers later.
  - Recommended: a, because the slice exists to test the layered model, and a homonym like `hā` ("four", "breathe") already needs two senses.
  - ANS: a, as recommended.
- Q2: Provenance on every row, as the roadmap asks. Which fields?
  - a. `origin`: `sourced` (with `source_ids`, and a `ref` such as the page or entry) or `ai_generated` (with `model` and `batch`); `status`: `proposed` / `accepted` / `rejected`, as in `lang-tools`; only `accepted` rows are built.
  - b. The same without `status`: everything written is accepted.
  - Recommended: a, because "AI generated until a source or a speaker confirms it" needs a review state, and `lang-tools` already uses this one.
  - ANS: a, as recommended.
- Q3: Which 20 words?
  - a. An agent picks them from English Wiktionary: a spread of everyday nouns, a few verbs, pronouns, numerals 1-5 and a greeting, each with an IDS match where one exists.
  - b. You give the list.
  - Recommended: a, with the list shown in the sub-plan before rows are written.
  - ANS: a, expanded: the list also covers every word of the slice's conversation (see the decision on the conversation), and the rest is the spread described.
- Q4: Spanish glosses for words Spanish Wiktionary does not cover.
  - a. AI generated, marked `ai_generated`, status `proposed`.
  - b. Left empty in the slice.
  - Recommended: a, because the drill then shows both gloss languages and the slice tests the AI-generated path.
  - ANS: a, as recommended.
- Q5: How does the checker run?
  - a. As a pytest test over `data/`, so `make check` and the pre-commit hook cover it, plus a `make data-check` target that prints a readable report.
  - b. Only as a separate command.
  - Recommended: a, because a broken data row should fail the same gate as broken code.
  - ANS: a, as recommended.
- Q6: Raised by the lang-tools compatibility check (`01.1_langtools_compat.md`). Where does the short learner gloss ("house", "casa") live?
  In lang-tools a card's answer is the lead lemma of the other language on the same concept, and `Concept.definitions` holds a dictionary definition; ite stores no English or Spanish lemmas.
  - a. A `glosses` field on the concept (per language, like `definitions`), added by ite; `definitions` filled only where a definition-style text exists. Joined with lang-tools, `glosses` maps to its lead translations.
  - b. Put the short gloss in `definitions` and accept that it reads differently from lang-tools' definitions.
  - c. Store English and Spanish lemmas and senses too, as lang-tools does, and derive the card answer from them.
  - Recommended: a, because it keeps `definitions` meaning what it means in lang-tools at the cost of one added field, while c doubles the rows of the slice for no learner gain yet.
  - ANS: d, a separate `glosses` table, after the user asked for one so a concept can hold more than one gloss per language.
    A row is `id`, `concept_id`, `language`, `text`, `is_lead`, provenance; the id is `sha1("{concept_id}::{language}::{text}")[:16]`, in the style of lang-tools' sense id; at most one lead per concept and language; the flashcard takes the accepted lead.
    It is closer to lang-tools than a: there a concept has several lemmas per language linked by senses, and `is_lead` picks the card's answer; a gloss row maps to one English or Spanish lemma plus its sense on a join, so c stays reachable without storing full lemmas now.

Raised by the seed proposal of phase 3 ([`03.1_seed_proposal.md`](03.1_seed_proposal.md), structured data in `03.2_seed/`):

- Q7: "thank you" in turn 3 is `māuru-uru`, attested only by one line of English Wiktionary's "thank you" translation table (no entry, no reference); it is a Tahitian loan, and the spelling is unconfirmed.
  - a. Keep it, AI-generated turn marked so, with the doubt noted on the row.
  - b. Drop the thanks: turn 3 becomes `Riva riva.` ("Fine.").
  - c. Hold phase 3 to read Kieviet 2017 (open access, CC BY 4.0) first, adding it as a source.
  - Recommended: a, because the word is the one learners will hear and the conversation is already marked AI generated; c is the right follow-up in the seed-vocabulary folder.
  - ANS: a, keep it; Rapa Nui speakers confirmed the word to the user; the lemma's `ref` records that confirmation.
    Note: reworded by `04_publish_github/00_start.md` Q3 before the repo went public, to leave out where the user was; the decision is unchanged.
- Q8: part of speech sits on the lemma (lang-tools' shape: one lemma per text), so `hā` (four / breathe) and `rima` (five / hand) carry one label for two senses.
  - a. Keep lang-tools' shape: the label of the first sense; the gloss carries the meaning.
  - b. Move part of speech to the sense, diverging from lang-tools.
  - Recommended: a, because lang-tools has the same limit for English (house noun and verb) and the slice's cards show glosses, not labels.
  - ANS: a, part of speech stays on the lemma, as lang-tools; noted in `docs/guides/data_model.md`.
- Q9: reduplication is written with a space in Wiktionary (`riva riva`) and a hyphen in IDS (`riva-riva`); the repo needs one rule for its own text.
  - a. Space, as Wiktionary, the first-ranked source; the hyphen form kept as a variant.
  - b. Hyphen, as IDS.
  - Recommended: a, because Wiktionary is the primary source and the space reads as two words to a learner, which they are.
  - ANS: a (the user had no preference, "note it"): space, hyphen kept as a variant; the convention is written in `docs/guides/data_model.md`.
- Q10: the smaller choices of the proposal: `ʻiorana` also as "goodbye" (Spanish Wiktionary only); turn 2 `ʻe koe?` composed from ʻe + koe; `au` kept with `āu` as a variant; `ia` as a new `manual:pronoun-he-she` concept rather than two senses on lang-tools' "he" and "she"; `oho` (IDS only) for "go" over `haʻere` "walk"; `tikeʻa` for "see"; `hā` "breathe" from Wiktionary although IDS gives `haŋu-haŋu`; the concept picks in the proposal's word table.
  - a. Accept all as proposed.
  - b. Accept, with the exceptions written in the answer.
  - Recommended: a, each doubt stays noted on its row, and every row is `proposed` until the main agent writes it as `accepted` after this answer.
  - ANS: a, all accepted; rows written `accepted`, each doubt kept in the proposal side-doc.
