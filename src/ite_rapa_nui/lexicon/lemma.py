"""The ``Lemma`` row: a Rapa Nui word in its standard spelling."""

from enum import StrEnum
from typing import Literal
from typing import Self

from pydantic import Field
from pydantic import field_validator
from pydantic import model_validator

from ite_rapa_nui.lexicon.ids import normalize_text
from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.provenance import StrictModel
from ite_rapa_nui.lexicon.spelling import require_standard
from ite_rapa_nui.lexicon.topics import StoredLemmaTopicsError


class PartOfSpeech(StrEnum):
    """Word classes: lang-tools' four, plus those Rapa Nui grammar leans on."""

    NOUN = "noun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    ADVERB = "adverb"
    PRONOUN = "pronoun"
    NUMERAL = "numeral"
    PARTICLE = "particle"
    PREPOSITION = "preposition"
    DETERMINER = "determiner"
    CONJUNCTION = "conjunction"
    INTERJECTION = "interjection"
    PROPER_NOUN = "proper noun"


class LemmaExample(StrictModel):
    """An example sentence on a lemma, lang-tools' ``LemmaExample``.

    Attributes:
        sentence: The sentence in Rapa Nui.
        translation: Its translation.
    """

    sentence: str = Field(min_length=1)
    translation: str | None = None


class Variant(StrictModel):
    """A form of the word as one source spells it.

    Attributes:
        form: The source's spelling, kept as found.
        source: The id of the source that spells it so.
    """

    form: str = Field(min_length=1)
    source: str = Field(min_length=1)


class Lemma(ProvenanceRow):
    """A word, in lang-tools' shape plus ite's additions.

    Attributes:
        id: ``sha1("rap::{NFC text}")[:16]``.
        text: The standard spelling.
        language: Always ``rap``.
        normalized: Accents stripped and lowercased; filled from ``text`` when blank.
        part_of_speech: The word class.
        topics: Always empty: the build derives a lemma's topics from its concepts.
        examples: Example sentences with a translation.
        variants: The source spellings the standard form came from.
        ipa: The pronunciation in IPA.
        respelling: A pronunciation for English readers, such as ``ee-oh-RAH-na``.
            Always written by a model, so the page labels it AI generated
            whatever the row's origin.
    """

    text: str = Field(min_length=1)
    language: Literal["rap"] = "rap"
    normalized: str = ""
    part_of_speech: PartOfSpeech | None = None
    topics: list[str] = Field(default_factory=list)
    examples: list[LemmaExample] = Field(default_factory=list)
    variants: list[Variant] = Field(default_factory=list)
    ipa: str | None = None
    respelling: str | None = Field(default=None, min_length=1)

    @field_validator("topics")
    @classmethod
    def _no_stored_topics(cls, value: list[str]) -> list[str]:
        """Reject stored topics, which belong on the concepts."""
        if value:
            raise StoredLemmaTopicsError
        return value

    @field_validator("text")
    @classmethod
    def _require_standard_text(cls, value: str) -> str:
        """Reject a text outside the standard spelling; variants are not checked."""
        return require_standard(value)

    @model_validator(mode="after")
    def _fill_normalized(self) -> Self:
        """Fill ``normalized`` from ``text`` when blank."""
        if not self.normalized:
            self.normalized = normalize_text(self.text)
        return self
