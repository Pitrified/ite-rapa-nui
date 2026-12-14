"""Cross-row checks of the data tables, and the ``make data-check`` entry point.

Run with ``python -m ite_rapa_nui.lexicon.check``.
"""

from collections.abc import Callable
from pathlib import Path
import sys

from ite_rapa_nui.lexicon.concept import Concept
from ite_rapa_nui.lexicon.errors import DataError
from ite_rapa_nui.lexicon.errors import DataReferenceError
from ite_rapa_nui.lexicon.errors import DataRowError
from ite_rapa_nui.lexicon.gloss import Gloss
from ite_rapa_nui.lexicon.ids import LLM_SOURCE
from ite_rapa_nui.lexicon.ids import concept_hash
from ite_rapa_nui.lexicon.ids import gloss_id
from ite_rapa_nui.lexicon.ids import lemma_id
from ite_rapa_nui.lexicon.ids import sense_id
from ite_rapa_nui.lexicon.lemma import Lemma
from ite_rapa_nui.lexicon.load import Lexicon
from ite_rapa_nui.lexicon.load import Table
from ite_rapa_nui.lexicon.load import load_lexicon
from ite_rapa_nui.lexicon.provenance import LexiconRow
from ite_rapa_nui.lexicon.provenance import ProvenanceRow
from ite_rapa_nui.lexicon.provenance import Status

MAX_ERRORS_SHOWN = 20


def _duplicate_ids(table: Table) -> list[DataError]:
    """Report each row whose id an earlier row of the table already has."""
    errors: list[DataError] = []
    first_line: dict[str, int] = {}
    for row, line in zip(table.rows, table.lines, strict=True):
        if row.id in first_line:
            reason = f"duplicate id, first at line {first_line[row.id]}"
            errors.append(DataReferenceError(table.path, line, row.id, reason))
        else:
            first_line[row.id] = line
    return errors


def _stored_ids[RowT: LexiconRow](
    table: Table[RowT],
    compute: Callable[[RowT], str],
) -> list[DataError]:
    """Report each row whose stored id differs from the recomputed one."""
    errors: list[DataError] = []
    for row, line in zip(table.rows, table.lines, strict=True):
        expected = compute(row)
        if row.id != expected:
            reason = f"stored id does not match the computed id {expected}"
            errors.append(DataRowError(table.path, line, row.id, reason))
    return errors


def _expected_concept_id(concept: Concept) -> str:
    """Return the stored id with its hash half recomputed from ``source_key``."""
    if concept.source_key is None:
        return concept.id
    slug_part = concept.id.rsplit("__", 1)[0]
    return f"{slug_part}__{concept_hash(concept.source_key)}"


def _references[RowT: LexiconRow](
    table: Table[RowT],
    refs_of: Callable[[RowT], list[str]],
    known: set[str],
    what: str,
) -> list[DataError]:
    """Report each reference of a row that is not among the known ids."""
    errors: list[DataError] = []
    for row, line in zip(table.rows, table.lines, strict=True):
        errors.extend(
            DataReferenceError(
                table.path,
                line,
                row.id,
                f"unknown {what} {ref!r}",
            )
            for ref in refs_of(row)
            if ref not in known
        )
    return errors


def _source_refs(row: LexiconRow) -> list[str]:
    """Return the source ids a row names: ``sources`` and lemma variants."""
    refs: list[str] = []
    if isinstance(row, ProvenanceRow):
        refs.extend(ref for ref in row.sources if ref != LLM_SOURCE)
    if isinstance(row, Lemma):
        refs.extend(variant.source for variant in row.variants)
    return refs


def _lead_glosses(table: Table[Gloss]) -> list[DataError]:
    """Report a second lead gloss for the same concept and language.

    Rejected rows are history and do not count.
    """
    errors: list[DataError] = []
    first_line: dict[tuple[str, str], int] = {}
    for row, line in zip(table.rows, table.lines, strict=True):
        if not row.is_lead or row.status is Status.REJECTED:
            continue
        key = (row.concept_id, row.language)
        if key in first_line:
            reason = (
                f"second lead gloss for {row.concept_id} in {row.language}, "
                f"first at line {first_line[key]}"
            )
            errors.append(DataReferenceError(table.path, line, row.id, reason))
        else:
            first_line[key] = line
    return errors


def check_lexicon(lexicon: Lexicon) -> list[DataError]:
    """Run every check on a loaded lexicon.

    Returns the load errors first, then the checks on the rows that loaded:
    unique ids, stored ids, references, and one lead gloss per concept and language.

    Args:
        lexicon: The loaded tables.
    """
    errors: list[DataError] = list(lexicon.row_errors())
    for table in lexicon.tables():
        errors.extend(_duplicate_ids(table))

    errors.extend(_stored_ids(lexicon.lemmas, lambda r: lemma_id(r.text, r.language)))
    errors.extend(
        _stored_ids(lexicon.senses, lambda r: sense_id(r.lemma_id, r.concept_id)),
    )
    errors.extend(
        _stored_ids(
            lexicon.glosses,
            lambda r: gloss_id(r.concept_id, r.language, r.text),
        ),
    )
    errors.extend(_stored_ids(lexicon.concepts, _expected_concept_id))

    source_ids = {row.id for row in lexicon.sources.rows}
    concept_ids = {row.id for row in lexicon.concepts.rows}
    lemma_ids = {row.id for row in lexicon.lemmas.rows}
    sentence_ids = {row.id for row in lexicon.sentences.rows}

    for table in lexicon.tables():
        if table is not lexicon.sources:
            errors.extend(_references(table, _source_refs, source_ids, "source"))
    errors.extend(
        _references(
            lexicon.senses,
            lambda r: [r.lemma_id],
            lemma_ids,
            "lemma",
        ),
    )
    errors.extend(
        _references(
            lexicon.senses,
            lambda r: [r.concept_id],
            concept_ids,
            "concept",
        ),
    )
    errors.extend(
        _references(
            lexicon.glosses,
            lambda r: [r.concept_id],
            concept_ids,
            "concept",
        ),
    )
    errors.extend(
        _references(
            lexicon.sentences,
            lambda r: r.lemma_ids,
            lemma_ids,
            "lemma",
        ),
    )
    errors.extend(
        _references(
            lexicon.conversations,
            lambda r: [turn.sentence_id for turn in r.turns],
            sentence_ids,
            "sentence",
        ),
    )
    errors.extend(_lead_glosses(lexicon.glosses))
    return errors


def main(data_fol: Path | None = None) -> int:
    """Print the count per table and the errors; return the exit code.

    Args:
        data_fol: The folder holding the tables. Defaults to the project's ``data/``.

    Returns:
        0 when there are no errors, 1 otherwise.
    """
    lexicon = load_lexicon(data_fol)
    errors = check_lexicon(lexicon)
    out = sys.stdout
    for table in lexicon.tables():
        out.write(f"{table.name}: {len(table.rows)} rows\n")
    if not errors:
        out.write("OK: no errors\n")
        return 0
    out.write(f"{len(errors)} errors\n")
    for error in errors[:MAX_ERRORS_SHOWN]:
        out.write(f"  {error}\n")
    if len(errors) > MAX_ERRORS_SHOWN:
        out.write(f"  ... and {len(errors) - MAX_ERRORS_SHOWN} more\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
