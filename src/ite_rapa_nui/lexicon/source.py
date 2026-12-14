"""The ``Source`` row: a work the data rests on."""

from datetime import date
from typing import Annotated

from pydantic import Field
from pydantic import field_validator

from ite_rapa_nui.lexicon.ids import LLM_SOURCE
from ite_rapa_nui.lexicon.provenance import LexiconRow

SLUG_PATTERN = r"^[a-z0-9][a-z0-9_-]*$"
SourceId = Annotated[str, Field(pattern=SLUG_PATTERN)]


class ReservedSourceIdError(ValueError):
    """Raised when a source row takes the id reserved for AI generated content."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__(f"Source id {LLM_SOURCE!r} is reserved")


class Source(LexiconRow):
    """A dictionary, a database, a page.

    Attributes:
        id: A short slug, for example ``wiktionary-en``; not ``llm``.
        title: Human readable name.
        url: Where it lives.
        license: The license of its content.
        retrieved: The day the data was taken.
        notes: Free text.
    """

    id: SourceId
    title: str = Field(min_length=1)
    url: str | None = None
    license: str = Field(min_length=1)
    retrieved: date | None = None
    notes: str = ""

    @field_validator("id")
    @classmethod
    def _reject_reserved_id(cls, value: str) -> str:
        """Reject the id reserved for AI generated content."""
        if value == LLM_SOURCE:
            raise ReservedSourceIdError
        return value
