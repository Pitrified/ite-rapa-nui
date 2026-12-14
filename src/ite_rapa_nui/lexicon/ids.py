"""Id and normalization functions, the same as lang-tools' ones.

lang-tools is not a dependency, so the few lines each function needs are
reimplemented here.
A test pins them to values computed with lang-tools' own code,
so a row written here keeps its id when lang-tools loads it.
"""

import hashlib
import re
import unicodedata

CONCEPT_ID_RE = re.compile(r"^c__[a-z0-9-]+__[0-9a-f]{12}$")
"""Shape of a concept id: ``c__{slug}__{12 hex}``."""

LLM_SOURCE = "llm"
"""Reserved entry of ``sources`` marking AI generated content; not a source row."""


class EmptyConceptSlugError(ValueError):
    """Raised when a concept id is built from an empty slug."""

    def __init__(self) -> None:
        """Build the message."""
        super().__init__("Concept slug must not be empty")


def _sha1_hex(value: str) -> str:
    """Return the sha1 hex digest of a string."""
    return hashlib.sha1(value.encode(), usedforsecurity=False).hexdigest()


def lemma_id(text: str, language: str) -> str:
    """Return the id of a lemma: ``sha1("{language}::{NFC text}")[:16]``.

    Args:
        text: The lemma text.
        language: The language code, for example ``rap``.
    """
    nfc = unicodedata.normalize("NFC", text).strip()
    return _sha1_hex(f"{language.lower()}::{nfc}")[:16]


def concept_hash(source_key: str) -> str:
    """Return the hash half of a concept id: ``sha1(source_key)[:12]``.

    Args:
        source_key: The stable key of the concept, such as ``ili::i35545``
            or ``manual:house-rap``.
    """
    return _sha1_hex(source_key)[:12]


def concept_id(slug: str, source_key: str) -> str:
    """Return the id of a concept: ``c__{slug}__{sha1(source_key)[:12]}``.

    Args:
        slug: A readable label, lowercase letters, digits and hyphens.
        source_key: The stable key of the concept.

    Raises:
        EmptyConceptSlugError: If the slug is empty.
    """
    slug = slug.strip()
    if not slug:
        raise EmptyConceptSlugError
    return f"c__{slug}__{concept_hash(source_key)}"


def sense_id(lemma_id_: str, concept_id_: str) -> str:
    """Return the id of a sense: ``sha1("{lemma_id}::{concept_id}")[:16]``.

    Args:
        lemma_id_: The id of the lemma.
        concept_id_: The id of the concept.
    """
    return _sha1_hex(f"{lemma_id_}::{concept_id_}")[:16]


def gloss_id(concept_id_: str, language: str, text: str) -> str:
    """Return the id of a gloss: ``sha1("{concept_id}::{language}::{NFC text}")[:16]``.

    Unlike the others this one is ite's own: lang-tools has no gloss table.

    Args:
        concept_id_: The id of the concept the gloss describes.
        language: The gloss language, ``en`` or ``es``.
        text: The gloss text.
    """
    nfc = unicodedata.normalize("NFC", text)
    return _sha1_hex(f"{concept_id_}::{language}::{nfc}")[:16]


def normalize_text(text: str) -> str:
    """Strip combining marks and lowercase, as lang-tools' ``normalize``.

    The glottal stop (U+02BB) is a letter, not a combining mark, so it stays;
    macrons are stripped.

    Args:
        text: The text to normalize.
    """
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()
