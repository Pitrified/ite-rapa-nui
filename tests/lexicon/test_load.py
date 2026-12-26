"""Test the loader: missing files, bad lines, the real data folder."""

from collections.abc import Callable
from pathlib import Path

from ite_rapa_nui.lexicon.check import check_lexicon
from ite_rapa_nui.lexicon.errors import DataRowError
from ite_rapa_nui.lexicon.load import default_data_fol
from ite_rapa_nui.lexicon.load import load_lexicon
from ite_rapa_nui.lexicon.source import Source


def test_missing_files_are_empty_tables(tmp_path: Path) -> None:
    """A folder with no files loads as seven empty tables."""
    lexicon = load_lexicon(tmp_path)
    assert [len(table.rows) for table in lexicon.tables()] == [0] * 8
    assert lexicon.row_errors() == []


def test_valid_rows_load(rows: dict, write_data: Callable) -> None:
    """The valid fixture rows load without errors, with their line numbers."""
    lexicon = load_lexicon(write_data(rows))
    assert [table.name for table in lexicon.tables()] == [
        "sources",
        "concepts",
        "lemmas",
        "senses",
        "glosses",
        "sentences",
        "conversations",
        "lessons",
    ]
    assert len(lexicon.glosses.rows) == 2
    assert lexicon.glosses.lines == [1, 2]
    assert lexicon.row_errors() == []


def test_bad_json_line_names_file_and_line(tmp_path: Path) -> None:
    """A line that is not JSON is reported with its file and 1-based line."""
    path = tmp_path / "sources.jsonl"
    good = '{"id": "a", "title": "A", "license": "L"}'
    path.write_text(f"{good}\n\n{{not json\n", encoding="utf-8")
    lexicon = load_lexicon(tmp_path)
    assert len(lexicon.sources.rows) == 1
    (error,) = lexicon.row_errors()
    assert isinstance(error, DataRowError)
    assert error.path == path
    assert error.line == 3
    assert error.row_id is None
    assert "invalid JSON" in str(error)
    assert f"{path}:3" in str(error)


def test_invalid_row_names_file_line_and_id(tmp_path: Path) -> None:
    """A row failing its model is reported with file, line, id and the field."""
    path = tmp_path / "sources.jsonl"
    path.write_text('{"id": "a", "title": "A"}\n', encoding="utf-8")
    (error,) = load_lexicon(tmp_path).row_errors()
    assert error.path == path
    assert error.line == 1
    assert error.row_id == "a"
    assert "license" in error.reason


def test_non_object_line_is_a_row_error(tmp_path: Path) -> None:
    """A JSON line that is not an object is reported, not raised."""
    (tmp_path / "sources.jsonl").write_text("[1, 2]\n", encoding="utf-8")
    (error,) = load_lexicon(tmp_path).row_errors()
    assert error.line == 1
    assert error.row_id is None


def test_load_table_row_type(rows: dict, write_data: Callable) -> None:
    """Rows come back as the model of their table."""
    lexicon = load_lexicon(write_data(rows))
    assert isinstance(lexicon.sources.rows[0], Source)


def test_real_data_folder_is_valid() -> None:
    """The project's data/ loads and passes every check; empty tables pass."""
    assert default_data_fol().name == "data"
    assert check_lexicon(load_lexicon()) == []
