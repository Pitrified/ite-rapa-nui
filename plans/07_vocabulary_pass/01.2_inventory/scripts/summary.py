import os
import json, collections, math, sys
sys.path.insert(0, os.path.join(os.environ["ITE_INVENTORY_DIR"], "scripts"))
from topics import topic
INV = os.environ["ITE_INVENTORY_DIR"]
c = [json.loads(l) for l in open(f"{INV}/candidates.jsonl")]
st = json.load(open(f"{INV}/stats.json"))
log = open(f"{INV}/requests.log").read().splitlines()
W = [x for x in c if x["source"] == "wiktionary-en"]
I = [x for x in c if x["source"] == "ids"]
uw = [x for x in W if not x["exclude"]]
ui = [x for x in I if not x["exclude"]]
u = uw + ui
reasons = ["loan_letters", "only_kohaumotu", "no_definition", "proper_noun", "form_of", "in_data"]
ex = collections.Counter((x["source"], x["exclude"]) for x in c if x["exclude"])
L = []
a = L.append
a("# Vocabulary pass: candidate inventory summary")
a("")
a("Built on 2026-12-14 by `scripts/` in this folder; candidates are in `candidates.jsonl`, raw API responses in `raw/`, every request in `requests.log`.")
a("Sources: English Wiktionary and Spanish Wiktionary (CC BY-SA 4.0, text of the entries), IDS Rapa Nui dictionary by Key, Weber and Weber 2007 (CC BY 4.0, local copy of the lexibank/ids CLDF).")
a(f"Requests made: {len(log)} (2 category listings, {len([l for l in log if 'en.wiktionary' in l and 'revisions' in l])} English page batches, {len([l for l in log if 'es.wiktionary' in l and 'revisions' in l])} Spanish page batches); all returned HTTP 200, spaced at least 11 s per site.")
a("")
a("## Counts")
a("")
a(f"- English Wiktionary `Category:Rapa_Nui_lemmas`: {st['en_members']} members, {st['en_pages']} pages fetched with a Rapa Nui section, {len(st['unreadable_en'])} unreadable.")
a(f"- Spanish Wiktionary `Categoría:RAP:Lemas`: {st['es_members']} members, {st['es_pages']} pages fetched with a `{{{{lengua|rap}}}}` section, {len(st['unreadable_es'])} unreadable.")
a(f"- IDS: {st['ids_forms']} forms for Language_ID 238; core concepts (chapters 1-17): {st['ids_core_concepts']}.")
a(f"- IDS core concepts matched by an English Wiktionary page: {st['ids_matched_concepts']}.")
a(f"- IDS core concepts skipped because every form has non-standard letters: {len(st['ids_nonstd_concepts'])} ({', '.join(p for p, _ in st['ids_nonstd_concepts'])}).")
a(f"- IDS core concepts added as candidates: {len(I)}.")
a(f"- Arithmetic: {st['ids_core_concepts']} = {st['ids_matched_concepts']} + {len(st['ids_nonstd_concepts'])} + {len(I)}: {st['ids_matched_concepts'] + len(st['ids_nonstd_concepts']) + len(I) == st['ids_core_concepts']}.")
a(f"- Candidates: {len(W)} wiktionary-en + {len(I)} ids = {len(c)}.")
a(f"- Unreadable list: English none, Spanish none, so every category member appears in `candidates.jsonl` ({len(W)} of {st['en_members']} English members).")
a("")
a("### Exclusions by reason")
a("")
a("Each candidate carries one reason, the first that applies in this order: no_definition, form_of, proper_noun, loan_letters, only_kohaumotu, in_data; other reasons that also apply are in `notes`.")
a("")
a("| Reason | wiktionary-en | ids | total |")
a("| ------ | ------------- | --- | ----- |")
tw = ti = 0
for r in reasons:
    w, i = ex[("wiktionary-en", r)], ex[("ids", r)]
    tw += w; ti += i
    a(f"| {r} | {w} | {i} | {w + i} |")
a(f"| total excluded | {tw} | {ti} | {tw + ti} |")
a("")
a(f"- Arithmetic: wiktionary-en {len(W)} - {tw} excluded = {len(uw)} usable; ids {len(I)} - {ti} excluded = {len(ui)} usable; total usable {len(u)} (= {len(c)} - {tw + ti}).")
a(f"- Usable English Wiktionary pages with an IDS match: {sum(1 for x in uw if x['ids_matches'])} of {len(uw)} ({sum(1 for x in uw if any(m['match']=='exact' for m in x['ids_matches']))} with at least one exact match, the rest match only after ignoring a glottal stop, a macron, a space or a hyphen).")
a(f"- Usable IDS-only candidates: {len(ui)}; each is its own IDS match by construction.")
a(f"- Usable candidates with a Spanish Wiktionary match: {sum(1 for x in u if x['es_match'])} of {len(u)} ({sum(1 for x in uw if x['es_match'])} English Wiktionary, {sum(1 for x in ui if x['es_match'])} IDS).")
a(f"- Spanish Wiktionary pages matched by any candidate (usable or not): {len({x['es_match']['title'] for x in c if x['es_match']})} of {st['es_members']}.")
a("")
a("How the matches were made: a loose key is `to_standard(form)`, NFD with combining marks (macrons, accents) removed, glottal-stop marks (ʻ ʼ ʔ) removed, spaces and hyphens removed, lowercased.")
a("Two forms match when their keys are equal; the match is tagged `exact` when the `to_standard` forms are also equal, else `loose`.")
a("`in_data` uses the exact `to_standard` form against `text` in `data/lemmas.jsonl`; a loose-only hit is noted in `notes`.")
a("")
a("## Part of speech of the usable English Wiktionary pages")
a("")
pc = collections.Counter(p for x in uw for p in x["pos"])
fc = collections.Counter(x["pos"][0] for x in uw)
a("| POS | pages listing it | pages with it first |")
a("| --- | ---------------- | ------------------- |")
for p, n in pc.most_common():
    a(f"| {p} | {n} | {fc.get(p, 0)} |")
a("")
a(f"- {sum(1 for x in uw if len(x['pos']) > 1)} usable pages list more than one part of speech.")
a(f"- {sum(1 for x in uw if ' ' in x['source_form'].strip())} usable pages are multiword.")
a("- IDS candidates carry no part of speech; their topic comes from the IDS chapter.")
a("")
a("## Topic grouping of the usable candidates")
a("")
a("Rough and keyword based, to size batches, not a curation.")
a("Rules: particles, pronouns, prepositions, determiners, articles, conjunctions, interjections and adverbs go to particles/grammar; numerals to numbers/time; every verb to verbs of motion/action; the rest by keywords on the English gloss, then by the IDS chapter of a match; IDS-only candidates by chapter (1 nature, 2 people/family, 3 and 8 animals/plants, 4 body, 5 food, 6 and 7 house/objects, 9, 10 and 15 verbs, 12 particles/grammar, 13 and 14 numbers/time, 11, 16 and 17 other).")
a("")
tc = collections.Counter((x["source"], topic(x)) for x in u)
topics = ["numbers/time", "body", "nature", "animals/plants", "people/family", "food", "house/objects", "verbs of motion/action", "particles/grammar", "culture", "other"]
a("| Topic | wiktionary-en | ids | total | batches of ~50 |")
a("| ----- | ------------- | --- | ----- | -------------- |")
sw = si = 0
for t in topics:
    w, i = tc[("wiktionary-en", t)], tc[("ids", t)]
    sw += w; si += i
    a(f"| {t} | {w} | {i} | {w + i} | {math.ceil((w + i) / 50)} |")
a(f"| total | {sw} | {si} | {sw + si} | |")
a("")
a(f"- Arithmetic: {sw} + {si} = {sw + si}, equal to the {len(u)} usable candidates: {sw + si == len(u)}.")
oth = [x for x in uw if topic(x) == "other"]
a(f"- The {len(oth)} English Wiktionary pages in other are mostly adjectives and nouns the keywords missed; {sum(1 for x in oth if 'adjective' in x['pos'])} of them are adjectives.")
a(f"- English Wiktionary pages are the better source for learner glosses, so a first pass of about {len(uw)} lemmas ({math.ceil(len(uw) / 50)} batches of ~50) covers them all; the plan's cap of about 300 new lemmas is reached by them alone.")
a("")
a("## Odd cases")
a("")
a("- Every English page has a `==Rapa Nui==` section; every Spanish page has a `== {{lengua|rap}} ==` section.")
a("- `a/languages M to Z` and `i/languages M to Z` are subpages in the category (main namespace), not lemmas; excluded as no_definition together with the letter page `ꞌ` (a letter, not a word).")
a("- `loan_letters` (5): `agi`, `pagaha'a`, `tiga'i` use g, probably a spelling of ŋ (IDS has `paŋahaʔa`, `tiŋaʔi`), so they may be recoverable.")
a("- `lali` and `lau` use l, which is outside the standard alphabet; their notes name the characters.")
a("- Accent-only pages (stress marks, as in `muía`) are kept as usable with a note, since the accent is not a letter; `is_standard` is false for them: " + ", ".join(x['source_form'] for x in uw if not x['is_standard']) + ".")
a("- `only_kohaumotu` (4): " + ", ".join(x['source_form'] for x in W if x['exclude'] == 'only_kohaumotu') + ".")
a("- Pages citing Englert 1978 through Google Books (`hakapei`, `here here`, `hero hero`) are not excluded; their notes say so.")
a("- `form_of` (3): " + ", ".join(x['source_form'] for x in W if x['exclude'] == 'form_of') + "; `roŋoroŋo` has a short-for sense but also a real sense, so it stays usable.")
a("- `proper_noun` (4): " + ", ".join(x['source_form'] for x in W if x['exclude'] == 'proper_noun') + "; the plan keeps a handful of these under culture, to be picked back by the curator.")
a(f"- {sum(1 for x in uw if not x['references'])} usable English pages have no references at all; {sum(1 for x in uw if x['references'])} have at least one.")
a("- Template shapes not parsed specially: `{{lb}}` labels are dropped from glosses, `{{gloss}}`, `{{gl}}`, `{{q}}`, `{{qualifier}}` become a parenthetical, `{{n-g}}`/`{{ng}}`/`{{non-gloss}}` keep their text, `{{l}}`/`{{m}}` keep the shown word, `{{taxlink}}` keeps the species name.")
a("- Any other template in a definition line is dropped.")
a("- IDS lists Rapa Nui loans without a Loan flag; loans were detected only through non-standard letters (4 forms: tafate, ʔava cerveza, sea, fata).")
open(f"{INV}/summary.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
