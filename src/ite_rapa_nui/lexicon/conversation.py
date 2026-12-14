"""The ``Conversation`` row: an ordered dialogue made of sentences."""

from typing import Annotated

from pydantic import Field

from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.provenance import StrictModel

ConversationId = Annotated[str, Field(pattern=r"^v__[a-z0-9_-]+$")]


class Turn(StrictModel):
    """One line of a dialogue.

    Attributes:
        speaker: Who speaks, for example ``A``.
        sentence_id: The sentence they say.
    """

    speaker: str = Field(min_length=1)
    sentence_id: str = Field(min_length=1)


class Conversation(ProvenanceRow):
    """A short dialogue.

    Attributes:
        id: A readable slug, ``v__greeting``.
        title: A label for the dialogue.
        turns: The lines, in order.
    """

    id: ConversationId
    title: str = Field(min_length=1)
    turns: list[Turn] = Field(min_length=1)
