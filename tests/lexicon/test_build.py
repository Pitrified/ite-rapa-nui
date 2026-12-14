"""Test the page build: accepted rows only, shape, refusal on errors, freshness."""

from collections.abc import Callable
import copy
import json
from pathlib import Path
import re

import pytest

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
    """The fixture set builds one card, one sentence linked to it, one conversation."""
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
    rows["sentences"][0]["status"] = "proposed"
    data = build_lexicon(load_lexicon(write_data(rows)))
    assert data["sentences"] == []
    assert data["conversations"] == []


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
    assert "1 cards, 1 sentences, 1 conversations" in capsys.readouterr().out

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
