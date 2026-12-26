"""The ``Sentence`` row: a Rapa Nui sentence with translations."""

from typing import Annotated

from pydantic import Field
from pydantic import field_validator

from ite_rapa_nui.lexicon.gloss import GlossLanguage
from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.spelling import require_standard

SentenceId = Annotated[str, Field(pattern=r"^s__[a-z0-9_-]+$")]


class EmptyTranslationError(ValueError):
    """Raised when a translation is blank."""

    def __init__(self, language: str) -> None:
        """Build the message.

        Args:
            language: The language of the blank translation.
        """
        self.language = language
        super().__init__(f"Translation into {language!r} is blank")


class Sentence(ProvenanceRow):
    """A sentence, so a drill can point back to the vocabulary.

    Attributes:
        id: A readable slug, ``s__iorana``.
        text: The sentence in the standard spelling.
        translations: ``{"en": ..., "es": ...}``.
        lemma_ids: The lemmas it uses, in order.
        respelling: A pronunciation for English readers; always written by a
            model, so the page labels it AI generated whatever the row's origin.
    """

    id: SentenceId
    text: str = Field(min_length=1)
    translations: dict[GlossLanguage, str] = Field(default_factory=dict)
    lemma_ids: list[str] = Field(default_factory=list)
    respelling: str | None = Field(default=None, min_length=1)

    @field_validator("text")
    @classmethod
    def _require_standard_text(cls, value: str) -> str:
        """Reject a text outside the standard spelling, punctuation allowed."""
        return require_standard(value, punctuation=True)

    @field_validator("translations")
    @classmethod
    def _reject_blank_translation(
        cls,
        value: dict[GlossLanguage, str],
    ) -> dict[GlossLanguage, str]:
        """Reject a translation that is blank."""
        for language, translation in value.items():
            if not translation.strip():
                raise EmptyTranslationError(language)
        return value
