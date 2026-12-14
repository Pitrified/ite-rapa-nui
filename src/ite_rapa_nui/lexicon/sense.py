"""The ``Sense`` row: the edge from a lemma to a concept."""

from pydantic import Field

from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.topics import CefrLevel


class Sense(ProvenanceRow):
    """One meaning of one lemma, in lang-tools' shape.

    Attributes:
        id: ``sha1("{lemma_id}::{concept_id}")[:16]``.
        lemma_id: The lemma.
        concept_id: The concept.
        is_best: This sense is the lemma's best one.
        form_note: Which form of the word this sense is, when it is not the base.
        cefr_level: The CEFR band of this sense, ``A1`` to ``C2``, as in lang-tools.
        cefr_is_estimated: True when the level is estimated, as every level here is.
    """

    lemma_id: str = Field(min_length=1)
    concept_id: str = Field(min_length=1)
    is_best: bool = False
    form_note: str | None = None
    cefr_level: CefrLevel | None = None
    cefr_is_estimated: bool = False
