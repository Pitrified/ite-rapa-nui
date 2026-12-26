"""Fixtures: a small valid set of rows for every table, as JSON-ready dicts."""

from collections.abc import Callable
import json
from pathlib import Path

import pytest

from ite_rapa_nui.lexicon.ids import concept_id
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import sense_id

Rows = dict[str, list[dict]]

HOUSE_KEY = "manual:house-rap"
HOUSE_CONCEPT = concept_id("house", HOUSE_KEY)
HARE_LEMMA = lemma_id("hare", "rap")
HARE_SENSE = sense_id(HARE_LEMMA, HOUSE_CONCEPT)


def _sourced() -> dict:
    """Return the provenance of a row taken from the test source."""
    return {"origin": "sourced", "sources": ["wikt"], "status": "accepted"}


def _generated() -> dict:
    """Return the provenance of an AI generated row."""
    return {
        "origin": "ai_generated",
        "sources": ["llm"],
        "model": "test-model",
        "batch": "b01",
    }


def make_rows() -> Rows:
    """Return a valid set of rows: a word, its concept, glosses, a lesson."""
    return {
        "sources": [
            {"id": "wikt", "title": "Wiktionary", "license": "CC BY-SA 4.0"},
        ],
        "concepts": [
            {
                "id": HOUSE_CONCEPT,
                "source_key": HOUSE_KEY,
                "definitions": {"en": "a building to live in"},
                **_sourced(),
            },
        ],
        "lemmas": [
            {
                "id": HARE_LEMMA,
                "text": "hare",
                "part_of_speech": "verb",
                "variants": [{"form": "hare", "source": "wikt"}],
                **_sourced(),
            },
        ],
        "senses": [
            {
                "id": HARE_SENSE,
                "lemma_id": HARE_LEMMA,
                "concept_id": HOUSE_CONCEPT,
                **_sourced(),
            },
        ],
        "glosses": [
            {
                "id": gloss_id(HOUSE_CONCEPT, "en", "house"),
                "concept_id": HOUSE_CONCEPT,
                "language": "en",
                "text": "house",
                "is_lead": True,
                **_sourced(),
            },
            {
                "id": gloss_id(HOUSE_CONCEPT, "es", "casa"),
                "concept_id": HOUSE_CONCEPT,
                "language": "es",
                "text": "casa",
                "is_lead": True,
                **_generated(),
            },
        ],
        "sentences": [
            {
                "id": "s__iorana",
                "text": "ʻIorana",
                "translations": {"en": "hello", "es": "hola"},
                "lemma_ids": [HARE_LEMMA],
                **_generated(),
            },
        ],
        "conversations": [
            {
                "id": "v__greeting",
                "title": "Greeting",
                "turns": [{"speaker": "A", "sentence_id": "s__iorana"}],
                **_generated(),
            },
        ],
        "lessons": [
            {
                "id": "l__greeting",
                "number": 1,
                "kind": "lesson",
                "title": {"en": "Greeting", "es": "Saludo"},
                "emoji": "👋",
                "items": [HARE_SENSE, "s__iorana"],
                "exchange": "v__greeting",
                **_generated(),
            },
        ],
    }


@pytest.fixture
def rows() -> Rows:
    """Return a fresh valid set of rows, safe to mutate."""
    return make_rows()


@pytest.fixture
def write_data(tmp_path: Path) -> Callable[[Rows], Path]:
    """Return a function writing rows as ``<table>.jsonl`` files in a temp folder."""

    def write(tables: Rows) -> Path:
        for name, table_rows in tables.items():
            lines = [json.dumps(row, ensure_ascii=False) for row in table_rows]
            (tmp_path / f"{name}.jsonl").write_text(
                "\n".join(lines) + "\n",
                encoding="utf-8",
            )
        return tmp_path

    return write
