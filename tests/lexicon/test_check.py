"""Test the cross-row checks and the data-check entry point."""

from collections.abc import Callable
import copy
from pathlib import Path

import pytest

from ite_rapa_nui.lexicon.check import check_lexicon
from ite_rapa_nui.lexicon.check import main
from ite_rapa_nui.lexicon.errors import DataError
from ite_rapa_nui.lexicon.errors import DataReferenceError
from ite_rapa_nui.lexicon.errors import DataRowError
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.load import load_lexicon


def _errors(rows: dict, write_data: Callable) -> list[DataError]:
    """Write the rows, load them and run the checks."""
    return check_lexicon(load_lexicon(write_data(rows)))


def test_valid_rows_pass(rows: dict, write_data: Callable) -> None:
    """The fixture set has no errors."""
    assert _errors(rows, write_data) == []


@pytest.mark.parametrize(
    "table",
    [
        "sources",
        "concepts",
        "lemmas",
        "senses",
        "glosses",
        "sentences",
        "conversations",
        "lessons",
    ],
)
def test_duplicate_id(rows: dict, write_data: Callable, table: str) -> None:
    """A repeated id is reported at the second row, naming the first."""
    rows[table].append(copy.deepcopy(rows[table][0]))
    errors = _errors(rows, write_data)
    duplicates = [e for e in errors if "duplicate id" in e.reason]
    assert len(duplicates) == 1
    error = duplicates[0]
    assert isinstance(error, DataReferenceError)
    assert error.path.name == f"{table}.jsonl"
    assert error.line == len(rows[table])
    assert "first at line 1" in error.reason


@pytest.mark.parametrize(
    ("table", "field", "value", "what"),
    [
        ("senses", "lemma_id", "0000000000000000", "lemma"),
        ("senses", "concept_id", "c__nope__000000000000", "concept"),
        ("glosses", "concept_id", "c__nope__000000000000", "concept"),
        ("sentences", "lemma_ids", ["0000000000000000"], "lemma"),
    ],
    ids=["sense-lemma", "sense-concept", "gloss-concept", "sentence-lemma"],
)
def test_dangling_reference(
    rows: dict,
    write_data: Callable,
    table: str,
    field: str,
    value: object,
    what: str,
) -> None:
    """A reference to an id that no row has is reported."""
    rows[table][0][field] = value
    errors = [e for e in _errors(rows, write_data) if "unknown" in e.reason]
    assert errors
    assert all(isinstance(e, DataReferenceError) for e in errors)
    assert f"unknown {what}" in errors[0].reason
    assert errors[0].path.name == f"{table}.jsonl"


def test_dangling_conversation_turn(rows: dict, write_data: Callable) -> None:
    """A turn pointing at a sentence that does not exist is reported."""
    rows["conversations"][0]["turns"].append(
        {"speaker": "B", "sentence_id": "s__missing"},
    )
    (error,) = _errors(rows, write_data)
    assert isinstance(error, DataReferenceError)
    assert "unknown sentence 's__missing'" in error.reason
    assert error.row_id == "v__greeting"


def _review(number: int, covers: list[str], row_id: str | None = None) -> dict:
    """Return a sourced review row."""
    return {
        "id": row_id or f"l__review-{number}",
        "number": number,
        "kind": "review",
        "title": {"en": "Review", "es": "Repaso"},
        "covers": covers,
        "origin": "sourced",
        "sources": ["wikt"],
    }


@pytest.mark.parametrize(
    ("changes", "what"),
    [
        ({"items": ["0000000000000000"]}, "unknown sense or sentence"),
        ({"items": ["s__missing"]}, "unknown sense or sentence"),
        ({"exchange": "v__missing"}, "unknown conversation"),
    ],
    ids=["item-sense", "item-sentence", "exchange"],
)
def test_dangling_lesson_reference(
    rows: dict,
    write_data: Callable,
    changes: dict,
    what: str,
) -> None:
    """A lesson item or exchange that no row has is reported."""
    rows["lessons"][0].update(changes)
    (error,) = _errors(rows, write_data)
    assert isinstance(error, DataReferenceError)
    assert what in error.reason
    assert error.path.name == "lessons.jsonl"
    assert error.row_id == "l__greeting"


def test_dangling_cover(rows: dict, write_data: Callable) -> None:
    """A review covering a lesson that does not exist is reported."""
    rows["lessons"].append(_review(2, ["l__missing"]))
    (error,) = _errors(rows, write_data)
    assert "unknown lesson 'l__missing'" in error.reason


def test_review_covers_earlier_lessons(rows: dict, write_data: Callable) -> None:
    """A review may cover lessons with a lower number, not itself or a later one."""
    rows["lessons"].append(_review(2, ["l__greeting"]))
    assert _errors(rows, write_data) == []
    rows["lessons"][1]["covers"] = ["l__greeting", "l__review-2"]
    (error,) = _errors(rows, write_data)
    assert "not an earlier lesson" in error.reason
    assert error.row_id == "l__review-2"


def test_review_covering_a_later_lesson(rows: dict, write_data: Callable) -> None:
    """A review numbered before the lesson it covers is reported."""
    rows["lessons"][0]["number"] = 2
    rows["lessons"].append(_review(1, ["l__greeting"]))
    (error,) = _errors(rows, write_data)
    assert error.row_id == "l__review-1"
    assert "not an earlier lesson" in error.reason


def test_lesson_numbers_with_a_gap(rows: dict, write_data: Callable) -> None:
    """Numbers 1 and 3 leave a gap, reported at the lesson with the later number."""
    rows["lessons"].append(_review(3, ["l__greeting"]))
    (error,) = _errors(rows, write_data)
    assert isinstance(error, DataReferenceError)
    assert "gap, expected 2" in error.reason
    assert error.row_id == "l__review-3"
    assert error.line == 2


def test_lesson_numbers_must_start_at_one(rows: dict, write_data: Callable) -> None:
    """A course whose first number is 2 has a gap at its first lesson."""
    rows["lessons"][0]["number"] = 2
    (error,) = _errors(rows, write_data)
    assert "expected 1" in error.reason


def test_lesson_number_repeated(rows: dict, write_data: Callable) -> None:
    """A repeated number is reported at the later row, once."""
    rows["lessons"].append(_review(1, ["l__greeting"]))
    errors = [e for e in _errors(rows, write_data) if "number" in e.reason]
    assert len(errors) == 1
    assert "used by an earlier lesson" in errors[0].reason
    assert errors[0].row_id == "l__review-1"


def test_rejected_lesson_does_not_count_in_numbers(
    rows: dict,
    write_data: Callable,
) -> None:
    """A rejected lesson is history: its number may repeat."""
    rows["lessons"].append(_review(1, ["l__greeting"]) | {"status": "rejected"})
    assert _errors(rows, write_data) == []


@pytest.mark.parametrize("missing", ["en", "es"])
def test_lesson_needs_both_titles(
    rows: dict,
    write_data: Callable,
    missing: str,
) -> None:
    """A lesson with only one of the two titles is reported."""
    del rows["lessons"][0]["title"][missing]
    (error,) = _errors(rows, write_data)
    assert isinstance(error, DataRowError)
    assert f"no {missing!r} title" in error.reason


def test_no_lessons_file_is_fine(rows: dict, write_data: Callable) -> None:
    """Data with no lessons table has no lesson error."""
    del rows["lessons"]
    assert _errors(rows, write_data) == []


def test_unknown_source_id(rows: dict, write_data: Callable) -> None:
    """A row naming a source with no row in sources.jsonl is reported."""
    rows["lemmas"][0]["sources"] = ["wikt", "nowhere"]
    (error,) = _errors(rows, write_data)
    assert "unknown source 'nowhere'" in error.reason


def test_unknown_variant_source(rows: dict, write_data: Callable) -> None:
    """A lemma variant naming an unknown source is reported."""
    rows["lemmas"][0]["variants"] = [{"form": "hare", "source": "nowhere"}]
    (error,) = _errors(rows, write_data)
    assert "unknown source 'nowhere'" in error.reason


def test_llm_tag_is_not_a_source_row(rows: dict, write_data: Callable) -> None:
    """The llm tag on an ai_generated row needs no row in sources.jsonl."""
    assert all(row["id"] != "llm" for row in rows["sources"])
    assert _errors(rows, write_data) == []


def test_missing_sources_table_reports_every_reference(
    rows: dict,
    write_data: Callable,
) -> None:
    """With no sources.jsonl every sourced row has an unknown source."""
    del rows["sources"]
    errors = _errors(rows, write_data)
    assert errors
    assert all("unknown source 'wikt'" in e.reason for e in errors)


def test_two_lead_glosses(rows: dict, write_data: Callable) -> None:
    """Two lead glosses for one concept and language are reported."""
    concept = rows["concepts"][0]["id"]
    rows["glosses"].append(
        {
            "id": gloss_id(concept, "en", "home"),
            "concept_id": concept,
            "language": "en",
            "text": "home",
            "is_lead": True,
            "origin": "sourced",
            "sources": ["wikt"],
        },
    )
    (error,) = _errors(rows, write_data)
    assert isinstance(error, DataReferenceError)
    assert "second lead gloss" in error.reason
    assert error.line == 3


def test_lead_in_another_language_or_rejected_is_fine(
    rows: dict,
    write_data: Callable,
) -> None:
    """A second gloss that is not a lead, or a rejected lead, passes."""
    concept = rows["concepts"][0]["id"]
    base = {
        "concept_id": concept,
        "language": "en",
        "origin": "sourced",
        "sources": ["wikt"],
    }
    rows["glosses"].append(
        {**base, "id": gloss_id(concept, "en", "home"), "text": "home"},
    )
    rows["glosses"].append(
        {
            **base,
            "id": gloss_id(concept, "en", "dwelling"),
            "text": "dwelling",
            "is_lead": True,
            "status": "rejected",
        },
    )
    assert _errors(rows, write_data) == []


@pytest.mark.parametrize(
    ("table", "field"),
    [
        ("lemmas", "id"),
        ("senses", "id"),
        ("glosses", "id"),
        ("concepts", "id"),
    ],
)
def test_wrong_stored_id(
    rows: dict,
    write_data: Callable,
    table: str,
    field: str,
) -> None:
    """A stored id that is not the recomputed one is reported on that row."""
    if table == "concepts":
        # right shape, wrong hash for the stored source_key
        rows[table][0][field] = "c__house__000000000000"
    else:
        rows[table][0][field] = "0" * 16
    errors = [e for e in _errors(rows, write_data) if "stored id" in e.reason]
    assert len(errors) == 1
    assert isinstance(errors[0], DataRowError)
    assert errors[0].path.name == f"{table}.jsonl"
    assert errors[0].line == 1


def test_concept_without_source_key_is_not_hash_checked(
    rows: dict,
    write_data: Callable,
) -> None:
    """A concept with no source_key keeps its id as given."""
    rows["concepts"][0]["source_key"] = None
    rows["concepts"][0]["id"] = "c__house__000000000000"
    errors = _errors(rows, write_data)
    # only the dangling references to the old concept id remain
    assert not [e for e in errors if "stored id" in e.reason]


def test_row_errors_come_first(rows: dict, write_data: Callable) -> None:
    """Load errors are part of the check result."""
    rows["senses"][0]["is_best"] = "not a bool"
    errors = _errors(rows, write_data)
    assert isinstance(errors[0], DataRowError)
    assert errors[0].path.name == "senses.jsonl"


def test_main_ok(
    rows: dict,
    write_data: Callable,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The entry point prints counts and returns 0 on valid data."""
    assert main(write_data(rows)) == 0
    out = capsys.readouterr().out
    assert "glosses: 2 rows" in out
    assert "lessons: 1 rows" in out
    assert "OK: no errors" in out


def test_main_empty_folder(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The entry point accepts a folder with no tables."""
    assert main(tmp_path) == 0
    assert "sources: 0 rows" in capsys.readouterr().out


def test_main_errors(
    rows: dict,
    write_data: Callable,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The entry point prints the errors and returns 1."""
    rows["senses"][0]["lemma_id"] = "0000000000000000"
    assert main(write_data(rows)) == 1
    out = capsys.readouterr().out
    assert "errors" in out
    assert "senses.jsonl:1" in out
