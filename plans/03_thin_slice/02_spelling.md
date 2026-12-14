---
status: done
---

# Phase 2 - Spelling

## Overview

The standard spelling as code: ʻ (U+02BB) for the glottal stop, macrons for long vowels, ŋ for ng (roadmap Q5, Q11).
Only the mechanical part: mapping marks a source wrote; restoring a glottal stop or macron a source left out stays a curation step, with IDS as the reference.
Context: [`00_start.md`](00_start.md), the "Spellings found" table in `02_source_survey/04.1_summary.md`.

## Goals

1. `to_standard(form) -> str` mapping ꞌ (U+A78C), ' (U+0027), ’ (U+2019), ʔ (U+0294) to ʻ; ng to ŋ; a vowel plus combining macron (U+0304) to the precomposed vowel (NFC).
2. `is_standard(form) -> bool` over the standard alphabet, used by the phase 1 checker on `Word.form`.

## Plan

- Module `src/ite_rapa_nui/lexicon/spelling.py`.
  Not named `normalize`: `Lemma.normalized` keeps lang-tools' meaning (accents stripped, lowercased), see `01.1_langtools_compat.md`.
- Check the ng rule before writing it: confirm from the IDS data that no Rapa Nui form has an n followed by a g that is not ŋ (for example across a morpheme boundary); if one exists, the rule maps only where it is safe and the rest is left to curation.
- The standard alphabet: the vowels a e i o u and ā ē ī ō ū, the consonants h k m n ŋ p r t v, ʻ, plus space and hyphen for multiword and reduplicated forms; capitals for proper nouns.
  Confirm the consonant list against IDS and Wiktionary before fixing it; record what was found.
- Checked in the review (IDS forms of Rapa Nui, 1319, NFC): the letters are a e i o u, ā ē ī ō ū, h k m n ŋ p r t v, ʔ, space and hyphen; no form has "ng" (IDS writes ŋ), and the only n plus velar is "nk" in the loan `parankete` / `prankete` (blanket), which the rule does not touch.
  Rapa Nui has no g of its own, so "ng" to ŋ is safe outside loanwords.
  Four IDS forms carry f, c, z or s, all loans; the slice's `is_standard` rejects those letters, and loanwords get their own rule when the seed-vocabulary folder meets one.
- Tests on the survey samples (`02_source_survey/01.2_samples/`): every Wiktionary and IDS sample form maps to a standard form, or the test lists why not.
- Wire `is_standard` into the `Word` and `Sentence` model checks (a sentence also allows the punctuation it needs: `.,?!`).
- Add the spelling rules to `docs/guides/data_model.md`.

## Out of scope

- Restoring missing glottal stops or macrons.
- ASJP code and Thompson 1891 spelling (cross-check sources, not built from in the slice).

## Done when

- `make check` green; the sample test passes or documents each exception.

## What the implementation found

- API: `to_standard`, `is_standard(text, *, punctuation=False)`, `non_standard_chars`, `require_standard` raising `NonStandardSpellingError`; `Lemma.text` and `Sentence.text` (with `. , ? !`) are checked, variants are not.
- The 52 sampled survey forms all map to standard forms; the main agent ran all 1319 IDS forms: only the four loans (`tafate`, `fata`, `sea`, `ʔava cerveza`) fail, on f, s, c and z, as the review predicted.
- ruff flags ꞌ, ’ and ʔ as confusables; silenced per line in `spelling.py` and per file in the test.
- Tests: 124 to 180.
