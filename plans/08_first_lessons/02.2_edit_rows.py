"""Apply ``02.2_edits.json`` to existing rows of ``data/``, in place.

Side file of phase 2 of 08_first_lessons, run once from the repo root after the batch merge:

    uv run python plans/08_first_lessons/02.2_edit_rows.py

The merge never changes an existing row, so status changes, respellings and emoji
on rows already in ``data/`` go through here. Line order and every other field are kept.
Run ``make data-check`` afterwards.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def rewrite(table: str, change) -> int:  # noqa: ANN001
    """Rewrite one table line by line through ``change``; return the rows changed."""
    path = ROOT / "data" / f"{table}.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    out, changed = [], 0
    for line in lines:
        row = json.loads(line)
        new = change(dict(row))
        if new != row:
            changed += 1
            line = json.dumps(new, ensure_ascii=False)
        out.append(line)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return changed


def main() -> None:
    """Apply the edits."""
    edits = json.loads((HERE / "02.2_edits.json").read_text(encoding="utf-8"))
    accept, reject = edits["accept"], edits["reject"]
    gloss_concepts = set(accept["glosses_of_concepts"])

    def lemmas(row: dict) -> dict:
        if row["id"] in accept["lemmas"]:
            row["status"] = "accepted"
        if row["id"] in reject["lemmas"]:
            row["status"] = "rejected"
        if row["id"] in edits["lemma_respellings"]:
            row["respelling"] = edits["lemma_respellings"][row["id"]]
        return row

    def senses(row: dict) -> dict:
        if row["id"] in accept["senses"]:
            row["status"] = "accepted"
        if row["id"] in reject["senses"]:
            row["status"] = "rejected"
        return row

    def concepts(row: dict) -> dict:
        if row["id"] in accept["concepts"]:
            row["status"] = "accepted"
        if row["id"] in edits["concept_emoji"]:
            row["emoji"] = edits["concept_emoji"][row["id"]]
        return row

    def glosses(row: dict) -> dict:
        if row["concept_id"] in gloss_concepts and row["status"] == "proposed":
            row["status"] = "accepted"
        return row

    def sentences(row: dict) -> dict:
        if row["id"] in edits["sentence_respellings"]:
            row["respelling"] = edits["sentence_respellings"][row["id"]]
        return row

    for table, change in (("lemmas", lemmas), ("senses", senses), ("concepts", concepts), ("glosses", glosses), ("sentences", sentences)):
        print(table, rewrite(table, change))


if __name__ == "__main__":
    main()
