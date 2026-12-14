"""Build candidates.jsonl from the raw responses, IDS and data/lemmas.jsonl.

Run from the repo root: uv run --no-sync python <this file>
"""
import os

import csv
import glob
import json
import re
import unicodedata
from pathlib import Path

from ite_rapa_nui.lexicon.spelling import is_standard, non_standard_chars, to_standard

INV = Path(os.environ["ITE_INVENTORY_DIR"])
IDS_DIR = Path(os.environ["ITE_IDS_DIR"])
LEMMAS = Path(__file__).resolve().parents[4] / "data" / "lemmas.jsonl"

ACCENTS = set("áéíóúÁÉÍÓÚàèìòùâêîôû")


# ---------- matching keys ----------
def loose_key(form: str) -> str:
    """Key ignoring glottal stop marks, macrons/accents, case, spaces and hyphens."""
    s = unicodedata.normalize("NFD", to_standard(form))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    for mark in "ʻʼʔ‘":
        s = s.replace(mark, "")
    return re.sub(r"[\s\-]", "", s).lower()


# ---------- wikitext cleaning ----------
def strip_templates(text: str, handler) -> str:
    """Replace innermost {{...}} templates repeatedly with handler(name, args)."""
    pat = re.compile(r"\{\{([^{}]*)\}\}")
    while True:
        m = pat.search(text)
        if not m:
            return text
        parts = m.group(1).split("|")
        text = text[: m.start()] + handler(parts[0].strip(), parts[1:]) + text[m.end():]


def pos_args(args):
    return [a for a in args if "=" not in a]


def en_template(name: str, args: list[str]) -> str:
    pa = pos_args(args)
    low = name.lower()
    if low in ("lb", "lbl", "label", "topics", "c", "cln"):
        return ""
    if low in ("gloss", "gl", "qualifier", "q", "qual", "i"):
        inner = ", ".join(a.strip() for a in pa if a.strip())
        return f"({inner})" if inner else ""
    if low in ("n-g", "ng", "non-gloss", "non-gloss definition", "nongloss"):
        return pa[0].strip() if pa else ""
    if low in ("l", "link", "m", "mention", "w", "m-self", "l-self"):
        # {{l|lang|term|alt|gloss}}: shown text is arg 3 if present else arg 2
        if len(pa) >= 3 and pa[2].strip():
            return pa[2].strip()
        return pa[1].strip() if len(pa) >= 2 else ""
    if low in ("taxlink", "taxfmt", "taxon"):
        return pa[0].strip() if pa else ""
    if low == "latn-def":
        return pa[1].strip() if len(pa) > 1 else "letter"
    if re.search(r"\bof$", low) or low == "short for":
        return f"[{name} {pa[1].strip() if len(pa) > 1 else ''}]"
    return ""


def clean_wikitext(s: str, template_handler=en_template) -> str:
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = strip_templates(s, template_handler)
    s = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s).strip(" .")
    return s.strip()


FORM_OF = re.compile(
    r"\{\{\s*(?:[a-z ]+ of|short for|abbreviation of|alt form|alt sp|alter)\s*\|[^{}]*\}\}",
    re.I,
)


# ---------- page loading ----------
def load_pages(prefix: str) -> dict[str, str]:
    out = {}
    for f in sorted(glob.glob(str(INV / f"raw/{prefix}_pages_*.json"))):
        for p in json.load(open(f))["query"]["pages"].values():
            if "revisions" in p:
                out[p["title"]] = p["revisions"][0]["slots"]["main"]["*"]
            else:
                out[p["title"]] = None
    return out


def en_section(text: str):
    m = re.search(r"^==Rapa Nui==\n(.*?)(?=^==[^=]|\Z)", text, re.S | re.M)
    return m.group(1) if m else None


def es_section(text: str):
    m = re.search(r"^== \{\{lengua\|rap\}\} ==\n(.*?)(?=^== [^=]|\Z)", text, re.S | re.M)
    return m.group(1) if m else None


NON_POS = {
    "etymology", "pronunciation", "references", "further reading", "derived terms",
    "synonyms", "usage notes", "see also", "alternative forms", "descendants",
    "related terms", "antonyms", "translations", "quotations", "anagrams",
    "coordinate terms", "hypernyms", "hyponyms", "holonyms", "meronyms", "notes",
    "usage notes", "compounds", "collocations", "statistics", "gallery",
}


def parse_en(title: str, sec: str) -> dict:
    pos, defs, refs, notes = [], [], [], []
    form_of_targets = []
    cur_hdr = None
    in_refs = False
    alt_forms = []
    for line in sec.splitlines():
        h = re.match(r"^(={3,})\s*(.*?)\s*\1\s*$", line)
        if h:
            cur_hdr = re.sub(r"\s+\d+$", "", h.group(2)).strip()  # "Etymology 1"
            low = cur_hdr.lower()
            in_refs = low in ("references", "further reading")
            if low not in NON_POS and not low.startswith("etymology"):
                if low not in pos:
                    pos.append(low)
            continue
        if re.match(r"^#(?![*:#])", line):
            if cur_hdr and cur_hdr.lower() in NON_POS:
                continue
            defs.append(line[1:].strip())
        elif in_refs and line.strip():
            if re.match(r"^\{\{(C|reflist|Cx)[|}]", line.strip()) or line.strip().lower() == "{{reflist}}":
                continue
            refs.append(line.strip())
        elif cur_hdr and cur_hdr.lower() == "alternative forms" and line.strip().startswith("*"):
            alt_forms.append(clean_wikitext(line.lstrip("* ")) or line.strip())
    # inline refs
    for m in re.finditer(r"<ref[^>]*>(.*?)</ref>", sec, re.S):
        refs.append("<ref> " + m.group(1).strip())
    glosses, only_form_of = [], bool(defs)
    for d in defs:
        fo = FORM_OF.search(d)
        if fo:
            parts = fo.group(0).strip("{}").split("|")
            form_of_targets.append("|".join(parts[:3]))
        no_fo = FORM_OF.sub("", d)
        rest = clean_wikitext(no_fo)
        if not fo:
            only_form_of = False
        g = clean_wikitext(d)
        if g:
            glosses.append(g)
    return {
        "pos": pos,
        "glosses": glosses,
        "refs": refs,
        "defs_raw": defs,
        "only_form_of": only_form_of and bool(defs),
        "form_of_targets": form_of_targets,
        "alt_forms": alt_forms,
    }


def parse_es(sec: str) -> list[str]:
    out = []
    for line in sec.splitlines():
        m = re.match(r"^;\d*\s*(?:\{\{csem[^{}]*\}\})?\s*:\s*(.*)$", line)
        if not m:
            continue

        def h(name, args):
            pa = pos_args(args)
            low = name.lower()
            if low in ("plm", "ucf") and pa:
                return pa[0].strip()
            if low == "l" and len(pa) >= 2:
                return pa[1].strip()
            return ""

        g = clean_wikitext(m.group(1), h)
        if g:
            out.append(g)
    return out


# ---------- IDS ----------
def load_ids():
    params = {r["ID"]: r for r in csv.DictReader(open(IDS_DIR / "parameters.csv"))}
    forms = [
        r
        for r in csv.DictReader(open(IDS_DIR / "forms.csv"))
        if r["Language_ID"] == "238"
    ]
    return params, forms


def ref_kind(ref: str) -> str:
    low = ref.lower()
    if "kohaumotu.org" in low:
        return "kohaumotu"
    return "other"


def main():
    en_pages = load_pages("en")
    es_pages = load_pages("es")
    en_members = json.load(open(INV / "en_members.json"))
    es_members = json.load(open(INV / "es_members.json"))
    params, ids_forms = load_ids()

    in_data = {json.loads(l)["text"] for l in open(LEMMAS) if l.strip()}
    in_data_loose = {loose_key(t): t for t in in_data}

    # Spanish index
    es_idx = {}
    es_unreadable = []
    for t in es_members:
        txt = es_pages.get(t)
        sec = es_section(txt) if txt else None
        if sec is None:
            es_unreadable.append(t)
            continue
        es_idx.setdefault(loose_key(t), []).append(
            {"title": t, "std": to_standard(t), "glosses": parse_es(sec)}
        )

    # IDS index (standard forms only; track skipped)
    ids_idx = {}
    ids_loan_skipped = []
    for r in ids_forms:
        std = to_standard(r["Form"])
        if not is_standard(std):
            ids_loan_skipped.append((r["Parameter_ID"], r["Form"]))
        ids_idx.setdefault(loose_key(r["Form"]), []).append(
            {
                "parameter_id": r["Parameter_ID"],
                "name": params[r["Parameter_ID"]]["Name"],
                "form": r["Form"],
                "std": std,
            }
        )

    cands, unreadable_en = [], []
    en_keys = set()
    for t in en_members:
        txt = en_pages.get(t)
        sec = en_section(txt) if txt else None
        if sec is None:
            unreadable_en.append(t)
            continue
        std = to_standard(t)
        en_keys.add(loose_key(t))
        p = parse_en(t, sec)
        bad = non_standard_chars(std)
        notes = []
        # references
        refs = p["refs"]
        only_koha = bool(refs) and all(ref_kind(r) == "kohaumotu" for r in refs)
        if any("Englert" in r and ref_kind(r) != "kohaumotu" for r in refs):
            notes.append("cites Englert 1978 via Google Books, not the kohaumotu copy")
        # IDS matches
        ids_m = []
        key = loose_key(t)
        for e in ids_idx.get(key, []):
            exact = e["std"] == std
            ids_m.append(
                {
                    "parameter_id": e["parameter_id"],
                    "name": e["name"],
                    "form": e["form"],
                    "match": "exact" if exact else "loose",
                }
            )
        # Spanish match
        es_m = None
        if key in es_idx:
            e = es_idx[key][0]
            es_m = {
                "title": e["title"],
                "glosses": [g for x in es_idx[key] for g in x["glosses"]],
                "match": "exact" if e["std"] == std else "loose",
            }
        proper = "proper noun" in p["pos"] or std[:1].isupper()
        is_std = is_standard(std)
        reasons = []
        if (
            not p["glosses"]
            or "/languages" in t
            or p["pos"] == ["letter"]
        ) and not p["only_form_of"]:
            reasons.append("no_definition")
        if p["only_form_of"]:
            reasons.append("form_of")
        if proper:
            reasons.append("proper_noun")
        accent_only = False
        if not is_std:
            if set(bad) <= ACCENTS:
                accent_only = True
                notes.append(f"accent marks outside the standard alphabet: {bad}; stress marks, not letters; curator decides")
            else:
                reasons.append("loan_letters")
                notes.append(f"non-standard characters: {bad}")
                if set(bad) == {"g"}:
                    alt = std.replace("g", "ŋ")
                    hit = ids_idx.get(loose_key(alt), [])
                    note = "g may be a spelling of ŋ, not a loan"
                    if hit:
                        note += "; IDS has " + ", ".join(h["form"] for h in hit)
                    notes.append(note)
        if only_koha:
            reasons.append("only_kohaumotu")
        in_d = std in in_data
        if in_d:
            reasons.append("in_data")
        elif key in in_data_loose:
            notes.append(f"loose match to existing lemma {in_data_loose[key]!r}")
        if p["form_of_targets"]:
            notes.append("form of: " + "; ".join(p["form_of_targets"]))
        p["alt_forms"] = [a for a in p["alt_forms"] if a]
        if p["alt_forms"]:
            notes.append("alternative forms: " + "; ".join(p["alt_forms"]))
        if len(reasons) > 1:
            notes.append("all exclusion reasons: " + ", ".join(reasons))
        if t in ("a/languages M to Z", "i/languages M to Z"):
            notes.append("subpage of a letter entry, not a lemma")
        if p["pos"] == ["letter"]:
            notes.append("a letter of the alphabet, not a word")
        if " " in t.strip():
            notes.append("multiword")
        cands.append(
            {
                "source": "wiktionary-en",
                "source_form": t,
                "standard_form": std,
                "is_standard": is_std,
                "pos": p["pos"],
                "en_glosses": p["glosses"],
                "references": refs,
                "only_kohaumotu": only_koha,
                "ids_matches": ids_m,
                "es_match": es_m,
                "in_data": in_d,
                "proper_noun": proper,
                "exclude": reasons[0] if reasons else None,
                "notes": "; ".join(notes),
            }
        )

    # IDS-only candidates, chapters 1-17
    by_param: dict[str, list] = {}
    for r in ids_forms:
        by_param.setdefault(r["Parameter_ID"], []).append(r)
    ids_core_concepts = 0
    ids_matched_concepts = 0
    ids_nonstd_concepts = []
    for pid, rows in by_param.items():
        chap = int(pid.split("-")[0])
        if chap > 17:
            continue
        ids_core_concepts += 1
        if any(loose_key(r["Form"]) in en_keys for r in rows):
            ids_matched_concepts += 1
            continue
        stds = [(r["Form"], to_standard(r["Form"])) for r in rows]
        ok = [(f, s) for f, s in stds if is_standard(s)]
        if not ok:
            ids_nonstd_concepts.append((pid, [f for f, _ in stds]))
            continue
        form, std = ok[0]
        key = loose_key(form)
        es_m = None
        if key in es_idx:
            e = es_idx[key][0]
            es_m = {
                "title": e["title"],
                "glosses": [g for x in es_idx[key] for g in x["glosses"]],
                "match": "exact" if e["std"] == std else "loose",
            }
        notes = []
        if len(rows) > 1:
            notes.append("other IDS forms for this concept: " + ", ".join(r["Form"] for r in rows if r["Form"] != form))
        if " " in std:
            notes.append("multiword")
        in_d = std in in_data
        if not in_d and key in in_data_loose:
            notes.append(f"loose match to existing lemma {in_data_loose[key]!r}")
        cands.append(
            {
                "source": "ids",
                "source_form": form,
                "standard_form": std,
                "is_standard": True,
                "pos": [],
                "en_glosses": [params[pid]["Name"]],
                "references": [f"IDS 238-{pid}"],
                "only_kohaumotu": False,
                "ids_matches": [
                    {"parameter_id": pid, "name": params[pid]["Name"], "form": form, "match": "exact"}
                ],
                "es_match": es_m,
                "in_data": in_d,
                "proper_noun": False,
                "exclude": "in_data" if in_d else None,
                "notes": "; ".join(notes),
            }
        )

    with open(INV / "candidates.jsonl", "w") as f:
        for c in cands:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    stats = {
        "en_members": len(en_members),
        "es_members": len(es_members),
        "en_pages": sum(1 for t in en_members if en_pages.get(t)),
        "es_pages": sum(1 for t in es_members if es_pages.get(t)),
        "unreadable_en": unreadable_en,
        "unreadable_es": es_unreadable,
        "ids_forms": len(ids_forms),
        "ids_core_concepts": ids_core_concepts,
        "ids_matched_concepts": ids_matched_concepts,
        "ids_nonstd_concepts": ids_nonstd_concepts,
        "ids_nonstd_forms_all": ids_loan_skipped,
    }
    json.dump(stats, open(INV / "stats.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in stats.items()}))


main()
