"""Test the id functions against values computed with lang-tools' own code."""

import pytest

from ite_rapa_nui.lexicon.ids import CONCEPT_ID_RE
from ite_rapa_nui.lexicon.ids import EmptyConceptSlugError
from ite_rapa_nui.lexicon.ids import concept_id
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import normalize_text
from ite_rapa_nui.lexicon.ids import sense_id


def test_lemma_id_pinned() -> None:
    """The lemma id of hare matches lang-tools."""
    assert lemma_id("hare", "rap") == "e42e5d21a26532fb"


def test_lemma_id_nfc_and_case_of_language() -> None:
    """The text is NFC normalized and stripped, the language lowercased."""
    composed = "ā"
    decomposed = "ā"
    assert lemma_id(f" {decomposed}ri ", "RAP") == lemma_id(f"{composed}ri", "rap")


def test_concept_id_pinned() -> None:
    """The concept id of house matches lang-tools and its shape."""
    result = concept_id("house", "manual:house-rap")
    assert result == "c__house__762eda493121"
    assert CONCEPT_ID_RE.match(result)


def test_concept_id_empty_slug() -> None:
    """An empty slug is refused."""
    with pytest.raises(EmptyConceptSlugError):
        concept_id("  ", "manual:x")


def test_sense_id_pinned() -> None:
    """The sense id of hare and house matches lang-tools."""
    assert sense_id("e42e5d21a26532fb", "c__house__762eda493121") == "6f0a83e83194f5f4"


def test_gloss_id_is_stable_and_nfc() -> None:
    """The gloss id is 16 hex, depends on all three parts and normalizes NFC."""
    base = gloss_id("c__house__762eda493121", "es", "casa")
    assert len(base) == 16
    assert base != gloss_id("c__house__762eda493121", "en", "casa")
    assert base != gloss_id("c__house__762eda493121", "es", "casas")
    assert gloss_id("c", "es", "á") == gloss_id("c", "es", "á")


def test_normalize_text_keeps_glottal_stop() -> None:
    """Macrons are stripped and the glottal stop (U+02BB) stays."""
    assert normalize_text("ʻāpī") == "ʻapi"
    assert normalize_text("Hare") == "hare"
