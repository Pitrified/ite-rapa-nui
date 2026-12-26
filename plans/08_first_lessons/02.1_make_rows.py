"""Write the phase 2 rows: the new-row batch and the in-place edits.

Side file of phase 2 of 08_first_lessons, run once from the repo root:

    uv run python plans/08_first_lessons/02.1_make_rows.py

It writes ``02.1_batch.json`` (new rows, merged with ``scripts/add_rows.py``)
and ``02.2_edits.json`` (changes to existing rows, applied by ``02.2_edit_rows.py``).
Ids come from ``ite_rapa_nui.lexicon.ids``, so they match the checker.
The content is ``01.1_syllabus.md``.
"""

import json
from pathlib import Path

from ite_rapa_nui.lexicon.ids import concept_id
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import sense_id

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BATCH = "08_first_lessons/02"
MODEL = "claude-opus-5-5"
AI = {"origin": "ai_generated", "sources": ["llm"], "model": MODEL, "batch": BATCH}


def sourced(ref: str) -> dict:
    """Provenance of a row taken from IDS."""
    return {"origin": "sourced", "sources": ["ids"], "ref": ref, "model": None, "batch": None}


def ai(ref: str) -> dict:
    """Provenance of a row written by the model."""
    return {**AI, "ref": ref}


def read(table: str) -> list[dict]:
    """Read a data table."""
    with (ROOT / "data" / f"{table}.jsonl").open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


LEMMAS = {row["text"]: row["id"] for row in read("lemmas")}
SENSES = {row["id"]: row for row in read("senses")}


def lem(text: str) -> str:
    """Return the id of a lemma, existing or new."""
    return LEMMAS.get(text) or lemma_id(text, "rap")


# New lemmas: text, part of speech, provenance, variants.
NEW_LEMMAS = [
    ("ʻina", "interjection", sourced("IDS 238-17-560 'no, negative': ʔina"), [("ʔina", "ids")]),
    ("e hia", "adverb", sourced("IDS 238-17-620 'how many?', 17-630 'how much?': e hia"), [("e hia", "ids")]),
    ("ʻi hē", "adverb", sourced("IDS 238-17-660 'where?': ʔi hē"), [("ʔi hē", "ids")]),
    ("ʻana", "noun", sourced("IDS 238-1-280 'cave': ʔana"), [("ʔana", "ids")]),
    ("moai", "noun", sourced("IDS 238-9-830 'statue': moai (Englert moai)"), [("moai", "ids")]),
    ("umu", "noun", ai("IDS 238-5-250 'oven' gives rona, with Englert's umu in its comment; umu is the earth oven of the curanto"), []),
    ("toʻoku", "determiner", ai("possessive 'my' (o-class), the model's form; no source read; on the speaker check sheet"), []),
    ("toʻou", "determiner", ai("possessive 'your' (o-class), the model's form; no source read; on the speaker check sheet"), []),
]

# New concepts: slug, topics, provenance, en glosses (lead first), es glosses (lead first), lemma, level.
NEW_CONCEPTS = [
    ("no-answer", ["communication"], sourced("IDS 17-560 'no, negative'"), ["no"], ["no"], "ʻina", "A1"),
    ("how-much", ["numbers"], sourced("IDS 17-620 'how many?', 17-630 'how much?'"), ["how much", "how many"], ["cuánto", "cuántos"], "e hia", "A1"),
    ("where", ["places"], sourced("IDS 17-660 'where?'"), ["where"], ["dónde"], "ʻi hē", "A1"),
    ("cave", ["nature"], sourced("IDS 1-280 'cave'"), ["cave"], ["cueva"], "ʻana", "A2"),
    ("food", ["food"], sourced("IDS 5-120 'food': kai"), ["food"], ["comida"], "kai", "A1"),
    ("earth-oven", ["food", "culture"], ai("the Polynesian earth oven, umu"), ["earth oven"], ["horno de tierra", "curanto"], "umu", "A2"),
]

STATUE_CONCEPT = "c__statue__e2a85b3a8f54"

# New sentences: id, text, en, es, lemma texts, respelling.
NEW_SENTENCES = [
    ("s__riva_riva", "Riva riva.", "Fine.", "Bien.", ["riva"], "REE-vah REE-vah."),
    ("s__rua_mauru_uru", "Rua, māuru-uru.", "Two, thanks.", "Dos, gracias.", ["rua", "māuru-uru"], "ROO-ah, MAH-oo-roo OO-roo."),
    ("s__e_hia", "E hia?", "How much is it?", "¿Cuánto es?", ["e hia"], "eh HEE-ah?"),
    ("s__iorana_rua_mauru_uru", "ʻIorana! Rua, māuru-uru.", "Hello! Two, thanks.", "¡Hola! Dos, gracias.", ["ʻiorana", "rua", "māuru-uru"], "’ee-oh-RAH-nah! ROO-ah, MAH-oo-roo OO-roo."),
    ("s__ee", "ʻĒē.", "Yes.", "Sí.", ["ʻēē"], "’eh-EH."),
    ("s__pe_he_te_kai", "Pe hē te kai?", "How is the food?", "¿Qué tal la comida?", ["pe hē", "te", "kai"], "peh-HEH teh KAI?"),
    ("s__riva_riva_te_kai", "Riva riva te kai!", "The food is good!", "¡La comida está rica!", ["riva", "te", "kai"], "REE-vah REE-vah teh KAI!"),
    ("s__mauru_uru", "Māuru-uru!", "Thanks!", "¡Gracias!", ["māuru-uru"], "MAH-oo-roo OO-roo!"),
    ("s__ko_ai_toou_ingoa", "Ko ai toʻou ʻiŋoa?", "What is your name?", "¿Cómo te llamas?", ["ko", "ai", "toʻou", "ʻiŋoa"], "koh AI toh-’OH-oo ’ee-NGOH-ah?"),
    ("s__iorana_ko_ai_toou_ingoa", "ʻIorana! Ko ai toʻou ʻiŋoa?", "Hi! What is your name?", "¡Hola! ¿Cómo te llamas?", ["ʻiorana", "ko", "ai", "toʻou", "ʻiŋoa"], "’ee-oh-RAH-nah! koh AI toh-’OH-oo ’ee-NGOH-ah?"),
    ("s__ko_mia_tooku_ingoa", "Ko Mia toʻoku ʻiŋoa.", "My name is Mia.", "Me llamo Mia.", ["ko", "toʻoku", "ʻiŋoa"], "koh MEE-ah toh-’OH-koo ’ee-NGOH-ah."),
    ("s__ko_mia_tooku_ingoa_e_koe", "Ko Mia toʻoku ʻiŋoa. ʻE koe?", "My name is Mia. And you?", "Me llamo Mia. ¿Y tú?", ["ko", "toʻoku", "ʻiŋoa", "ʻe", "koe"], "koh MEE-ah toh-’OH-koo ’ee-NGOH-ah. ’eh KOH-eh?"),
    ("s__ko_hotu_tooku_ingoa", "Ko Hotu toʻoku ʻiŋoa.", "My name is Hotu.", "Me llamo Hotu.", ["ko", "toʻoku", "ʻiŋoa"], "koh HOH-too toh-’OH-koo ’ee-NGOH-ah."),
    ("s__e_hia_moai", "E hia moai?", "How many moai?", "¿Cuántos moáis?", ["e hia", "moai"], "eh HEE-ah moh-AI?"),
    ("s__hitu", "Hitu.", "Seven.", "Siete.", ["hitu"], "HEE-too."),
    ("s__i_he_te_vai", "ʻI hē te vai?", "Where is the water?", "¿Dónde está el agua?", ["ʻi hē", "te", "vai"], "’ee-HEH teh VAI?"),
    ("s__inei", "Inei.", "Here.", "Aquí.", ["inei"], "ee-NEH-ee."),
]

# Respellings of existing sentences.
SENTENCE_RESPELLINGS = {
    "s__iorana_pe_he_koe": "’ee-oh-RAH-nah! peh-HEH KOH-eh?",
    "s__riva_riva_e_koe": "REE-vah REE-vah, ’eh KOH-eh?",
    "s__riva_riva_mauru_uru": "REE-vah REE-vah, MAH-oo-roo OO-roo.",
    "s__iorana_bye": "’ee-oh-RAH-nah!",
}

# New conversations: id, title, lines (speaker, sentence id).
NEW_CONVERSATIONS = [
    ("v__saying_hello", "Saying hello", [("A", "s__iorana_pe_he_koe"), ("B", "s__riva_riva_e_koe"), ("A", "s__riva_riva"), ("B", "s__iorana_bye")]),
    ("v__ordering", "Ordering", [("A", "s__iorana_rua_mauru_uru"), ("B", "s__ee"), ("A", "s__e_hia")]),
    ("v__after_a_meal", "After a meal", [("A", "s__pe_he_te_kai"), ("B", "s__riva_riva_te_kai"), ("A", "s__mauru_uru")]),
    ("v__names", "Names", [("A", "s__iorana_ko_ai_toou_ingoa"), ("B", "s__ko_mia_tooku_ingoa_e_koe"), ("A", "s__ko_hotu_tooku_ingoa")]),
    ("v__counting_moai", "Counting moai", [("A", "s__e_hia_moai"), ("B", "s__hitu")]),
    ("v__asking_the_way", "Asking the way", [("A", "s__i_he_te_vai"), ("B", "s__inei"), ("A", "s__mauru_uru")]),
]


def new_sense(lemma_text: str, concept: str) -> str:
    """Return the id of the sense of a lemma for a concept."""
    return sense_id(lem(lemma_text), concept)


def cid(slug: str) -> str:
    """Return the id of a new concept."""
    return concept_id(slug, f"manual:{slug}")


# Lesson items, in teaching order: card (sense) ids and sentence ids.
# Each card item carries its respelling (on the lemma) and emoji (on the concept).
L = "lesson"
LESSONS = [
    ("l__iorana", L, "👋", "ʻIorana", "ʻIorana", [
        ("3beca916b870861e", "’ee-oh-RAH-nah", "👋"),
        ("d789585f623d1895", None, "👋"),
        ("s__iorana_pe_he_koe", None, None),
        ("e9d65df78d904cf1", "REE-vah", "🙂"),
        ("s__riva_riva_e_koe", None, None),
    ], "v__saying_hello"),
    ("l__thanks_and_yes", L, "🙏", "Thanks and yes", "Gracias y sí", [
        ("d2a86396bd1cc4c7", "MAH-oo-roo OO-roo", "🙏"),
        ("88eb2d56efe6ddd7", "’eh-EH", "👍"),
        (new_sense("ʻina", cid("no-answer")), "’EE-nah", "👎"),
        ("s__riva_riva_mauru_uru", None, None),
    ], "v__greeting"),
    ("l__one_two_three", L, "🛒", "One, two, three", "Uno, dos, tres", [
        ("0111736aafbbe2be", "TAH-hee", "1️⃣"),
        ("c3aca31a699bae4c", "ROO-ah", "2️⃣"),
        ("900474c226dcd1a1", "TOH-roo", "3️⃣"),
        (new_sense("e hia", cid("how-much")), "eh HEE-ah", "💲"),
        ("s__rua_mauru_uru", None, None),
        ("s__e_hia", None, None),
    ], "v__ordering"),
    ("l__at_the_table", L, "🍽️", "At the table", "En la mesa", [
        ("30daab3908ec154d", "KAI", "🍴"),
        (new_sense("kai", cid("food")), None, "🍲"),
        ("91da89f3ef275c52", "OO-noo", "🥤"),
        ("d491e509530d0bf2", "VAI", "💧"),
        ("227f2cfd1842b71c", "EE-kah", "🐟"),
        ("c09b8e957eca7d28", "MOH-ah", "🐔"),
        ("s__riva_riva_te_kai", None, None),
    ], "v__after_a_meal"),
    ("l__review_1", "review", "🔁", "Review", "Repaso", ["l__iorana", "l__thanks_and_yes", "l__one_two_three", "l__at_the_table"], None),
    ("l__who_i_am", L, "🙋", "Who I am", "Quién soy", [
        ("a7684a1b6f9b3d01", "OW", None),
        ("78ac55b22881c402", "KOH-eh", None),
        ("648ffff369a0bd6e", "’ee-NGOH-ah", "🏷️"),
        ("s__ko_ai_toou_ingoa", None, None),
        ("s__ko_mia_tooku_ingoa", None, None),
    ], "v__names"),
    ("l__words_you_will_see", L, "🗿", "Words you will see", "Palabras que verás", [
        (new_sense("moai", STATUE_CONCEPT), "moh-AI", "🗿"),
        ("22b97239815d858a", "AH-hoo", "🪨"),
        ("4204488d57407a89", "RAH-pah NOO-ee", "🏝️"),
        ("daa130e389827b64", None, "🗣️"),
        ("ce09b650a5927e38", "tah-PAH-tee", "🎉"),
        ("c9ec6bd38a92f3ac", "mah-keh-MAH-keh", "✨"),
        ("1b7c5a58284c47b1", "tah-NGAH-tah MAH-noo", "🐦"),
        (new_sense("umu", cid("earth-oven")), "OO-moo", "🔥"),
    ], None),
    ("l__sea_and_land", L, "🌊", "Sea and land", "Mar y tierra", [
        ("c21ff30f76e5fffe", "TAI", "🌊"),
        ("5d7b4e00206a6fbb", "heh-NOO-ah", "🌱"),
        ("5afbde989b99670b", "rah-’AH", "☀️"),
        ("75b1a7865b94ec33", "mah-HEE-nah", "🌙"),
        ("752d276cafb79a34", "MOH-too", "🏝️"),
        (new_sense("ʻana", cid("cave")), "’AH-nah", "🕳️"),
        ("55e669744356cb5b", "NOO-ee", "🐘"),
        ("6f7aa64c5b1da0fb", "EE-tee", "🐜"),
    ], None),
    ("l__review_2", "review", "🔁", "Review", "Repaso", ["l__who_i_am", "l__words_you_will_see", "l__sea_and_land"], None),
    ("l__four_to_ten", L, "🔢", "Numbers four to ten", "Números del cuatro al diez", [
        ("e35982bc55b1aa03", "HAH", "4️⃣"),
        ("62a6cd587fd840d9", "REE-mah", "5️⃣"),
        ("4aba56ffa02e5e2c", "OH-noh", "6️⃣"),
        ("aa7559e39f09e1ac", "HEE-too", "7️⃣"),
        ("b8b14a576abbb27d", "VAH-’oo", "8️⃣"),
        ("88c4c76a960496d6", "EE-vah", "9️⃣"),
        ("f4988b700dbac6ce", "HOH-’eh ’ah-HOO-roo", "🔟"),
    ], "v__counting_moai"),
    ("l__people", L, "👪", "People", "Personas", [
        ("4f60f7ac1c060e6a", "tah-NGAH-tah", "🧑"),
        ("65eb4ebcca827c37", "VEE-’eh", "👩"),
        ("1a527c88d2b1aa73", "POH-kee", "🧒"),
        ("09bcd76aff4c5417", "HOH-ah", "🤝"),
        ("3cd20a07d7c83630", "mah-TOO-’ah vah-HEE-neh", "👩‍👧"),
        ("70fa6d3383290bc2", "mah-TOO-’ah TAH-neh", "👨‍👧"),
    ], None),
    ("l__getting_around", L, "🧭", "Getting around", "Moverse", [
        ("63ae0efe8cb8bbf2", "OH-hoh", "🚶"),
        ("d34380b045ea70d6", "TOO-’oo", "👋"),
        (new_sense("ʻi hē", cid("where")), "’ee-HEH", "❓"),
        ("0c57daa4812f5067", "ee-NEH-ee", "📍"),
        ("008996704867bc58", "AH-rah", "🛣️"),
        ("e25be6136f7c12e5", "HAH-reh", "🏠"),
        ("s__i_he_te_vai", None, None),
    ], "v__asking_the_way"),
    ("l__review_3", "review", "🔁", "Review", "Repaso", ["l__four_to_ten", "l__people", "l__getting_around"], None),
]


def main() -> None:
    """Write the batch and the edits."""
    rows: dict[str, list[dict]] = {k: [] for k in ("concepts", "lemmas", "senses", "glosses", "sentences", "conversations", "lessons")}
    new_sense_lemma: dict[str, str] = {}
    for slug, topics, prov, en, es, lemma_text, level in NEW_CONCEPTS:
        c = cid(slug)
        rows["concepts"].append({"id": c, "source_key": f"manual:{slug}", **prov, "status": "accepted", "topics": topics})
        for language, texts in (("en", en), ("es", es)):
            gprov = prov if language == "en" else ai(f"Spanish gloss of {prov['ref']}")
            for i, text in enumerate(texts):
                rows["glosses"].append({"id": gloss_id(c, language, text), "concept_id": c, "language": language, "text": text, "is_lead": i == 0, **gprov, "status": "accepted"})
        s = new_sense(lemma_text, c)
        new_sense_lemma[s] = lemma_text
        rows["senses"].append({"id": s, "lemma_id": lem(lemma_text), "concept_id": c, "is_best": lemma_text != "kai", "cefr_level": level, "cefr_is_estimated": True, **prov, "status": "accepted"})
    for text, pos, prov, variants in NEW_LEMMAS:
        rows["lemmas"].append({"id": lemma_id(text, "rap"), "text": text, "language": "rap", "part_of_speech": pos, "variants": [{"form": f, "source": s} for f, s in variants], **prov, "status": "accepted"})
    moai_sense = new_sense("moai", STATUE_CONCEPT)
    new_sense_lemma[moai_sense] = "moai"
    rows["senses"].append({"id": moai_sense, "lemma_id": lem("moai"), "concept_id": STATUE_CONCEPT, "is_best": True, "cefr_level": "A2", "cefr_is_estimated": True, **sourced("IDS 238-9-830 'statue': moai"), "status": "accepted"})
    for sid, text, en, es, lemma_texts, respelling in NEW_SENTENCES:
        rows["sentences"].append({"id": sid, "text": text, "translations": {"en": en, "es": es}, "lemma_ids": [lem(t) for t in lemma_texts], "respelling": respelling, **ai("composed for the lessons from the lemmas it uses; see 01.1_syllabus.md"), "status": "accepted"})
    for vid, title, lines in NEW_CONVERSATIONS:
        rows["conversations"].append({"id": vid, "title": title, "turns": [{"speaker": a, "sentence_id": b} for a, b in lines], **ai("composed for the lessons from its sentences"), "status": "accepted"})

    lemma_respellings: dict[str, str] = {}
    concept_emoji: dict[str, str] = {}
    for number, (lid, kind, emoji, en, es, items, exchange) in enumerate(LESSONS, start=1):
        row = {"id": lid, "number": number, "kind": kind, "title": {"en": en, "es": es}, "emoji": emoji, "exchange": exchange, **ai("the lesson path of 01.1_syllabus.md, approved by the user"), "status": "accepted"}
        if kind == "review":
            row |= {"items": [], "covers": items}
        else:
            row |= {"items": [item for item, _, _ in items], "covers": []}
            for item, respelling, item_emoji in items:
                if item.startswith("s__"):
                    continue
                if item in SENSES:
                    lemma, concept = SENSES[item]["lemma_id"], SENSES[item]["concept_id"]
                else:
                    sense = next(s for s in rows["senses"] if s["id"] == item)
                    lemma, concept = sense["lemma_id"], sense["concept_id"]
                if respelling:
                    lemma_respellings[lemma] = respelling
                if item_emoji:
                    concept_emoji[concept] = item_emoji
        rows["lessons"].append(row)

    new_lemma_ids = {r["id"] for r in rows["lemmas"]}
    new_concept_ids = {r["id"] for r in rows["concepts"]}
    for r in rows["lemmas"]:
        if r["id"] in lemma_respellings:
            r["respelling"] = lemma_respellings.pop(r["id"])
    for r in rows["concepts"]:
        if r["id"] in concept_emoji:
            r["emoji"] = concept_emoji.pop(r["id"])
    for extra in ("toʻoku", "toʻou"):
        for r in rows["lemmas"]:
            if r["text"] == extra:
                r["respelling"] = {"toʻoku": "toh-’OH-koo", "toʻou": "toh-’OH-oo"}[extra]

    batch = {"batch": BATCH, "notes": ["the rows of 01.1_syllabus.md; changes to existing rows are in 02.2_edits.json"], "rows": rows}
    edits = {
        "accept": {
            "lemmas": ["e398287682e91c7c"],
            "senses": ["648ffff369a0bd6e"],
            "concepts": ["c__name-language-unit__65af9b147543", STATUE_CONCEPT],
            "glosses_of_concepts": ["c__name-language-unit__65af9b147543", STATUE_CONCEPT],
        },
        "reject": {"lemmas": ["cd33fa36986b9349"], "senses": ["fdcc3db005b78f17"]},
        "lemma_respellings": {k: v for k, v in lemma_respellings.items() if k not in new_lemma_ids},
        "concept_emoji": {k: v for k, v in concept_emoji.items() if k not in new_concept_ids},
        "sentence_respellings": SENTENCE_RESPELLINGS,
    }
    (HERE / "02.1_batch.json").write_text(json.dumps(batch, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (HERE / "02.2_edits.json").write_text(json.dumps(edits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in rows.items()}, "edits:", {k: len(v) for k, v in edits.items()})


if __name__ == "__main__":
    main()
