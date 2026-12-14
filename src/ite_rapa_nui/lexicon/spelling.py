"""The standard Rapa Nui spelling as code.

The standard writes the glottal stop as ʻ (U+02BB), long vowels with
precomposed macron vowels, and the velar nasal as ŋ (U+014B).
``to_standard`` maps the marks a source wrote differently;
it never invents a glottal stop or a macron a source left out,
and never strips a letter it does not know.
``is_standard`` tells whether a form is spelled with the standard alphabet only.
"""

import unicodedata

GLOTTAL_STOP = "ʻ"
"""The standard glottal stop, ʻ."""

_GLOTTAL_VARIANTS = ("ꞌ", "'", "’", "ʔ")  # noqa: RUF001
"""Marks sources use for the glottal stop: U+A78C, apostrophe, U+2019, U+0294."""

_NG_TO_ENG = (("ng", "ŋ"), ("Ng", "Ŋ"), ("NG", "Ŋ"))

_VOWELS = "aeiouāēīōū"
_CONSONANTS = "hkmnŋprtv"
_LETTERS = _VOWELS + _CONSONANTS
STANDARD_ALPHABET = frozenset(
    _LETTERS + _LETTERS.upper() + GLOTTAL_STOP + " -",
)
"""Characters of a standard form: the letters in both cases, ʻ, space and hyphen."""

SENTENCE_PUNCTUATION = frozenset(".,?!")
"""Punctuation a sentence allows on top of the standard alphabet."""


class NonStandardSpellingError(ValueError):
    """Raised when a field that must be in the standard spelling is not."""

    def __init__(self, text: str, bad: str) -> None:
        """Build the message.

        Args:
            text: The text that was checked.
            bad: The characters of it outside the standard alphabet.
        """
        self.text = text
        self.bad = bad
        shown = ", ".join(f"{ch!r} (U+{ord(ch):04X})" for ch in bad)
        super().__init__(f"{text!r} is not in the standard spelling: {shown}")


def to_standard(form: str) -> str:
    """Map the marks a source wrote to the standard spelling.

    Maps U+A78C, apostrophe, U+2019, U+0294 and ʻ itself to ʻ, ng to ŋ (Ng and NG to Ŋ),
    and composes a vowel plus combining macron (NFC).
    Nothing else is touched.

    Args:
        form: The form as a source spells it.
    """
    out = unicodedata.normalize("NFC", form)
    for mark in _GLOTTAL_VARIANTS:
        out = out.replace(mark, GLOTTAL_STOP)
    for ng, eng in _NG_TO_ENG:
        out = out.replace(ng, eng)
    return out


def non_standard_chars(text: str, *, punctuation: bool = False) -> str:
    """Return the characters of ``text`` outside the standard alphabet, in order.

    Args:
        text: The text to check; it is taken as NFC.
        punctuation: Also allow ``. , ? !``, for sentences.
    """
    allowed = STANDARD_ALPHABET
    if punctuation:
        allowed = allowed | SENTENCE_PUNCTUATION
    return "".join(ch for ch in unicodedata.normalize("NFC", text) if ch not in allowed)


def is_standard(text: str, *, punctuation: bool = False) -> bool:
    """Return whether ``text`` uses the standard alphabet only.

    Args:
        text: The text to check; it is taken as NFC.
        punctuation: Also allow ``. , ? !``, for sentences.
    """
    return not non_standard_chars(text, punctuation=punctuation)


def require_standard(text: str, *, punctuation: bool = False) -> str:
    """Return ``text`` if it is standard.

    Args:
        text: The text to check.
        punctuation: Also allow ``. , ? !``, for sentences.

    Raises:
        NonStandardSpellingError: If a character is outside the alphabet.
    """
    bad = non_standard_chars(text, punctuation=punctuation)
    if bad:
        raise NonStandardSpellingError(text, bad)
    return text
