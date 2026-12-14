"""The ``Gloss`` row: a short learner gloss of a concept in English or Spanish."""

from typing import Literal

from pydantic import Field

from ite_rapa_nui.lexicon.provenance import ProvenanceRow

GlossLanguage = Literal["en", "es"]


class Gloss(ProvenanceRow):
    """A card answer such as ``house`` or ``casa``.

    Attributes:
        id: ``sha1("{concept_id}::{language}::{NFC text}")[:16]``.
        concept_id: The concept described.
        language: ``en`` or ``es``.
        text: The gloss.
        is_lead: The gloss a flashcard shows; at most one per concept and language.
    """

    concept_id: str = Field(min_length=1)
    language: GlossLanguage
    text: str = Field(min_length=1)
    is_lead: bool = False
