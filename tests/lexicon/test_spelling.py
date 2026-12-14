"""Test the standard spelling: mapping, alphabet, survey forms and wiring."""

# ruff: noqa: RUF001

from collections.abc import Callable
import json
from pathlib import Path

from pydantic import ValidationError
import pytest

from ite_rapa_nui.lexicon.lemma import Lemma
from ite_rapa_nui.lexicon.load import load_lexicon
from ite_rapa_nui.lexicon.sentence import Sentence
from ite_rapa_nui.lexicon.spelling import NonStandardSpellingError
from ite_rapa_nui.lexicon.spelling import is_standard
from ite_rapa_nui.lexicon.spelling import require_standard
from ite_rapa_nui.lexicon.spelling import to_standard

SURVEY_FORMS = Path(__file__).parent / "fixtures" / "survey_forms.jsonl"

SURVEY_EXCEPTIONS: dict[str, str] = {}
"""Survey forms still not standard after ``to_standard``, with the reason.

Empty: all 52 sampled forms map to a standard form.
"""


@pytest.mark.parametrize(
    ("form", "expected"),
    [
        ("ꞌariki", "ʻariki"),
        ("mo'ai", "moʻai"),
        ("mo’ai", "moʻai"),
        ("ʔau-ʔau", "ʻau-ʻau"),
        ("moʻai", "moʻai"),
        ("ꞌ", "ʻ"),
        ("taŋata", "taŋata"),
        ("tanga", "taŋa"),
        ("Tanga", "Taŋa"),
        ("TANGA", "TAŊA"),
        ("a\u0304", "ā"),
        ("hu\u0304", "hū"),
        ("kurī", "kurī"),
        ("hare moa", "hare moa"),
    ],
)
def test_to_standard_mappings(form: str, expected: str) -> None:
    """Each mark maps to its standard form."""
    assert to_standard(form) == expected


@pytest.mark.parametrize("form", ["tane", "ata", "f", "gato", "hakaite", "ʻIorana"])
def test_to_standard_leaves_the_rest(form: str) -> None:
    """No glottal stop or macron is invented, no unknown letter stripped."""
    assert to_standard(form) == form


@pytest.mark.parametrize(
    "form",
    ["ꞌariki", "mo'ai", "TANGA", "a\u0304", "Ngē", "ʔau-ʔau", "ngo’ongo"],
)
def test_to_standard_idempotent(form: str) -> None:
    """Mapping twice equals mapping once."""
    once = to_standard(form)
    assert to_standard(once) == once


@pytest.mark.parametrize("form", ["ʻāpī", "taŋata", "ʻIorana", "hoko-tahi", "raro nui"])
def test_standard_form_is_unchanged(form: str) -> None:
    """A form already standard maps to itself."""
    assert is_standard(form)
    assert to_standard(form) == form


@pytest.mark.parametrize("form", ["ʻāpī", "Ŋao", "Ānā", "hare moa", "paka-paka"])
def test_is_standard_true(form: str) -> None:
    """Letters, capitals, the glottal stop, space and hyphen are standard."""
    assert is_standard(form)


@pytest.mark.parametrize(
    "form",
    [
        "mo'ai",
        "ꞌariki",
        "ʔau",
        "tanga",
        "gato",
        "mica",
        "sala",
        "zoo",
        "fare",
        "ha.",
        "a\u0304"[:0] + "1",
    ],
)
def test_is_standard_false(form: str) -> None:
    """Other marks, loan letters, g, digits and punctuation are not."""
    assert not is_standard(form)


def test_is_standard_takes_decomposed_input_as_nfc() -> None:
    """A vowel plus combining macron counts as the precomposed vowel."""
    assert is_standard("ha\u0304")


def test_is_standard_punctuation() -> None:
    """Sentence punctuation is allowed only on request."""
    text = "ʻIorana, e koe!"
    assert not is_standard(text)
    assert is_standard(text, punctuation=True)
    assert not is_standard("ʻIorana; koe", punctuation=True)


def test_require_standard() -> None:
    """A standard text is returned, a bad one raises with the bad characters."""
    assert require_standard("ʻāpī") == "ʻāpī"
    with pytest.raises(NonStandardSpellingError) as exc:
        require_standard("mo'ai")
    assert exc.value.bad == "'"


def _survey_forms() -> list[tuple[str, str]]:
    """Return the ``(source, form)`` pairs of the fixture, header skipped."""
    lines = SURVEY_FORMS.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines[1:]]
    return [(row["source"], row["form"]) for row in rows]


def test_survey_forms_are_standard_after_mapping() -> None:
    """Every survey form maps to a standard form, or is a listed exception."""
    forms = _survey_forms()
    assert len(forms) == 52
    failing = {
        form: to_standard(form)
        for _, form in forms
        if not is_standard(to_standard(form))
    }
    assert set(failing) == set(SURVEY_EXCEPTIONS)


def test_non_standard_lemma_text_is_rejected(rows: dict) -> None:
    """A lemma text outside the standard spelling fails its model."""
    rows["lemmas"][0]["text"] = "mo'ai"
    with pytest.raises(ValidationError, match="standard spelling"):
        Lemma.model_validate(rows["lemmas"][0])


def test_lemma_variants_keep_the_source_spelling(rows: dict) -> None:
    """Variant forms are not checked."""
    rows["lemmas"][0]["variants"] = [{"form": "mo'ai", "source": "wikt"}]
    lemma = Lemma.model_validate(rows["lemmas"][0])
    assert lemma.variants[0].form == "mo'ai"


def test_non_standard_sentence_text_is_rejected(rows: dict) -> None:
    """A sentence text outside the standard spelling fails its model."""
    rows["sentences"][0]["text"] = "'Iorana"
    with pytest.raises(ValidationError, match="standard spelling"):
        Sentence.model_validate(rows["sentences"][0])


def test_non_standard_row_is_a_data_row_error(rows: dict, write_data: Callable) -> None:
    """Through the loader a non-standard text is a row error naming the line."""
    rows["lemmas"][0]["text"] = "mo'ai"
    (error,) = load_lexicon(write_data(rows)).row_errors()
    assert error.line == 1
    assert "standard spelling" in error.reason
