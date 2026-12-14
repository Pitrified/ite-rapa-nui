"""Provenance carried by every row except a source, and the base of all rows.

Rows are plain pydantic models, not ``BaseModelKwargs``:
that base exists to flatten a model into ``**kwargs`` for a function call,
and no row is passed that way.
"""

from enum import StrEnum
from typing import Self

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import model_validator

from ite_rapa_nui.lexicon.ids import LLM_SOURCE


class Origin(StrEnum):
    """Where the content of a row comes from."""

    SOURCED = "sourced"
    AI_GENERATED = "ai_generated"


class Status(StrEnum):
    """Review state of a row; only ``accepted`` rows are built."""

    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class ProvenanceError(ValueError):
    """Raised when a row's provenance fields contradict its origin."""

    def __init__(self, origin: Origin, reason: str) -> None:
        """Build the message.

        Args:
            origin: The origin of the row.
            reason: What is missing or not allowed.
        """
        self.origin = origin
        super().__init__(f"{origin.value} row: {reason}")


class StrictModel(BaseModel):
    """Base of every model here: unknown fields are an error, to catch typos."""

    model_config = ConfigDict(extra="forbid")


class LexiconRow(StrictModel):
    """Base of every table row.

    Attributes:
        id: The id of the row, unique in its table.
    """

    id: str


class ProvenanceRow(LexiconRow):
    """A row with provenance.

    Attributes:
        origin: ``sourced`` or ``ai_generated``.
        sources: Ids of the sources the row rests on; an ``ai_generated`` row
            also carries the reserved tag ``llm``, which is not a source row.
        ref: Where in the source, such as an entry name or a page.
        model: The model that generated the row (``ai_generated`` only).
        batch: The generation batch of the row (``ai_generated`` only).
        status: ``proposed``, ``accepted`` or ``rejected``.
    """

    origin: Origin
    sources: list[str] = Field(default_factory=list)
    ref: str | None = None
    model: str | None = None
    batch: str | None = None
    status: Status = Status.PROPOSED

    @model_validator(mode="after")
    def _check_provenance(self) -> Self:
        """Check the fields an origin requires."""
        if self.origin is Origin.SOURCED:
            if not self.sources:
                reason = "names no source"
                raise ProvenanceError(self.origin, reason)
            if LLM_SOURCE in self.sources:
                reason = f"must not carry the {LLM_SOURCE!r} tag"
                raise ProvenanceError(self.origin, reason)
        else:
            if LLM_SOURCE not in self.sources:
                reason = f"must carry the {LLM_SOURCE!r} tag in sources"
                raise ProvenanceError(self.origin, reason)
            if not self.model:
                reason = "names no model"
                raise ProvenanceError(self.origin, reason)
            if not self.batch:
                reason = "names no batch"
                raise ProvenanceError(self.origin, reason)
        return self
