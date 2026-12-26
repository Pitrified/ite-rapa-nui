# Data model

The Rapa Nui data lives in `data/` as JSONL tables, one row per line.
Each row is validated on read by a pydantic model in `src/ite_rapa_nui/lexicon/`.
A missing file is an empty table.

## Tables

| File | Model | What a row is |
| ---- | ----- | ------------- |
| `sources.jsonl` | `Source` | a dictionary, database or page the data rests on |
| `concepts.jsonl` | `Concept` | a meaning, independent of language |
| `lemmas.jsonl` | `Lemma` | a Rapa Nui word in its standard spelling |
| `senses.jsonl` | `Sense` | the link from a lemma to a concept |
| `glosses.jsonl` | `Gloss` | a short English or Spanish answer for a concept, such as `house` or `casa` |
| `sentences.jsonl` | `Sentence` | a Rapa Nui sentence with translations and the lemmas it uses |
| `conversations.jsonl` | `Conversation` | an ordered dialogue, each turn a speaker and a sentence |
| `lessons.jsonl` | `Lesson` | a step of the beginner lesson page: a lesson of items, or a review of earlier lessons |

Unknown fields are an error, so a typo in a hand-written row is caught.

## Fields

- `Source`: `id`, `title`, `url`, `license`, `retrieved`, `notes`.
  The id `llm` is reserved.
- `Concept`: `id`, `source_key`, `concepticon_id`, `definitions`, `definition_sources`, `lexfile`, `examples`, `topics`, `emoji`, provenance.
  `emoji` is optional, a picture for the lesson card.
- `Lemma`: `id`, `text`, `language` (always `rap`), `normalized`, `part_of_speech`, `topics` (always empty, see below), `examples` (each `sentence` and `translation`), `variants` (each a `form` and the `source` that spells it so), `ipa`, `respelling`, provenance.
  `normalized` is `text` with accents stripped and lowercased; it is filled when blank.
  The glottal stop (U+02BB) is kept, macrons are stripped.
- `Sense`: `id`, `lemma_id`, `concept_id`, `is_best`, `form_note`, `cefr_level` (`A1` to `C2`), `cefr_is_estimated`, provenance.
- `Gloss`: `id`, `concept_id`, `language` (`en` or `es`), `text`, `is_lead`, provenance.
  The flashcard shows the lead gloss; a concept has at most one lead per language.
- `Sentence`: `id`, `text`, `translations` (`{"en": ..., "es": ...}`), `lemma_ids`, `respelling`, provenance.
- `Conversation`: `id`, `title`, `turns` (each a `speaker` and a `sentence_id`), provenance.
- `Lesson`: `id`, `number`, `kind`, `title` (`{"en": ..., "es": ...}`), `emoji`, `items`, `covers`, `exchange`, provenance.

A lesson points at rows by id and copies nothing:
`items` are sense ids and sentence ids in teaching order, `covers` are lesson ids, `exchange` is a conversation id.
`kind` is `lesson` or `review`.
A `lesson` has items and no `covers`; a `review` has `covers` (the lessons it mixes) and no items.
Both titles are required; the model refuses a blank one.
The lesson id is a readable slug starting `l__`, such as `l__greetings`.
The lessons table may be empty or absent.

`respelling` on a lemma or a sentence is a pronunciation written for English readers, such as `ee-oh-RAH-na`.
It is always written by a model, so the page labels it AI generated whatever the `origin` of the row it sits on.
It is optional and has no check beyond being non-blank; `ipa` is the sourced pronunciation.

`part_of_speech` is one of `noun`, `verb`, `adjective`, `adverb`, `pronoun`, `numeral`, `particle`, `preposition`, `determiner`, `conjunction`, `interjection`, `proper noun`.

## Provenance

Every row except a source carries:

- `origin`: `sourced` or `ai_generated`.
- `sources`: the ids of the sources the row rests on.
- `ref`: where in the source, such as an entry name.
- `model` and `batch`: the generator of an `ai_generated` row.
- `status`: `proposed` (the default), `accepted` or `rejected`; only accepted rows are built into the web page.

A `sourced` row names at least one source and does not carry the tag `llm`.
An `ai_generated` row carries the tag `llm` in `sources` and names a model and a batch.
`llm` is a reserved tag, not a row of `sources.jsonl`.

## Ids

Ids are stored in the rows, and the checker recomputes them.

| Row | Id |
| --- | -- |
| lemma | `sha1("rap::{NFC text}")[:16]` |
| concept | `c__{slug}__{sha1(source_key)[:12]}` |
| sense | `sha1("{lemma_id}::{concept_id}")[:16]` |
| gloss | `sha1("{concept_id}::{language}::{NFC text}")[:16]` |
| sentence | a readable slug starting `s__`, such as `s__iorana` |
| conversation | a readable slug starting `v__`, such as `v__greeting` |
| lesson | a readable slug starting `l__`, such as `l__greetings` |
| source | a short slug, such as `wiktionary-en` |

A concept stores its `source_key` (`ili::i35545`, `manual:moai`) so the checker can verify the hash half of its id.
A concept id taken as given from lang-tools, with no key to recover, leaves `source_key` null and is not hash checked.

The functions are in `ite_rapa_nui.lexicon.ids`.

## Spelling

Lemma and sentence text is in the standard spelling; the checker rejects a row that is not.
The glottal stop is `ʻ` (U+02BB), long vowels are the precomposed `ā ē ī ō ū`, and the velar nasal is `ŋ` (U+014B).
The standard alphabet is `a e i o u ā ē ī ō ū h k m n ŋ p r t v ʻ`, with space and hyphen for multiword and reduplicated forms, and capitals for proper nouns and sentence starts.
A sentence also allows `. , ? !`.
Rapa Nui has no g of its own, and the loan letters f, c, z and s are not standard in the slice.
`Lemma.variants` forms are not checked: they keep the spelling of their source.
Reduplication is written with a space (`riva riva`), as English Wiktionary writes it; IDS's hyphen (`riva-riva`) is kept as a variant.
The choice is a convention of this repo, not a claim about which is correct, and the checker does not enforce it.
A lemma holds one part of speech, as in lang-tools; a homonym such as `hā` (four, breathe) carries the label of its first sense, and its glosses carry the meanings.

`to_standard` maps the marks a source wrote to the standard ones: `ꞌ` (U+A78C), `'`, `’` and `ʔ` to `ʻ`, `ng` to `ŋ`, and a vowel plus combining macron to the precomposed vowel.
It never adds a glottal stop or a macron a source left out, and never strips a letter it does not know; restoring those is a curation step.
`is_standard` tells whether a text uses the standard alphabet only, with `punctuation=True` for sentences.
The functions are in `ite_rapa_nui.lexicon.spelling`.

## Topics and levels

A topic belongs to a meaning, so it sits on the concept; a lemma's topics are derived from its senses' concepts by the build and are never stored on the lemma.
The vocabulary is lang-tools' 26 learner topics (`activities animals art body communication emotions events food materials medical money movement music nature numbers objects people places plants senses shapes society sports thinking time weather`) plus `culture`, ite's own, for the island's history, legends, ceremonies, moai and ahu.
A concept reused from lang-tools takes lang-tools' topics, reviewed; others are set in curation.
A concept may have no topic: topics are a filter, and no topic is better than a meaningless one.
The vocabulary is `ite_rapa_nui.lexicon.topics`.

A sense carries a CEFR level, `A1` to `C2`, with `cefr_is_estimated` true: every level is an estimate on ite's own scale for a Rapa Nui learner, set in curation by this rubric.
lang-tools' levels are for English learners and are not copied.

- A1: numbers one to ten, greetings and thanks, personal pronouns, yes and no, the most common nouns of home, family, food, body and nature, the most common verbs (eat, go, see, come).
- A2: other everyday words: days and time, colors, common animals and plants, places on the island, daily activities, simple adjectives.
- B1: abstract everyday words, feelings, work and fishing, travel, most particles and connectors beyond "and".
- B2: specialised everyday words: tools, crafts, kinship terms beyond the core, weather and sea detail.
- C1: cultural and historical vocabulary: ceremonies, social roles, the moai and ahu, older or rare words.
- C2: the language of legends and ritual: names and words of the creation and astronomical stories, rongorongo, archaic forms.

The build puts the level and the concept's topics on each card, and gives a conversation the highest level of its words (none when a word has no level).

## The built JSON

`make build` checks the data, then writes `web/data/lexicon.json` from the accepted rows: `sources`, `cards`, `sentences`, `conversations` and `lessons`.
A card carries the lemma's `respelling` and the concept's `emoji`, `null` when absent; a sentence carries its `respelling`.
`lessons` is sorted by number, each with `id`, `number`, `kind`, `title`, `emoji`, `items`, `covers`, `exchange` and `origin`.
Lessons point at cards, sentences and conversations by id.
An accepted lesson whose item, covered lesson or exchange was not built (a proposed or rejected row, or a sense with no accepted gloss) raises `LessonNotBuiltError`, a `LexiconBuildError`, and nothing is written:
a lesson with a hole would mislead, so it is an error rather than a warning.
Lessons that are not accepted are not built and are not checked for holes.

## Checks

`make data-check` loads every table, prints the row count per table and the errors, and exits with 1 if there are any.
The same check runs as a test over the real `data/`, so `make check` fails on a broken row.

- Each line must be valid JSON and pass its model; the error names the file, the line and the row id.
- Lemma and sentence text is in the standard spelling.
- Ids are unique in their table.
- The stored lemma, sense, gloss and concept ids match the recomputed ones.
- Every reference resolves: sense to lemma and concept, gloss to concept, sentence to lemmas, conversation turn to sentence, lesson to its items, covers and exchange, and every source id (in `sources` and in lemma variants) to a source row.
- A concept has at most one lead gloss per language, not counting rejected rows.
- Every lesson item is a known sense or sentence, every `covers` id a known lesson and every `exchange` a known conversation.
- A lesson has both an `en` and an `es` title.
- Lesson numbers run 1, 2, 3 with no gap or repeat, rejected lessons not counting; a review covers only lessons with a lower number.

Errors are `DataRowError` (a row wrong on its own) and `DataReferenceError` (a row wrong against others).
Both carry `path`, `line` and `row_id`.

## Adding rows

Curated rows arrive as a batch file and go into `data/` through `scripts/add_rows.py <batch.json>` (`--dry-run` checks and writes nothing).
A batch holds new rows for `concepts`, `lemmas`, `senses`, `glosses`, `sentences`, `conversations` and `lessons`, in that dependency order:

```json
{"batch": "<name>", "rows": {"concepts": [], "lemmas": [], "senses": [], "glosses": [], "sentences": [], "conversations": [], "lessons": []}, "notes": []}
```

Every row is validated through its model.
A row whose id is already in its table is skipped when it is the same row and refused when it differs, so a batch never overwrites earlier rows;
changing an existing row is a separate edit.
New rows are appended; the merged tables pass the data checker in a scratch folder before `data/` is written, so a failing batch changes nothing.
The code is `ite_rapa_nui.lexicon.merge`.

## Compatibility with lang-tools

The `lemmas`, `concepts` and `senses` tables use the table names, field names and id functions of lang-tools, so a row can be read by its models unchanged.
lang-tools ignores fields it does not know, and an export of the accepted rows without the extra fields has its shape.
The id functions are reimplemented here, not imported, and tests pin them to values computed by lang-tools.

Divergences:

- `language` is `rap`, an ISO 639-3 code; Rapa Nui has no ISO 639-1 code.
- Provenance sits on the rows.
  lang-tools keeps it on curated input rows applied by a build; here there is no bulk source to rebuild from, so the rows are the input.
- `part_of_speech` takes more labels than lang-tools' four, because particles and pronouns matter for Rapa Nui.
- `variants`, `ipa` and `respelling` are added to the lemma, so the source spellings behind a standard form are kept and a reader can pronounce it.
- `source_key`, `concepticon_id` and `emoji` are added to the concept; lang-tools hashes the key into the id and keeps no copy.
- `glosses`, `sources`, `sentences`, `conversations` and `lessons` are tables lang-tools does not have.
  In lang-tools a card answer is the lead lemma of another language on the same concept, and example sentences live on the lemma with one translation.
- Frequency, commonness, lookalikes and relations are not modeled: no corpus exists for Rapa Nui.
- CEFR levels and topics use lang-tools' fields and places; the levels are ite's own estimates, and the topic vocabulary adds `culture`.

A concept both projects know has the same id in each, so a join is an id match.
A concept lang-tools lacks takes `manual:<slug>` as its key, the scheme lang-tools uses for its own additions.
