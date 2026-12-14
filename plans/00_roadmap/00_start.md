---
status: draft
priority: 0
description: |
  Roadmap for ʻite, a public repo to learn very basic Rapa Nui.
  A hand-curated JSONL dataset (words, sentences, short conversations) built with high quality agents,
  a small uv Python tool that checks and builds it, and a static web page with interactive drills.
comment: |
  This folder holds ideas and decisions; the work itself is spun off into numbered folders from 01 on.
---

# ʻite roadmap

## The idea

Learn some very basic Rapa Nui, with something a little more interactive than a word list.
ʻite is Rapa Nui for "to know, to recognize, to see"; the repo slug drops the glottal stop: `ite-rapa-nui`.

The repo is public.
It starts as a static web page and may grow into something not static later.

## Context

`lang-tools` (the Portuguese-focused lexicon behind `lang-tutor` and `acerta-word-drills`) is a broad inspiration, not a format to copy.
What carries over is the idea, not the code:

- meanings as concepts, word forms as lemmas, and senses linking the two;
- curated rows in JSONL that record where they came from (status, model, batch);
- a concept id that can point at an Open Multilingual Wordnet (OMW) synset, so the data could be joined with `lang-tools` later.

What does not carry over:
ISO 639-1 codes (Rapa Nui has only the 639-3 code `rap`),
building the lexicon from OMW (OMW has no Rapa Nui, as far as is known),
CEFR levels, the false-friend and cognate machinery, and diacritic drills.

The model goes beyond glosses and senses: it also holds longer sentences and short conversations.
The data model is ours to extend.

## Decisions so far

- Own repo, public, `ite-rapa-nui`, package `ite_rapa_nui`, created from `python-project-template`.
- First version: JSONL data in the repo, a uv Python tool that validates it and builds one JSON, a static HTML/JS site.
- Content is curated by hand with Opus, high quality agents, from cited sources.
  The agents run in the Claude Code harness; the repo's code makes no LLM calls (Q8).
- One standard spelling: glottal stop ʻ (U+02BB), macrons, and ŋ for ng; each source's spelling is kept as a variant (Q5, Q11).
- Glosses in English and Spanish (Q6).
- The FastAPI webapp from the template stays, without the Google login, for when the site stops being static (Q8).
- Language data is CC BY-SA 4.0 (needed if Wiktionary content is used), in `LICENSE-DATA`; the code is MIT, in `LICENSE` (Q9).
- AI-generated content is allowed and marked as AI generated, until a source or a speaker confirms it.

## Sources found so far

From a web search on 2026-12-14.
Checked on the same day by [`02_source_survey`](../02_source_survey/04.1_summary.md), which supersedes this table: it adds IDS, Spanish Wiktionary and Thompson 1891, and records the gaps.
A public repo builds its content from the openly licensed sources, with attribution;
the others serve only to cross-check.

| Source | Holds | License |
| ------ | ----- | ------- |
| [Wiktionary, Category:Rapa Nui lemmas](https://en.wiktionary.org/wiki/Category:Rapa_Nui_lemmas) | 366 lemmas, English glosses; maybe 135 with IPA (search snippet, not seen) | CC BY-SA |
| [ABVD Rapanui wordlist](https://abvd.clld.org/austronesian/language.php?id=264) (from POLLEX 2000, Biggs and Clark) | basic word list; size not seen, Swadesh-style is a guess | CC BY 4.0 |
| [ASJP Rapa Nui](https://asjp.clld.org/languages/RAPA_NUI) (from Fuentes 1960) | about 40 items is a guess; ASJP transcription, not standard spelling | CC BY 4.0 |
| [Chilean school material, curriculumnacional.cl](https://www.curriculumnacional.cl/614/articles-314621_recurso_pdf.pdf) (example PDF, fetch timed out) | 1st to 3rd básico; small lists with Spanish glosses, "vocabuláminas" picture cards | not checked; Creative Commons is a guess |
| [Pollex-Online, Kieviet](https://pollex.eva.mpg.de/source/141/); also [Weber & Weber 1995](https://pollex.eva.mpg.de/source/220/) and [Churchill 1912](https://pollex.eva.mpg.de/source/92/) | comparative Polynesian entries | not checked |
| [easterisland.travel "Learn" page](https://easterisland.travel/easter-island-facts-and-info/rapa-nui-language/learn) | about 43 phrases, pronouns, tense forms, maybe audio; spells the glottal stop as a straight apostrophe, with macrons and ŋ | none stated, cross-check only |
| [The Ulu Tree glossary](http://www.theulutree.com/lang_ref/rapanuilang.htm) | about 60 entries, English glosses, cultural notes; author says they are not an expert | none stated, cross-check only |
| [Omniglot phrases](https://omniglot.com/language/phrases/rapanui.htm) | phrases; fetch got a 403, not seen | not checked |
| [Forvo](https://forvo.com/languages/rap/) | pronunciation recordings; fetch got a 403, not seen | not checked; a lead for audio |
| [Verbix](https://docs.verbix.com/Languages/RapaNui) | about 100 verbs | all rights reserved, do not copy |
| [kohaumotu.org "complete dictionary"](http://kohaumotu.org/Rongorongo/Dictionary/dictionary_complete.html) | unknown; maybe the ~300 word site remembered | unknown; certificate expired, open in a browser and count the entries |

Not reached: the Wikitravel phrasebook (403) and the Easter Island Foundation glossary, islandheritage.org/vg/vg22.html (host not found).
Print dictionaries (Englert, Fuentes, Du Feu) were not found online.

## Data model ideas

Each layer is a JSONL file; every row carries provenance.

- **Source**: id, title, URL, license, what it was used for.
- **Concept**: a meaning; optional OMW synset id; English and Spanish glosses.
  Concepts with no OMW synset (moai, ahu, umu, tangata manu) are added by hand, as `lang-tools` does for modal verbs.
- **Word** (lemma): the Rapa Nui form in one standard orthography, part of speech, variants, notes.
- **Sense**: a word linked to a concept, with the sources that attest it.
- **Sentence**: Rapa Nui text, translation, the words it uses (so a drill can point back to the vocabulary).
- **Conversation**: an ordered list of turns, each a sentence with a speaker.
- **Provenance on every row**: `sourced` (with source ids) or `ai_generated`, plus model and batch, and a review status.
- **Audio** (later): a file and its source, per word or sentence, only where the license allows.

## Site ideas

Static HTML/JS reading the built JSON, served from GitHub Pages.

- Browse: the word list, with gloss, sources and the AI-generated mark.
- Flashcards: Rapa Nui to English and back.
- Pair matching: tap a word and its meaning.
- Sentence reconstruction: tap the pieces of a sentence in order, as `convo_craft` does.
- Conversations: step through a short dialogue, reconstructing each turn.
- Progress kept in the browser only (it can be lost; nothing important lives there).
- Later: listen-and-pick with audio; a backend if the site stops being static.

## Candidate feature folders

To be spun off from this roadmap; order to be assessed.

- Data model and checker: the JSONL schemas as pydantic models, a `make check` that validates the data.
- Orthography: the standard spelling (ʻ and macrons, Q5) as code, and how source variants map to it.
- Source survey: open each source by hand, confirm content and license, find the ~300 word site.
  Spun off as [`02_source_survey`](../02_source_survey/00_start.md).
- Thin slice (Q7 c): a tiny model, about 20 words and one drill end to end.
  Spun off as [`03_thin_slice`](../03_thin_slice/00_start.md).
- Seed vocabulary: the first few hundred words from the openly licensed sources, curated by agents.
  The survey ranks English Wiktionary first, IDS second (to confirm forms and fill gaps), Spanish Wiktionary for Spanish glosses.
  Spun off as [`07_vocabulary_pass`](../07_vocabulary_pass/00_start.md), after [`05_page_polish`](../05_page_polish/00_start.md) and [`06_topics_cefr`](../06_topics_cefr/00_start.md).
- Sentences and conversations: sourced where possible, AI generated and marked otherwise.
- Build and static site: the JSON build, the drills, GitHub Pages deploy.
  The GitHub Pages deploy, with CI and the repo going public, is spun off as [`04_publish_github`](../04_publish_github/00_start.md).
- Template cleanup: remove the Render config, the LLM extras and the Google login; keep the FastAPI webapp (Q8).
  Spun off as [`01_template_cleanup`](../01_template_cleanup/00_start.md).

## Open questions

- Q1: Repo name.
  - ANS: `ite-rapa-nui`, after ʻite "to know, recognize, see".
- Q2: License of the language data.
  - ANS: CC BY-SA 4.0 for the language side.
- Q3: Are model-written sentences allowed?
  - ANS: yes, marked as AI generated.
- Q4: Stack of the first version.
  - ANS: JSONL, uv Python, static site.
- Q5: Which orthography is the standard one? Sources differ: the glottal stop as ʻ (U+02BB) or a straight apostrophe, macrons or none, ng or ŋ.
  - a. ʻ (U+02BB) and macrons, as the Academia de la Lengua Rapa Nui and recent school material appear to use (to confirm).
  - b. Keep each source's spelling and normalize only for matching.
  - Recommended: a, with source spellings kept as variants, because a learner needs one consistent form.
  - ANS: a.
- Q6: Gloss languages.
  - a. English only.
  - b. English and Spanish (Chile's school material and many sources are in Spanish).
  - Recommended: b, because Spanish sources are a large share of what exists, and the glosses cost little.
  - ANS: b.
- Q7: Which folder comes first?
  - a. Data model and checker, then seed vocabulary, then the site.
  - b. Source survey first, since the data model depends on what the sources hold.
  - c. A thin slice: a tiny model, 20 words, and one drill end to end, then widen each layer.
  - Recommended: c, because it tests the model against a real drill before hundreds of rows depend on it.
  - ANS: to be assessed in the repo session, when the 01 folder is spun off.
    Then: template cleanup first (01), the source survey second (02, close to b).
- Q8: Template cleanup: the template brings a FastAPI webapp, Render config and LLM extras. Remove them now, or when a folder needs to touch them?
  - a. Now, as the first small folder.
  - b. Leave them until they get in the way.
  - Recommended: a, because a static site does not use them and a smaller repo is easier for agents to read.
  - ANS: keep the FastAPI webapp, without the Google login; remove the Render config and the LLM extras.
    AI-generated content is made through the Claude Code harness (agents in a session), not by LLM calls from the repo's code.
- Q9: The repo has no `LICENSE` file, and neither has `python-project-template`, so "the code keeps the template's license" names nothing. The repo is public, and Q2 picked CC BY-SA 4.0 for the language data.
  - a. MIT for the code, CC BY-SA 4.0 for the data, as two files (`LICENSE` and `data/LICENSE` or wherever the data lands).
  - b. CC BY-SA 4.0 for everything.
  - c. Another code license (Apache-2.0, GPL).
  - Recommended: a, because CC licenses are not meant for software, and MIT puts no extra terms on the code.
  - ANS: a. Both files sit at the repo root (`LICENSE`, `LICENSE-DATA`), since the data folder is not chosen yet; the README says which covers what.
- Q10: The ~300 word site was not found (`02_source_survey/04.1_summary.md`). English Wiktionary's Rapa Nui category, 366 pages, is the closest. Is that the one remembered?
  - a. Yes, or close enough: stop looking.
  - b. No: describe what else you remember (language of the site, layout, audio) and the search goes on.
  - Recommended: a, unless something specific is remembered, because the seed vocabulary does not depend on it.
  - ANS: no, it is not the remembered site, but that does not matter: stop looking.
- Q11: Q5 set ʻ and macrons but not ng or ŋ; the sources use both (IDS and ABVD ŋ, English Wiktionary both, Thompson ng).
  - a. ng, as in most learner and community writing seen.
  - b. ŋ, as in the academic sources.
  - c. Leave it to the orthography folder, which checks the Academia de la Lengua Rapa Nui and current school material first.
  - Recommended: c, because the survey could not read the school material, which is the best evidence for current use.
  - ANS: b, ŋ.
- Q12: Three gaps could be read with other means: the Chilean school material (the site timed out from this box), Forvo and the Wikitravel phrasebook (403 to automated requests).
  - a. Leave them as gaps for now.
  - b. You open them in a browser and report the license.
  - Recommended: a for Forvo and Wikitravel (cross-check value only); b for the Chilean material, since it may hold Spanish glosses and the current spelling.
  - ANS: a: leave all three as gaps, the Chilean material included.
