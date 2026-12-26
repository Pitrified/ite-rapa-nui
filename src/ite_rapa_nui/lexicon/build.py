"""Build ``web/data/lexicon.json``, the one file the static page loads.

Only ``accepted`` rows are built; ``proposed`` and ``rejected`` rows are left out.
A card is a sense (a lemma on a concept), not a lemma:
the glosses hang on the concept.
A lesson points at cards, sentences and a conversation by id,
and an accepted lesson whose target was not built stops the build.
The build runs the data checker first and writes nothing when it reports errors.

The output is deterministic: sorted keys, rows sorted by id, no ASCII escaping,
a trailing newline.
A test rebuilds from ``data/`` and compares with the committed file.

Run with ``python -m ite_rapa_nui.lexicon.build``.
"""

import json
from pathlib import Path
import sys
import tomllib

from loguru import logger as lg

from ite_rapa_nui.lexicon.check import check_lexicon
from ite_rapa_nui.lexicon.errors import DataError
from ite_rapa_nui.lexicon.errors import DataReferenceError
from ite_rapa_nui.lexicon.gloss import Gloss
from ite_rapa_nui.lexicon.ids import LLM_SOURCE
from ite_rapa_nui.lexicon.load import Lexicon
from ite_rapa_nui.lexicon.load import default_data_fol
from ite_rapa_nui.lexicon.load import load_lexicon
from ite_rapa_nui.lexicon.provenance import Origin
from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.provenance import Status
from ite_rapa_nui.params.env_type import EnvType
from ite_rapa_nui.params.ite_rapa_nui_paths import IteRapaNuiPaths

DATA_LICENSE = "CC BY-SA 4.0"
LANGUAGES = ("en", "es")
MAX_ERRORS_SHOWN = 20

type Json = dict[str, object]


class LexiconBuildError(Exception):
    """Raised when the data has errors, so no JSON is written.

    Attributes:
        errors: The errors the checker reported.
    """

    def __init__(self, errors: list[DataError]) -> None:
        """Build the message.

        Args:
            errors: The errors the checker reported.
        """
        self.errors = errors
        super().__init__(f"Data has {len(errors)} errors, nothing built")


class LessonNotBuiltError(LexiconBuildError):
    """Raised when an accepted lesson points at a row the build did not make.

    The target is a proposed or rejected row, or a sense with no accepted gloss.
    A lesson with a hole would mislead, so this stops the build.
    """

    def __init__(self, errors: list[DataError]) -> None:
        """Build the message, naming the first lessons at fault.

        Args:
            errors: One error per missing target, each at its lesson.
        """
        super().__init__(errors)
        shown = "; ".join(str(error) for error in errors[:5])
        self.args = (
            f"{len(errors)} lesson targets were not built, nothing built: {shown}",
        )


def project_version() -> str:
    """Return the project version, read from ``pyproject.toml``.

    The page shows it, so a reload tells a new build from a cached one.
    It is read from the file, not from the installed package's metadata,
    which only follows a bump after the next ``uv sync``.
    """
    root_fol = IteRapaNuiPaths(env_type=EnvType.from_env_var()).root_fol
    with (root_fol / "pyproject.toml").open("rb") as f:
        return tomllib.load(f)["project"]["version"]


def default_out_path() -> Path:
    """Return the project's ``web/data/lexicon.json``."""
    web_fol = IteRapaNuiPaths(env_type=EnvType.from_env_var()).web_fol
    return web_fol / "data" / "lexicon.json"


def _accepted[RowT: ProvenanceRow](rows: list[RowT]) -> list[RowT]:
    """Return the accepted rows, in file order."""
    return [row for row in rows if row.status is Status.ACCEPTED]


def _shown_sources(rows: list[ProvenanceRow]) -> list[str]:
    """Return the sorted source ids of rows, without the ``llm`` tag."""
    return sorted({src for row in rows for src in row.sources if src != LLM_SOURCE})


def _origin(rows: list[ProvenanceRow]) -> str:
    """Return ``ai_generated`` if any row is, else ``sourced``."""
    if any(row.origin is Origin.AI_GENERATED for row in rows):
        return Origin.AI_GENERATED.value
    return Origin.SOURCED.value


def _gloss_entry(glosses: list[Gloss], language: str) -> Json:
    """Return ``{"lead": text or None, "others": [texts]}`` for one language."""
    in_language = [g for g in glosses if g.language == language]
    lead = next((g.text for g in in_language if g.is_lead), None)
    others = sorted(g.text for g in in_language if not g.is_lead)
    return {"lead": lead, "others": others}


def _build_cards(lexicon: Lexicon) -> tuple[list[Json], dict[str, str]]:
    """Return the cards sorted by id and the card each lemma links to.

    The link of a lemma is the card of its ``is_best`` sense, else its first.
    """
    concepts = {row.id: row for row in _accepted(lexicon.concepts.rows)}
    lemmas = {row.id: row for row in _accepted(lexicon.lemmas.rows)}
    glosses: dict[str, list[Gloss]] = {}
    for gloss in _accepted(lexicon.glosses.rows):
        glosses.setdefault(gloss.concept_id, []).append(gloss)

    cards: list[Json] = []
    link: dict[str, str] = {}
    link_is_best: dict[str, bool] = {}
    for sense in _accepted(lexicon.senses.rows):
        lemma = lemmas.get(sense.lemma_id)
        if lemma is None or sense.concept_id not in concepts:
            continue
        shown = glosses.get(sense.concept_id, [])
        if not shown:
            lg.warning(f"Sense {sense.id} has no accepted gloss, no card built")
            continue
        provenance: list[ProvenanceRow] = [lemma, sense, *shown]
        cards.append(
            {
                "id": sense.id,
                "lemma_id": lemma.id,
                "text": lemma.text,
                "part_of_speech": lemma.part_of_speech,
                "ipa": lemma.ipa,
                "respelling": lemma.respelling,
                "emoji": concepts[sense.concept_id].emoji,
                "glosses": {lang: _gloss_entry(shown, lang) for lang in LANGUAGES},
                "cefr_level": sense.cefr_level,
                "topics": sorted(concepts[sense.concept_id].topics),
                "origin": _origin(provenance),
                "sources": _shown_sources(provenance),
            },
        )
        if lemma.id not in link or (sense.is_best and not link_is_best[lemma.id]):
            link[lemma.id] = sense.id
            link_is_best[lemma.id] = sense.is_best
    cards.sort(key=lambda card: str(card["id"]))
    return cards, link


def _build_sentences(lexicon: Lexicon, link: dict[str, str]) -> list[Json]:
    """Return the accepted sentences sorted by id, each word linked to its card."""
    sentences = [
        {
            "id": row.id,
            "text": row.text,
            "translations": dict(row.translations),
            "lemma_ids": row.lemma_ids,
            "respelling": row.respelling,
            "word_cards": {lid: link[lid] for lid in row.lemma_ids if lid in link},
            "origin": _origin([row]),
        }
        for row in _accepted(lexicon.sentences.rows)
    ]
    sentences.sort(key=lambda sentence: str(sentence["id"]))
    return sentences


def _conversation_level(
    sentences: list[Json],
    levels: dict[str, str | None],
) -> str | None:
    """Return the highest level of the cards a conversation's words link to.

    None when a word has no card or a card has no level: the level is unknown.
    """
    found: list[str] = []
    for sentence in sentences:
        lemma_ids: list[str] = sentence["lemma_ids"]  # type: ignore[assignment]
        word_cards: dict[str, str] = sentence["word_cards"]  # type: ignore[assignment]
        for lemma_id in lemma_ids:
            level = levels.get(word_cards.get(lemma_id, ""))
            if level is None:
                return None
            found.append(level)
    return max(found, default=None)


def _build_conversations(
    lexicon: Lexicon,
    sentences: list[Json],
    levels: dict[str, str | None],
) -> list[Json]:
    """Return the accepted conversations whose sentences were all built."""
    built = {sentence["id"] for sentence in sentences}
    by_id = {str(sentence["id"]): sentence for sentence in sentences}
    conversations: list[Json] = []
    for row in _accepted(lexicon.conversations.rows):
        if any(turn.sentence_id not in built for turn in row.turns):
            lg.warning(f"Conversation {row.id} uses a sentence not built, left out")
            continue
        conversations.append(
            {
                "id": row.id,
                "title": row.title,
                "turns": [
                    {"speaker": turn.speaker, "sentence_id": turn.sentence_id}
                    for turn in row.turns
                ],
                "origin": _origin([row]),
                "cefr_level": _conversation_level(
                    [by_id[turn.sentence_id] for turn in row.turns],
                    levels,
                ),
            },
        )
    conversations.sort(key=lambda conversation: str(conversation["id"]))
    return conversations


def _build_lessons(
    lexicon: Lexicon,
    cards: list[Json],
    sentences: list[Json],
    conversations: list[Json],
) -> list[Json]:
    """Return the accepted lessons sorted by number.

    Raises:
        LessonNotBuiltError: If an item, a covered lesson or an exchange of an
            accepted lesson was not built.
    """
    table = lexicon.lessons
    accepted = [
        (row, line)
        for row, line in zip(table.rows, table.lines, strict=True)
        if row.status is Status.ACCEPTED
    ]
    built_items = {str(row["id"]) for row in [*cards, *sentences]}
    built_lessons = {row.id for row, _ in accepted}
    built_conversations = {str(row["id"]) for row in conversations}
    errors: list[DataError] = []
    for row, line in accepted:
        targets = [
            ("item", row.items, built_items),
            ("covered lesson", row.covers, built_lessons),
            ("exchange", [row.exchange] if row.exchange else [], built_conversations),
        ]
        errors.extend(
            DataReferenceError(
                table.path,
                line,
                row.id,
                f"{what} {ref!r} was not built",
            )
            for what, refs, built in targets
            for ref in refs
            if ref not in built
        )
    if errors:
        raise LessonNotBuiltError(errors)
    accepted.sort(key=lambda pair: pair[0].number)
    return [
        {
            "id": row.id,
            "number": row.number,
            "kind": row.kind.value,
            "title": dict(row.title),
            "emoji": row.emoji,
            "items": row.items,
            "covers": row.covers,
            "exchange": row.exchange,
            "origin": _origin([row]),
        }
        for row, _ in accepted
    ]


def build_lexicon(lexicon: Lexicon) -> Json:
    """Return the page data built from the accepted rows of a lexicon.

    The data is not checked here; ``build`` checks first.

    Args:
        lexicon: The loaded tables.

    Returns:
        A dict with ``app_version``, ``data_license``, ``sources``, ``cards``,
        ``sentences``, ``conversations`` and ``lessons``.

    Raises:
        LessonNotBuiltError: If an accepted lesson points at a row not built.
    """
    cards, link = _build_cards(lexicon)
    sentences = _build_sentences(lexicon, link)
    conversations = _build_conversations(
        lexicon,
        sentences,
        {str(card["id"]): card["cefr_level"] for card in cards},  # type: ignore[misc]
    )
    sources = [
        {"id": row.id, "title": row.title, "url": row.url, "license": row.license}
        for row in sorted(lexicon.sources.rows, key=lambda row: row.id)
    ]
    return {
        "app_version": project_version(),
        "data_license": DATA_LICENSE,
        "sources": sources,
        "cards": cards,
        "sentences": sentences,
        "conversations": conversations,
        "lessons": _build_lessons(lexicon, cards, sentences, conversations),
    }


def dump_lexicon(data: Json) -> str:
    """Return the page data as deterministic JSON text with a trailing newline."""
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def build(data_fol: Path | None = None, out_path: Path | None = None) -> Path:
    """Check the data, then write the page data.

    Args:
        data_fol: The folder holding the tables. Defaults to the project's ``data/``.
        out_path: The file to write. Defaults to ``web/data/lexicon.json``.

    Returns:
        The file written.

    Raises:
        LexiconBuildError: If the checker reports errors; nothing is written.
        LessonNotBuiltError: If an accepted lesson points at a row not built
            (a ``LexiconBuildError``); nothing is written.
    """
    data_fol = default_data_fol() if data_fol is None else data_fol
    out_path = default_out_path() if out_path is None else out_path
    lexicon = load_lexicon(data_fol)
    errors = check_lexicon(lexicon)
    if errors:
        raise LexiconBuildError(errors)
    text = dump_lexicon(build_lexicon(lexicon))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return out_path


def main(data_fol: Path | None = None, out_path: Path | None = None) -> int:
    """Build the page data, print what was written; return the exit code.

    Args:
        data_fol: The folder holding the tables. Defaults to the project's ``data/``.
        out_path: The file to write. Defaults to ``web/data/lexicon.json``.

    Returns:
        0 when the file was written, 1 when the data has errors.
    """
    try:
        path = build(data_fol, out_path)
    except LexiconBuildError as exc:
        sys.stdout.write(f"{exc}\n")
        for error in exc.errors[:MAX_ERRORS_SHOWN]:
            sys.stdout.write(f"  {error}\n")
        if len(exc.errors) > MAX_ERRORS_SHOWN:
            sys.stdout.write(f"  ... and {len(exc.errors) - MAX_ERRORS_SHOWN} more\n")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    sys.stdout.write(
        f"Wrote {path}: {len(data['cards'])} cards, "
        f"{len(data['sentences'])} sentences, "
        f"{len(data['conversations'])} conversations, "
        f"{len(data['lessons'])} lessons\n",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
