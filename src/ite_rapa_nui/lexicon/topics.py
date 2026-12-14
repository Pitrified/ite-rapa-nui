"""The learner topics a concept may carry, and the CEFR levels a sense may carry.

The topics are lang-tools' 26 (its curated ``topics.json`` vocabulary),
plus ``culture``, ite's own: the island's history, legends, ceremonies,
moai and ahu, which lang-tools has no place for.
A topic belongs to a meaning, so it sits on the concept;
a lemma's topics are derived from its senses by the build, never stored.

The CEFR levels follow ite's own rubric for a Rapa Nui learner,
described in ``docs/guides/data_model.md``; every level is an estimate.
"""

from enum import StrEnum

LANG_TOOLS_TOPICS = frozenset(
    {
        "activities",
        "animals",
        "art",
        "body",
        "communication",
        "emotions",
        "events",
        "food",
        "materials",
        "medical",
        "money",
        "movement",
        "music",
        "nature",
        "numbers",
        "objects",
        "people",
        "places",
        "plants",
        "senses",
        "shapes",
        "society",
        "sports",
        "thinking",
        "time",
        "weather",
    },
)
"""lang-tools' learner topic vocabulary."""

ITE_TOPICS = frozenset({"culture"})
"""Topics of ite's own, beyond lang-tools'."""

TOPICS = LANG_TOOLS_TOPICS | ITE_TOPICS
"""Every topic a concept may carry."""


class CefrLevel(StrEnum):
    """A CEFR band, ``A1`` (first words) to ``C2`` (legends and ritual)."""

    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class UnknownTopicError(ValueError):
    """Raised when a concept carries a topic outside the vocabulary."""

    def __init__(self, topic: str) -> None:
        """Build the message.

        Args:
            topic: The unknown topic.
        """
        self.topic = topic
        super().__init__(f"unknown topic {topic!r}")


class StoredLemmaTopicsError(ValueError):
    """Raised when a lemma stores topics, which the build derives from its senses."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("lemma topics are derived from its concepts, not stored")
