"""Named errors of the data checks.

The loader and the checker collect these instead of raising on the first one,
so ``make data-check`` can report every problem in one run.
"""

from pathlib import Path


class DataError(Exception):
    """Base of the data errors: a problem at a file, a line and a row id.

    Attributes:
        path: The table file the problem is in.
        line: The 1-based line of the row in that file, 0 if not a row.
        row_id: The id of the row, ``None`` if it has none (a bad JSON line).
        reason: What is wrong.
    """

    def __init__(
        self,
        path: Path,
        line: int,
        row_id: str | None,
        reason: str,
    ) -> None:
        """Build the message as ``file:line [id]: reason``.

        Args:
            path: The table file.
            line: The 1-based line of the row.
            row_id: The id of the row, if it has one.
            reason: What is wrong.
        """
        self.path = path
        self.line = line
        self.row_id = row_id
        self.reason = reason
        where = f"{path}:{line}"
        if row_id is not None:
            where += f" [{row_id}]"
        super().__init__(f"{where}: {reason}")


class DataRowError(DataError):
    """A row is wrong on its own: bad JSON, fails its model, or has a wrong id."""


class DataReferenceError(DataError):
    """A row is wrong against other rows: duplicate id, dangling reference, leads."""
