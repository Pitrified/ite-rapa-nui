"""Test merging a curation batch: append, skip, refuse conflicts and errors."""

from collections.abc import Callable
import copy
from pathlib import Path

import pytest

from ite_rapa_nui.lexicon.ids import concept_id
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import sense_id
from ite_rapa_nui.lexicon.merge import BatchRowError
from ite_rapa_nui.lexicon.merge import ConflictingRowError
from ite_rapa_nui.lexicon.merge import MergeCheckError
from ite_rapa_nui.lexicon.merge import UnknownBatchTableError
from ite_rapa_nui.lexicon.merge import merge_batch

Rows = dict[str, list[dict]]

SOURCED = {"origin": "sourced", "sources": ["wikt"], "status": "accepted"}
WATER_CONCEPT = concept_id("water", "manual:water-rap")
VAI_LEMMA = lemma_id("vai", "rap")


def water_batch() -> dict:
    """Return a batch adding the word vai, water, with its concept and gloss."""
    return {
        "batch": "test/batch_1",
        "rows": {
            "concepts": [
                {"id": WATER_CONCEPT, "source_key": "manual:water-rap", **SOURCED},
            ],
            "lemmas": [
                {"id": VAI_LEMMA, "text": "vai", "part_of_speech": "noun", **SOURCED},
            ],
            "senses": [
                {
                    "id": sense_id(VAI_LEMMA, WATER_CONCEPT),
                    "lemma_id": VAI_LEMMA,
                    "concept_id": WATER_CONCEPT,
                    "is_best": True,
                    "cefr_level": "A1",
                    "cefr_is_estimated": True,
                    **SOURCED,
                },
            ],
            "glosses": [
                {
                    "id": gloss_id(WATER_CONCEPT, "en", "water"),
                    "concept_id": WATER_CONCEPT,
                    "language": "en",
                    "text": "water",
                    "is_lead": True,
                    **SOURCED,
                },
            ],
        },
    }


@pytest.fixture
def data_fol(rows: Rows, write_data: Callable[[Rows], Path]) -> Path:
    """Return a data folder holding the valid fixture rows."""
    return write_data(rows)


def snapshot(fol: Path) -> dict[str, str]:
    """Return the text of every table file in a folder."""
    return {path.name: path.read_text(encoding="utf-8") for path in fol.glob("*")}


def test_merge_appends_new_rows(data_fol: Path) -> None:
    """New rows go after the existing ones, which keep their text."""
    before = snapshot(data_fol)
    report = merge_batch(water_batch(), data_fol)
    assert report.added == {
        "concepts": 1,
        "lemmas": 1,
        "senses": 1,
        "glosses": 1,
        "sentences": 0,
        "conversations": 0,
        "lessons": 0,
    }
    after = snapshot(data_fol)
    for name in ("concepts.jsonl", "lemmas.jsonl", "senses.jsonl", "glosses.jsonl"):
        assert after[name].startswith(before[name])
        assert len(after[name].splitlines()) == len(before[name].splitlines()) + 1
    assert after["sources.jsonl"] == before["sources.jsonl"]


def test_merge_adds_sentences_conversations_and_lessons(data_fol: Path) -> None:
    """A batch carries the new tables; a lesson may point at its own batch rows."""
    batch = water_batch()
    batch["rows"]["sentences"] = [
        {
            "id": "s__vai",
            "text": "Vai",
            "translations": {"en": "water", "es": "agua"},
            "lemma_ids": [VAI_LEMMA],
            **SOURCED,
        },
    ]
    batch["rows"]["conversations"] = [
        {
            "id": "v__vai",
            "title": "Water",
            "turns": [{"speaker": "A", "sentence_id": "s__vai"}],
            **SOURCED,
        },
    ]
    batch["rows"]["lessons"] = [
        {
            "id": "l__water",
            "number": 2,
            "kind": "lesson",
            "title": {"en": "Water", "es": "Agua"},
            "items": [sense_id(VAI_LEMMA, WATER_CONCEPT), "s__vai"],
            "exchange": "v__vai",
            **SOURCED,
        },
    ]
    report = merge_batch(batch, data_fol)
    assert report.added["sentences"] == 1
    assert report.added["conversations"] == 1
    assert report.added["lessons"] == 1
    assert (data_fol / "lessons.jsonl").read_text("utf-8").count(
        "\n"
    ) == 2  # greeting + water


def test_lesson_numbered_with_a_gap_fails_the_check(data_fol: Path) -> None:
    """The merged lessons go through the data checker; nothing is written."""
    before = snapshot(data_fol)
    batch = water_batch()
    batch["rows"]["lessons"] = [
        {
            "id": "l__water",
            "number": 3,
            "kind": "lesson",
            "title": {"en": "Water", "es": "Agua"},
            "items": [sense_id(VAI_LEMMA, WATER_CONCEPT)],
            **SOURCED,
        },
    ]
    with pytest.raises(MergeCheckError, match="gap"):
        merge_batch(batch, data_fol)
    assert snapshot(data_fol) == before


def test_merge_twice_adds_nothing(data_fol: Path) -> None:
    """A batch merged again finds every row already there, identical."""
    merge_batch(water_batch(), data_fol)
    before = snapshot(data_fol)
    report = merge_batch(water_batch(), data_fol)
    assert set(report.added.values()) == {0}
    assert report.unchanged["lemmas"] == 1
    assert snapshot(data_fol) == before


def test_conflicting_row_is_refused(data_fol: Path) -> None:
    """A row reusing an existing id with other content stops the merge."""
    merge_batch(water_batch(), data_fol)
    before = snapshot(data_fol)
    batch = water_batch()
    batch["rows"]["lemmas"][0]["part_of_speech"] = "verb"
    with pytest.raises(ConflictingRowError, match="lemmas"):
        merge_batch(batch, data_fol)
    assert snapshot(data_fol) == before


def test_invalid_row_is_refused(data_fol: Path) -> None:
    """A row failing its model stops the merge and names its place."""
    before = snapshot(data_fol)
    batch = water_batch()
    batch["rows"]["senses"][0]["cefr_level"] = "D1"
    with pytest.raises(BatchRowError, match=r"senses\[0\]"):
        merge_batch(batch, data_fol)
    assert snapshot(data_fol) == before


def test_check_failure_writes_nothing(data_fol: Path) -> None:
    """A sense pointing to a lemma nobody adds fails the check; nothing is written."""
    before = snapshot(data_fol)
    batch = copy.deepcopy(water_batch())
    del batch["rows"]["lemmas"]
    with pytest.raises(MergeCheckError, match="lemma"):
        merge_batch(batch, data_fol)
    assert snapshot(data_fol) == before


def test_unknown_table_is_refused(data_fol: Path) -> None:
    """A batch may only add the tables of ``MERGED_TABLES``, not sources."""
    with pytest.raises(UnknownBatchTableError):
        merge_batch({"rows": {"sources": []}}, data_fol)


def test_dry_run_writes_nothing(data_fol: Path) -> None:
    """With write False the merge is checked and reported, not written."""
    before = snapshot(data_fol)
    report = merge_batch(water_batch(), data_fol, write=False)
    assert report.added["lemmas"] == 1
    assert snapshot(data_fol) == before
