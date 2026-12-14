"""Test each row model with a valid and an invalid row."""

from datetime import date

from pydantic import ValidationError
import pytest

from ite_rapa_nui.lexicon.concept import Concept
from ite_rapa_nui.lexicon.conversation import Conversation
from ite_rapa_nui.lexicon.gloss import Gloss
from ite_rapa_nui.lexicon.lemma import Lemma
from ite_rapa_nui.lexicon.provenance import Origin
from ite_rapa_nui.lexicon.provenance import Status
from ite_rapa_nui.lexicon.sense import Sense
from ite_rapa_nui.lexicon.sentence import Sentence
from ite_rapa_nui.lexicon.source import Source


def test_source_valid() -> None:
    """A source with a date parses."""
    source = Source.model_validate(
        {"id": "wikt", "title": "T", "license": "L", "retrieved": "2026-12-14"},
    )
    assert source.retrieved == date(2026, 12, 14)


@pytest.mark.parametrize(
    "bad",
    [
        {"id": "llm", "title": "T", "license": "L"},
        {"id": "Bad Id", "title": "T", "license": "L"},
        {"id": "x", "title": "", "license": "L"},
        {"id": "x", "title": "T"},
    ],
    ids=["reserved-id", "bad-slug", "empty-title", "no-license"],
)
def test_source_invalid(bad: dict) -> None:
    """A source with the reserved id, a bad slug or a missing field fails."""
    with pytest.raises(ValidationError):
        Source.model_validate(bad)


def test_concept_valid(rows: dict) -> None:
    """A concept parses and keeps its provenance."""
    concept = Concept.model_validate(rows["concepts"][0])
    assert concept.origin is Origin.SOURCED
    assert concept.status is Status.ACCEPTED


def test_concept_invalid_id(rows: dict) -> None:
    """A concept id without the c__slug__hash shape fails."""
    rows["concepts"][0]["id"] = "house"
    with pytest.raises(ValidationError, match="not well-formed"):
        Concept.model_validate(rows["concepts"][0])


def test_lemma_valid_fills_normalized(rows: dict) -> None:
    """A lemma parses, language defaults to rap and normalized is filled."""
    row = rows["lemmas"][0]
    row["text"] = "ʻāpī"
    lemma = Lemma.model_validate(row)
    assert lemma.language == "rap"
    assert lemma.normalized == "ʻapi"


def test_lemma_keeps_given_normalized(rows: dict) -> None:
    """A normalized value that is given is not overwritten."""
    rows["lemmas"][0]["normalized"] = "custom"
    assert Lemma.model_validate(rows["lemmas"][0]).normalized == "custom"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("language", "en"),
        ("part_of_speech", "gerund"),
        ("text", ""),
        ("surprise", 1),
    ],
    ids=["language", "pos", "empty-text", "unknown-field"],
)
def test_lemma_invalid(rows: dict, field: str, value: object) -> None:
    """A lemma with a wrong language, class, empty text or extra field fails."""
    rows["lemmas"][0][field] = value
    with pytest.raises(ValidationError):
        Lemma.model_validate(rows["lemmas"][0])


def test_concept_topics(rows: dict) -> None:
    """A concept takes topics from the vocabulary, ``culture`` included."""
    rows["concepts"][0]["topics"] = ["objects", "culture"]
    assert Concept.model_validate(rows["concepts"][0]).topics == ["objects", "culture"]
    rows["concepts"][0]["topics"] = ["furniture"]
    with pytest.raises(ValidationError, match="unknown topic 'furniture'"):
        Concept.model_validate(rows["concepts"][0])


def test_lemma_topics_are_not_stored(rows: dict) -> None:
    """A lemma with stored topics fails: they are derived from its concepts."""
    rows["lemmas"][0]["topics"] = ["objects"]
    with pytest.raises(ValidationError, match="derived from its concepts"):
        Lemma.model_validate(rows["lemmas"][0])


def test_sense_level(rows: dict) -> None:
    """A sense takes a CEFR band, A1 to C2; anything else fails."""
    rows["senses"][0]["cefr_level"] = "C2"
    rows["senses"][0]["cefr_is_estimated"] = True
    sense = Sense.model_validate(rows["senses"][0])
    assert sense.cefr_level == "C2"
    assert sense.cefr_is_estimated is True
    rows["senses"][0]["cefr_level"] = "D1"
    with pytest.raises(ValidationError):
        Sense.model_validate(rows["senses"][0])


def test_sense_valid_and_invalid(rows: dict) -> None:
    """A sense parses; one without a lemma id fails."""
    assert Sense.model_validate(rows["senses"][0]).is_best is False
    rows["senses"][0]["lemma_id"] = ""
    with pytest.raises(ValidationError):
        Sense.model_validate(rows["senses"][0])


def test_gloss_valid_and_invalid(rows: dict) -> None:
    """A gloss parses; a language other than en or es fails."""
    assert Gloss.model_validate(rows["glosses"][0]).is_lead is True
    rows["glosses"][0]["language"] = "fr"
    with pytest.raises(ValidationError):
        Gloss.model_validate(rows["glosses"][0])


def test_sentence_valid(rows: dict) -> None:
    """A sentence parses with both translations."""
    sentence = Sentence.model_validate(rows["sentences"][0])
    assert sentence.translations == {"en": "hello", "es": "hola"}


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("id", "iorana"),
        ("translations", {"fr": "salut"}),
        ("translations", {"en": " "}),
        ("text", ""),
    ],
    ids=["id-prefix", "language", "blank-translation", "empty-text"],
)
def test_sentence_invalid(rows: dict, field: str, value: object) -> None:
    """A sentence with a bad id, language, blank translation or text fails."""
    rows["sentences"][0][field] = value
    with pytest.raises(ValidationError):
        Sentence.model_validate(rows["sentences"][0])


def test_conversation_valid_and_invalid(rows: dict) -> None:
    """A conversation parses; one without turns or with a bad id fails."""
    assert len(Conversation.model_validate(rows["conversations"][0]).turns) == 1
    rows["conversations"][0]["turns"] = []
    with pytest.raises(ValidationError):
        Conversation.model_validate(rows["conversations"][0])
    rows["conversations"][0]["turns"] = [{"speaker": "A", "sentence_id": "s__x"}]
    rows["conversations"][0]["id"] = "greeting"
    with pytest.raises(ValidationError):
        Conversation.model_validate(rows["conversations"][0])


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"sources": []}, "names no source"),
        ({"sources": ["wikt", "llm"]}, "must not carry"),
        (
            {"origin": "ai_generated", "sources": ["wikt"], "model": "m", "batch": "b"},
            "must carry the 'llm' tag",
        ),
        (
            {"origin": "ai_generated", "sources": ["llm"], "batch": "b"},
            "names no model",
        ),
        (
            {"origin": "ai_generated", "sources": ["llm"], "model": "m"},
            "names no batch",
        ),
        ({"origin": "invented"}, "origin"),
        ({"status": "maybe"}, "status"),
    ],
    ids=[
        "sourced-without-source",
        "sourced-with-llm",
        "generated-without-llm",
        "generated-without-model",
        "generated-without-batch",
        "bad-origin",
        "bad-status",
    ],
)
def test_provenance_invalid(rows: dict, changes: dict, message: str) -> None:
    """Each broken provenance combination is refused, on any provenance row."""
    row = {**rows["senses"][0], **changes}
    with pytest.raises(ValidationError, match=message):
        Sense.model_validate(row)


def test_provenance_generated_valid(rows: dict) -> None:
    """An ai_generated row with llm, model and batch parses; status is proposed."""
    sentence = Sentence.model_validate(rows["sentences"][0])
    assert sentence.origin is Origin.AI_GENERATED
    assert sentence.status is Status.PROPOSED
