"""The ``Concept`` row: a language-independent unit of meaning."""

from pydantic import Field
from pydantic import field_validator

from ite_rapa_nui.lexicon.ids import CONCEPT_ID_RE
from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.topics import TOPICS
from ite_rapa_nui.lexicon.topics import UnknownTopicError


class InvalidConceptIdError(ValueError):
    """Raised when a concept id is not of the form ``c__{slug}__{12 hex}``."""

    def __init__(self, value: str) -> None:
        """Build the message.

        Args:
            value: The offending id.
        """
        self.value = value
        super().__init__(
            f"Concept id is not well-formed (expected c__<slug>__<12 hex>): {value!r}",
        )


class Concept(ProvenanceRow):
    """A meaning shared by words, in lang-tools' shape plus ite's additions.

    Attributes:
        id: ``c__{slug}__{sha1(source_key)[:12]}``.
        source_key: The key hashed into the id, ``ili::i35545`` or
            ``manual:moai``; ``None`` when a lang-tools id was taken as given
            and its key could not be recovered (the checker then cannot
            verify the hash).
        concepticon_id: The Concepticon concept set, if any.
        definitions: Per-language dictionary definition.
        definition_sources: Per-language origin of a definition that does not
            come from the concept's own source, for example ``{"es": "llm"}``.
        lexfile: Coarse WordNet class, for example ``noun.artifact``.
        examples: Per-language example sentences of the meaning.
        topics: Learner topics of the meaning, from the topic vocabulary.
        emoji: A picture for the meaning, shown on a lesson card.
    """

    source_key: str | None = None
    concepticon_id: str | None = None
    definitions: dict[str, str] = Field(default_factory=dict)
    definition_sources: dict[str, str] = Field(default_factory=dict)
    lexfile: str | None = None
    examples: dict[str, list[str]] = Field(default_factory=dict)
    topics: list[str] = Field(default_factory=list)
    emoji: str | None = Field(default=None, min_length=1)

    @field_validator("id")
    @classmethod
    def _check_id_shape(cls, value: str) -> str:
        """Reject an id that does not have the concept id shape."""
        if not CONCEPT_ID_RE.match(value):
            raise InvalidConceptIdError(value)
        return value

    @field_validator("topics")
    @classmethod
    def _check_topics(cls, value: list[str]) -> list[str]:
        """Reject a topic outside the vocabulary."""
        for topic in value:
            if topic not in TOPICS:
                raise UnknownTopicError(topic)
        return value
