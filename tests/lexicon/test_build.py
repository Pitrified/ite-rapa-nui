"""Test the page build: accepted rows only, shape, refusal on errors, freshness."""

from collections.abc import Callable
import copy
import json
from pathlib import Path
import re

import pytest

from ite_rapa_nui.lexicon.build import LessonNotBuiltError
from ite_rapa_nui.lexicon.build import LexiconBuildError
from ite_rapa_nui.lexicon.build import build
from ite_rapa_nui.lexicon.build import build_lexicon
from ite_rapa_nui.lexicon.build import default_out_path
from ite_rapa_nui.lexicon.build import dump_lexicon
from ite_rapa_nui.lexicon.build import main
from ite_rapa_nui.lexicon.build import project_version
from ite_rapa_nui.lexicon.ids import concept_id
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import sense_id
from ite_rapa_nui.lexicon.load import default_data_fol
from ite_rapa_nui.lexicon.load import load_lexicon

Rows = dict[str, list[dict]]

# the ids of the rows of the ``rows`` fixture in conftest.py
HOUSE_CONCEPT = concept_id("house", "manual:house-rap")
HARE_LEMMA = lemma_id("hare", "rap")
HARE_SENSE = sense_id(HARE_LEMMA, HOUSE_CONCEPT)
PROPOSED_LEMMA = lemma_id("vai", "rap")
PROPOSED_SENSE = sense_id(PROPOSED_LEMMA, HOUSE_CONCEPT)
SOURCED = {"origin": "sourced", "sources": ["wikt"]}


@pytest.fixture
def accepted(rows: Rows) -> Rows:
    """Return the fixture rows, every one accepted."""
    for table in rows.values():
        for row in table:
            if "status" in row or "origin" in row:
                row["status"] = "accepted"
    return rows


def _gloss(language: str, text: str, status: str, *, is_lead: bool = False) -> dict:
    """Return a sourced gloss row of the house concept."""
    return {
        "id": gloss_id(HOUSE_CONCEPT, language, text),
        "concept_id": HOUSE_CONCEPT,
        "language": language,
        "text": text,
        "is_lead": is_lead,
        "status": status,
        **SOURCED,
    }


def _add_unbuilt(rows: Rows) -> Rows:
    """Add proposed and rejected rows of each kind to accepted rows."""
    rows["glosses"] += [
        _gloss("en", "dwelling", "proposed"),
        _gloss("en", "hut", "rejected"),
        _gloss("es", "choza", "rejected"),
    ]
    rows["lemmas"].append(
        {"id": PROPOSED_LEMMA, "text": "vai", "status": "proposed", **SOURCED},
    )
    rows["senses"].append(
        {
            "id": PROPOSED_SENSE,
            "lemma_id": PROPOSED_LEMMA,
            "concept_id": HOUSE_CONCEPT,
            "status": "proposed",
            **SOURCED,
        },
    )
    rows["sentences"].append(
        {
            "id": "s__vai",
            "text": "Vai",
            "translations": {"en": "water"},
            "lemma_ids": [PROPOSED_LEMMA],
            "status": "proposed",
            **SOURCED,
        },
    )
    rows["conversations"].append(
        {
            "id": "v__water",
            "title": "Water",
            "turns": [{"speaker": "A", "sentence_id": "s__vai"}],
            "status": "rejected",
            **SOURCED,
        },
    )
    return rows


def test_shape(accepted: Rows, write_data: Callable[[Rows], Path]) -> None:
    """The fixture set builds a card, a sentence, a conversation and a lesson."""
    data = build_lexicon(load_lexicon(write_data(accepted)))
    assert data["data_license"] == "CC BY-SA 4.0"
    assert data["app_version"] == project_version()
    assert data["sources"] == [
        {"id": "wikt", "title": "Wiktionary", "url": None, "license": "CC BY-SA 4.0"},
    ]
    assert data["cards"] == [
        {
            "id": HARE_SENSE,
            "lemma_id": HARE_LEMMA,
            "text": "hare",
            "part_of_speech": "verb",
            "ipa": None,
            "respelling": None,
            "emoji": None,
            "glosses": {
                "en": {"lead": "house", "others": []},
                "es": {"lead": "casa", "others": []},
            },
            "origin": "ai_generated",
            "sources": ["wikt"],
            "cefr_level": None,
            "topics": [],
        },
    ]
    assert data["sentences"] == [
        {
            "id": "s__iorana",
            "text": "ʻIorana",
            "translations": {"en": "hello", "es": "hola"},
            "lemma_ids": [HARE_LEMMA],
            "respelling": None,
            "word_cards": {HARE_LEMMA: HARE_SENSE},
            "origin": "ai_generated",
        },
    ]
    assert data["conversations"] == [
        {
            "id": "v__greeting",
            "title": "Greeting",
            "turns": [{"speaker": "A", "sentence_id": "s__iorana"}],
            "origin": "ai_generated",
            "cefr_level": None,
        },
    ]
    assert data["lessons"] == [
        {
            "id": "l__greeting",
            "number": 1,
            "kind": "lesson",
            "title": {"en": "Greeting", "es": "Saludo"},
            "emoji": "👋",
            "items": [HARE_SENSE, "s__iorana"],
            "covers": [],
            "exchange": "v__greeting",
            "origin": "ai_generated",
        },
    ]


def test_sourced_card_is_not_marked(
    accepted: Rows, write_data: Callable[[Rows], Path]
) -> None:
    """A card whose rows are all sourced has origin sourced."""
    rows = accepted
    rows["glosses"][1].update(SOURCED)
    rows["glosses"][1].update({"model": None, "batch": None})
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["cards"][0]["origin"] == "sourced"  # type: ignore[index]


def test_non_accepted_rows_are_left_out(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """Proposed and rejected rows of every table do not reach the JSON."""
    expected = build_lexicon(load_lexicon(write_data(accepted)))
    data = build_lexicon(load_lexicon(write_data(_add_unbuilt(accepted))))
    assert data == expected
    text = dump_lexicon(data)
    for left_out in ("dwelling", "hut", "choza", "vai", "water", "v__water"):
        assert left_out not in text


def test_lead_missing_is_none(
    accepted: Rows, write_data: Callable[[Rows], Path]
) -> None:
    """A language whose lead gloss is not accepted has a null lead."""
    rows = accepted
    rows["glosses"][0]["status"] = "proposed"
    rows["glosses"].append(_gloss("en", "home", "accepted"))
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["cards"][0]["glosses"]["en"] == {"lead": None, "others": ["home"]}  # type: ignore[index]


def test_concept_without_accepted_gloss_has_no_card(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A sense whose concept has no accepted gloss builds no card."""
    rows = accepted
    rows["lessons"][0]["status"] = "proposed"
    for gloss in rows["glosses"]:
        gloss["status"] = "proposed"
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["cards"] == []
    assert data["sentences"][0]["word_cards"] == {}  # type: ignore[index]


def test_word_links_to_the_best_sense(
    accepted: Rows, write_data: Callable[[Rows], Path]
) -> None:
    """A lemma with two senses links to the best one, else the first."""
    other_concept = "c__other__000000000000"
    rows = accepted
    rows["concepts"].append(
        {**copy.deepcopy(rows["concepts"][0]), "id": other_concept, "source_key": None},
    )
    rows["glosses"].append(
        {
            "id": gloss_id(other_concept, "en", "dwell"),
            "concept_id": other_concept,
            "language": "en",
            "text": "dwell",
            "is_lead": True,
            "status": "accepted",
            **SOURCED,
        },
    )
    second = sense_id(HARE_LEMMA, other_concept)
    rows["senses"].append(
        {
            "id": second,
            "lemma_id": HARE_LEMMA,
            "concept_id": other_concept,
            "is_best": True,
            "status": "accepted",
            **SOURCED,
        },
    )
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert len(data["cards"]) == 2  # type: ignore[arg-type]
    assert data["sentences"][0]["word_cards"] == {HARE_LEMMA: second}  # type: ignore[index]

    rows["senses"][1]["is_best"] = False
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["sentences"][0]["word_cards"] == {HARE_LEMMA: HARE_SENSE}  # type: ignore[index]


def test_conversation_with_unbuilt_sentence_is_left_out(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A conversation is left out when one of its sentences is not accepted."""
    rows = accepted
    rows["lessons"][0]["status"] = "proposed"
    rows["sentences"][0]["status"] = "proposed"
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["sentences"] == []
    assert data["conversations"] == []


def _review(number: int, covers: list[str], status: str = "accepted") -> dict:
    """Return a review lesson row."""
    return {
        "id": f"l__review-{number}",
        "number": number,
        "kind": "review",
        "title": {"en": "Review", "es": "Repaso"},
        "covers": covers,
        "status": status,
        **SOURCED,
    }


def test_lessons_are_sorted_by_number(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """Lessons come out by number, a review with its covers and no items."""
    accepted["lessons"].insert(0, _review(2, ["l__greeting"]))
    data = build_lexicon(load_lexicon(write_data(accepted)))
    lessons = data["lessons"]
    assert [lesson["id"] for lesson in lessons] == ["l__greeting", "l__review-2"]  # type: ignore[index]
    assert lessons[1]["covers"] == ["l__greeting"]  # type: ignore[index]
    assert lessons[1]["items"] == []  # type: ignore[index]
    assert lessons[1]["exchange"] is None  # type: ignore[index]
    assert lessons[1]["origin"] == "sourced"  # type: ignore[index]


def test_non_accepted_lessons_are_left_out(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A proposed lesson is not built, so its unbuilt items are not an error."""
    accepted["lessons"][0]["status"] = "proposed"
    accepted["glosses"][0]["status"] = "proposed"
    accepted["glosses"][1]["status"] = "proposed"
    data = build_lexicon(load_lexicon(write_data(accepted)))
    assert data["lessons"] == []


def test_no_lessons_table_builds_an_empty_list(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """Without lessons the build still works and has an empty list."""
    del accepted["lessons"]
    data = build_lexicon(load_lexicon(write_data(accepted)))
    assert data["lessons"] == []


def _assert_hole(rows: Rows, write_data: Callable[[Rows], Path], target: str) -> None:
    """Assert the build of the rows stops on a lesson hole naming the target."""
    with pytest.raises(LessonNotBuiltError, match=target) as raised:
        build_lexicon(load_lexicon(write_data(rows)))
    assert isinstance(raised.value, LexiconBuildError)
    assert any(target in str(error) for error in raised.value.errors)


@pytest.mark.parametrize(
    ("table", "status", "target"),
    [
        ("sentences", "proposed", "s__iorana"),
        ("conversations", "rejected", "v__greeting"),
    ],
)
def test_lesson_item_or_exchange_not_built(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    table: str,
    status: str,
    target: str,
) -> None:
    """An accepted lesson whose sentence or conversation is not built fails."""
    accepted[table][0]["status"] = status
    _assert_hole(accepted, write_data, target)


def test_lesson_sense_without_gloss_is_a_hole(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A sense with no accepted gloss builds no card, so a lesson item on it fails."""
    for gloss in accepted["glosses"]:
        gloss["status"] = "proposed"
    _assert_hole(accepted, write_data, HARE_SENSE)


def test_lesson_covering_an_unbuilt_lesson_is_a_hole(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A review covering a proposed lesson stops the build."""
    accepted["lessons"][0]["status"] = "proposed"
    accepted["lessons"].append(_review(2, ["l__greeting"]))
    _assert_hole(accepted, write_data, "l__greeting")


def test_lesson_build_error_writes_nothing(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    tmp_path: Path,
) -> None:
    """``build`` raises on a lesson hole and leaves no file or folder."""
    accepted["sentences"][0]["status"] = "proposed"
    out = tmp_path / "out" / "lexicon.json"
    with pytest.raises(LessonNotBuiltError):
        build(write_data(accepted), out)
    assert not out.parent.exists()


def test_main_reports_a_lesson_hole(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The entry point returns 1 and names the lesson and its missing target."""
    accepted["sentences"][0]["status"] = "proposed"
    assert main(write_data(accepted), tmp_path / "lexicon.json") == 1
    out = capsys.readouterr().out
    assert "l__greeting" in out
    assert "s__iorana" in out


def test_respelling_and_emoji_reach_cards_and_sentences(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
) -> None:
    """A lemma's respelling, a concept's emoji and a sentence's respelling are built."""
    accepted["lemmas"][0]["respelling"] = "HAH-reh"
    accepted["concepts"][0]["emoji"] = "🏠"
    accepted["sentences"][0]["respelling"] = "ee-oh-RAH-na"
    data = build_lexicon(load_lexicon(write_data(accepted)))
    card = data["cards"][0]  # type: ignore[index]
    assert card["respelling"] == "HAH-reh"
    assert card["emoji"] == "🏠"
    assert data["sentences"][0]["respelling"] == "ee-oh-RAH-na"  # type: ignore[index]


def test_build_writes_deterministic_json(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    tmp_path: Path,
) -> None:
    """Two builds write the same bytes: UTF-8, sorted keys, trailing newline."""
    data_fol = write_data(accepted)
    first = build(data_fol, tmp_path / "out" / "lexicon.json").read_text("utf-8")
    second = build(data_fol, tmp_path / "out" / "lexicon.json").read_text("utf-8")
    assert first == second
    assert first.endswith("}\n")
    assert "ʻIorana" in first
    assert json.loads(first)["cards"][0]["id"] == HARE_SENSE


def test_build_refuses_on_errors(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    tmp_path: Path,
) -> None:
    """Data with a checker error raises and writes nothing."""
    rows = accepted
    rows["senses"][0]["lemma_id"] = "0000000000000000"
    out = tmp_path / "out" / "lexicon.json"
    with pytest.raises(LexiconBuildError) as raised:
        build(write_data(rows), out)
    assert raised.value.errors
    assert not out.exists()


def test_main_codes(
    accepted: Rows,
    write_data: Callable[[Rows], Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The entry point returns 0 and reports the counts, or 1 on errors."""
    rows = accepted
    out = tmp_path / "lexicon.json"
    assert main(write_data(rows), out) == 0
    assert "1 cards, 1 sentences, 1 conversations, 1 lessons" in capsys.readouterr().out

    rows["senses"][0]["lemma_id"] = "0000000000000000"
    assert main(write_data(rows), out) == 1
    assert "senses.jsonl:1" in capsys.readouterr().out


def test_committed_build_is_fresh() -> None:
    """The committed JSON equals a rebuild of ``data/``, so a stale build fails."""
    lexicon = load_lexicon(default_data_fol())
    expected = dump_lexicon(build_lexicon(lexicon))
    assert default_out_path().read_text(encoding="utf-8") == expected


def test_project_version_matches_pyproject() -> None:
    """The version is ``pyproject.toml``'s, in MAJOR.MINOR.PATCH form."""
    version = project_version()
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
    assert f'version = "{version}"' in pyproject.read_text(encoding="utf-8")


def test_committed_build_has_the_current_version() -> None:
    """A version bump without a rebuild fails here, with a clear message."""
    committed = json.loads(default_out_path().read_text(encoding="utf-8"))
    assert committed["app_version"] == project_version(), "run make build"


def test_levels_and_topics(accepted: Rows, write_data: Callable[[Rows], Path]) -> None:
    """Cards carry level and topics; a conversation its highest word level."""
    accepted["senses"][0]["cefr_level"] = "A2"
    accepted["senses"][0]["cefr_is_estimated"] = True
    accepted["concepts"][0]["topics"] = ["objects", "culture"]
    data = build_lexicon(load_lexicon(write_data(accepted)))
    card = data["cards"][0]  # type: ignore[index]
    assert card["cefr_level"] == "A2"
    assert card["topics"] == ["culture", "objects"]
    assert data["conversations"][0]["cefr_level"] == "A2"  # type: ignore[index]
