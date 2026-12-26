"""Merge a reviewed curation batch into the ``data/`` tables.

A batch is a JSON file holding new rows per table::

    {"batch": "...", "rows": {"concepts": [...], "lemmas": [...],
     "senses": [...], "glosses": [...], "sentences": [...],
     "conversations": [...], "lessons": [...]}, "notes": [...]}

Every row is validated through its model first.
A row whose id is already in its table is skipped when it is the same row,
and refused when it differs: a batch never overwrites earlier rows.
New rows are appended after the existing ones, which keep their order and text.
The merged tables are checked with the data checker in a scratch folder,
and the data folder is written only when the check passes.

Run with ``python scripts/add_rows.py <batch.json>``.
"""

from dataclasses import dataclass
from dataclasses import field
import json
from pathlib import Path
import shutil
import tempfile

from pydantic import BaseModel
from pydantic import ValidationError

from ite_rapa_nui.lexicon.check import check_lexicon
from ite_rapa_nui.lexicon.concept import Concept
from ite_rapa_nui.lexicon.conversation import Conversation
from ite_rapa_nui.lexicon.errors import DataError
from ite_rapa_nui.lexicon.gloss import Gloss
from ite_rapa_nui.lexicon.lemma import Lemma
from ite_rapa_nui.lexicon.lesson import Lesson
from ite_rapa_nui.lexicon.load import default_data_fol
from ite_rapa_nui.lexicon.load import load_lexicon
from ite_rapa_nui.lexicon.sense import Sense
from ite_rapa_nui.lexicon.sentence import Sentence

MERGED_TABLES: dict[str, type[BaseModel]] = {
    "concepts": Concept,
    "lemmas": Lemma,
    "senses": Sense,
    "glosses": Gloss,
    "sentences": Sentence,
    "conversations": Conversation,
    "lessons": Lesson,
}
"""The tables a batch may add to, in dependency order."""


class BatchRowError(Exception):
    """Raised when a batch row fails its model; nothing is written."""

    def __init__(self, table: str, index: int, reason: str) -> None:
        """Build the message.

        Args:
            table: The table the row is for.
            index: The 0-based position of the row in the batch's list.
            reason: What is wrong.
        """
        super().__init__(f"batch {table}[{index}]: {reason}")


class UnknownBatchTableError(Exception):
    """Raised when a batch holds rows for a table it may not add to."""

    def __init__(self, table: str) -> None:
        """Build the message.

        Args:
            table: The table name.
        """
        super().__init__(f"batch rows for {table!r}: only {sorted(MERGED_TABLES)}")


class ConflictingRowError(Exception):
    """Raised when a batch row reuses an existing id with different content."""

    def __init__(self, table: str, row_id: str) -> None:
        """Build the message.

        Args:
            table: The table name.
            row_id: The id both rows carry.
        """
        super().__init__(f"{table} [{row_id}]: already in the data with other content")


class MergeCheckError(Exception):
    """Raised when the merged tables fail the data checker; nothing is written.

    Attributes:
        errors: The errors the checker reported on the merged tables.
    """

    def __init__(self, errors: list[DataError]) -> None:
        """Build the message.

        Args:
            errors: The checker's errors.
        """
        self.errors = errors
        shown = "; ".join(str(error) for error in errors[:5])
        super().__init__(f"merged data has {len(errors)} errors: {shown}")


@dataclass
class MergeReport:
    """What a merge added and skipped, per table.

    Attributes:
        added: The number of new rows per table.
        unchanged: The number of rows already in the data, identical, per table.
    """

    added: dict[str, int] = field(default_factory=dict)
    unchanged: dict[str, int] = field(default_factory=dict)


def _dump(row: dict) -> str:
    """Return one table line for a row."""
    return json.dumps(row, ensure_ascii=False) + "\n"


def _existing(path: Path, model: type[BaseModel]) -> dict[str, dict]:
    """Return the rows of a table file by id, as their model dumps."""
    if not path.exists():
        return {}
    rows: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = model.model_validate_json(line)
            rows[row.id] = row.model_dump(mode="json")  # type: ignore[attr-defined]
    return rows


def merge_batch(
    batch: dict,
    data_fol: Path | None = None,
    *,
    write: bool = True,
) -> MergeReport:
    """Merge a batch's rows into the data folder.

    Args:
        batch: The parsed batch file.
        data_fol: The folder holding the tables. Defaults to the project's ``data/``.
        write: Write the merged tables; with False, check only (a dry run).

    Returns:
        What was added and what was already there.

    Raises:
        UnknownBatchTableError: If the batch has rows for another table.
        BatchRowError: If a row fails its model.
        ConflictingRowError: If a row reuses an existing id with other content.
        MergeCheckError: If the merged tables fail the data checker.
    """
    data_fol = default_data_fol() if data_fol is None else data_fol
    batch_rows: dict[str, list] = batch.get("rows", {})
    for table in batch_rows:
        if table not in MERGED_TABLES:
            raise UnknownBatchTableError(table)

    report = MergeReport()
    new_lines: dict[str, list[str]] = {}
    for table, model in MERGED_TABLES.items():
        existing = _existing(data_fol / f"{table}.jsonl", model)
        lines, unchanged = _table_lines(
            table, model, existing, batch_rows.get(table, [])
        )
        new_lines[table] = lines
        report.added[table] = len(lines)
        report.unchanged[table] = unchanged
    _check_and_write(data_fol, new_lines, write=write)
    return report


def _table_lines(
    table: str,
    model: type[BaseModel],
    existing: dict[str, dict],
    raws: list,
) -> tuple[list[str], int]:
    """Return the new lines for one table and how many rows were already there.

    Raises:
        BatchRowError: If a row fails its model.
        ConflictingRowError: If a row reuses an existing id with other content.
    """
    seen: dict[str, dict] = {}
    lines: list[str] = []
    unchanged = 0
    for index, raw in enumerate(raws):
        try:
            row = model.model_validate(raw).model_dump(mode="json")
        except ValidationError as exc:
            raise BatchRowError(table, index, str(exc)) from exc
        known = existing.get(row["id"], seen.get(row["id"]))
        if known is not None:
            if known != row:
                raise ConflictingRowError(table, row["id"])
            unchanged += 1
            continue
        seen[row["id"]] = row
        lines.append(_dump(row))
    return lines, unchanged


def _check_and_write(
    data_fol: Path,
    new_lines: dict[str, list[str]],
    *,
    write: bool,
) -> None:
    """Check the merged tables in a scratch folder, then write them if asked.

    Raises:
        MergeCheckError: If the merged tables fail the data checker.
    """
    with tempfile.TemporaryDirectory() as scratch:
        scratch_fol = Path(scratch)
        for path in data_fol.glob("*.jsonl"):
            shutil.copy(path, scratch_fol / path.name)
        for table, lines in new_lines.items():
            _append(scratch_fol / f"{table}.jsonl", lines)
        errors = check_lexicon(load_lexicon(scratch_fol))
        if errors:
            raise MergeCheckError(errors)
        if write:
            for table in MERGED_TABLES:
                shutil.copy(scratch_fol / f"{table}.jsonl", data_fol / f"{table}.jsonl")


def _append(path: Path, lines: list[str]) -> None:
    """Append lines to a table file, creating it, keeping its existing text."""
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_text(text + "".join(lines), encoding="utf-8")
