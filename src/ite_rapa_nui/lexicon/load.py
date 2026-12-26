"""Load the ``data/<table>.jsonl`` tables, validating each row through its model.

A missing file is an empty table.
A bad line does not stop the load: it is kept as a ``DataRowError``
naming the file and line, so every bad row is reported in one run.
"""

from dataclasses import dataclass
from dataclasses import field
import json
from pathlib import Path

from loguru import logger as lg
from pydantic import ValidationError

from ite_rapa_nui.lexicon.concept import Concept
from ite_rapa_nui.lexicon.conversation import Conversation
from ite_rapa_nui.lexicon.errors import DataRowError
from ite_rapa_nui.lexicon.gloss import Gloss
from ite_rapa_nui.lexicon.lemma import Lemma
from ite_rapa_nui.lexicon.lesson import Lesson
from ite_rapa_nui.lexicon.provenance import LexiconRow
from ite_rapa_nui.lexicon.sense import Sense
from ite_rapa_nui.lexicon.sentence import Sentence
from ite_rapa_nui.lexicon.source import Source
from ite_rapa_nui.params.env_type import EnvType
from ite_rapa_nui.params.ite_rapa_nui_paths import IteRapaNuiPaths


def default_data_fol() -> Path:
    """Return the project's ``data/`` folder from its paths object.

    The paths object is built directly: the params singleton also loads
    the webapp and sample secrets, which a data check does not need.
    """
    return IteRapaNuiPaths(env_type=EnvType.from_env_var()).data_fol


@dataclass
class Table[RowT: LexiconRow]:
    """One loaded table.

    Attributes:
        name: The table name, also the file stem.
        path: The file the rows come from.
        rows: The valid rows, in file order.
        lines: The 1-based line of each row of ``rows``.
        errors: The lines that could not be loaded.
    """

    name: str
    path: Path
    rows: list[RowT] = field(default_factory=list)
    lines: list[int] = field(default_factory=list)
    errors: list[DataRowError] = field(default_factory=list)


@dataclass
class Lexicon:
    """All the tables of the data folder."""

    sources: Table[Source]
    concepts: Table[Concept]
    lemmas: Table[Lemma]
    senses: Table[Sense]
    glosses: Table[Gloss]
    sentences: Table[Sentence]
    conversations: Table[Conversation]
    lessons: Table[Lesson]

    def tables(self) -> list[Table]:
        """Return every table, in dependency order."""
        return [
            self.sources,
            self.concepts,
            self.lemmas,
            self.senses,
            self.glosses,
            self.sentences,
            self.conversations,
            self.lessons,
        ]

    def row_errors(self) -> list[DataRowError]:
        """Return the load errors of every table."""
        return [error for table in self.tables() for error in table.errors]


def _row_id(raw: object) -> str | None:
    """Return the id of a raw JSON row, if it has a string one."""
    if isinstance(raw, dict) and isinstance(raw.get("id"), str):
        return raw["id"]
    return None


def _summarize(error: ValidationError) -> str:
    """Return a validation error as ``field: message; field: message``."""
    parts = []
    for detail in error.errors(include_url=False):
        loc = ".".join(str(item) for item in detail["loc"])
        parts.append(f"{loc}: {detail['msg']}" if loc else detail["msg"])
    return "; ".join(parts)


def load_table[RowT: LexiconRow](path: Path, model: type[RowT]) -> Table[RowT]:
    """Read one JSONL file into a table; a missing file is an empty table.

    Args:
        path: The ``<table>.jsonl`` file.
        model: The row model each line is validated through.
    """
    table = Table[RowT](name=path.stem, path=path)
    if not path.exists():
        return table
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as exc:
                table.errors.append(
                    DataRowError(path, line_no, None, f"invalid JSON: {exc}"),
                )
                continue
            try:
                row = model.model_validate(raw)
            except ValidationError as exc:
                table.errors.append(
                    DataRowError(path, line_no, _row_id(raw), _summarize(exc)),
                )
                continue
            table.rows.append(row)
            table.lines.append(line_no)
    return table


def load_lexicon(data_fol: Path | None = None) -> Lexicon:
    """Load every table of a data folder.

    Args:
        data_fol: The folder holding the ``.jsonl`` files.
            Defaults to the project's ``data/``.
    """
    data_fol = default_data_fol() if data_fol is None else data_fol
    lg.debug(f"Loading the lexicon from {data_fol}")
    return Lexicon(
        sources=load_table(data_fol / "sources.jsonl", Source),
        concepts=load_table(data_fol / "concepts.jsonl", Concept),
        lemmas=load_table(data_fol / "lemmas.jsonl", Lemma),
        senses=load_table(data_fol / "senses.jsonl", Sense),
        glosses=load_table(data_fol / "glosses.jsonl", Gloss),
        sentences=load_table(data_fol / "sentences.jsonl", Sentence),
        conversations=load_table(data_fol / "conversations.jsonl", Conversation),
        lessons=load_table(data_fol / "lessons.jsonl", Lesson),
    )
