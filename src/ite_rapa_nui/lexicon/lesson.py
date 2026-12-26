"""The ``Lesson`` row: a step of the beginner lesson page."""

from enum import StrEnum
from typing import Annotated
from typing import Self

from pydantic import Field
from pydantic import field_validator
from pydantic import model_validator

from ite_rapa_nui.lexicon.gloss import GlossLanguage
from ite_rapa_nui.lexicon.provenance import ProvenanceRow

LessonId = Annotated[str, Field(pattern=r"^l__[a-z0-9_-]+$")]


class LessonKind(StrEnum):
    """What a lesson is: teaching new items, or mixing earlier lessons."""

    LESSON = "lesson"
    REVIEW = "review"


class BlankTitleError(ValueError):
    """Raised when a lesson title is blank."""

    def __init__(self, language: str) -> None:
        """Build the message.

        Args:
            language: The language of the blank title.
        """
        self.language = language
        super().__init__(f"Title in {language!r} is blank")


class LessonWithoutItemsError(ValueError):
    """Raised when a ``lesson`` teaches nothing."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("A lesson needs at least one item")


class LessonWithCoversError(ValueError):
    """Raised when a ``lesson`` names lessons to cover, which only a review does."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("A lesson must not have covers; only a review does")


class ReviewWithItemsError(ValueError):
    """Raised when a ``review`` lists items, which only a lesson does."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("A review must not have items; it mixes the lessons it covers")


class ReviewWithoutCoversError(ValueError):
    """Raised when a ``review`` covers no lesson."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("A review needs at least one lesson in covers")


class Lesson(ProvenanceRow):
    """A lesson, or a review of earlier lessons.

    A lesson points at the senses and sentences it teaches by id;
    the built JSON already carries them, so nothing is copied.

    Attributes:
        id: A readable slug, ``l__greetings``.
        number: The position in the course, from 1, with no gap or repeat.
        kind: ``lesson`` or ``review``.
        title: ``{"en": ..., "es": ...}``, no blank value.
        emoji: A picture for the lesson.
        items: Sense ids and sentence ids in teaching order; a review has none.
        covers: The ids of the lessons a review mixes; a lesson has none.
        exchange: The id of the conversation that closes the lesson.
    """

    id: LessonId
    number: int = Field(ge=1)
    kind: LessonKind
    title: dict[GlossLanguage, str]
    emoji: str | None = Field(default=None, min_length=1)
    items: list[str] = Field(default_factory=list)
    covers: list[str] = Field(default_factory=list)
    exchange: str | None = Field(default=None, min_length=1)

    @field_validator("title")
    @classmethod
    def _reject_blank_title(
        cls,
        value: dict[GlossLanguage, str],
    ) -> dict[GlossLanguage, str]:
        """Reject a title that is blank."""
        for language, title in value.items():
            if not title.strip():
                raise BlankTitleError(language)
        return value

    @model_validator(mode="after")
    def _check_kind_fields(self) -> Self:
        """Check that items and covers fit the kind."""
        if self.kind is LessonKind.LESSON:
            if not self.items:
                raise LessonWithoutItemsError
            if self.covers:
                raise LessonWithCoversError
        else:
            if self.items:
                raise ReviewWithItemsError
            if not self.covers:
                raise ReviewWithoutCoversError
        return self
