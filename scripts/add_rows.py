"""Merge a reviewed curation batch into data/, refusing conflicts.

Run from the repository root:

    uv run python scripts/add_rows.py <batch.json> [--dry-run]

The work is in ite_rapa_nui.lexicon.merge; this prints what was added.
"""

import argparse
import json
from pathlib import Path
import sys

from ite_rapa_nui.lexicon.merge import merge_batch


def main() -> int:
    """Parse the arguments, merge, print the counts; return the exit code."""
    parser = argparse.ArgumentParser(description="Merge a curation batch into data/.")
    parser.add_argument("batch", type=Path, help="the batch JSON file")
    parser.add_argument("--dry-run", action="store_true", help="check, write nothing")
    args = parser.parse_args()
    batch = json.loads(args.batch.read_text(encoding="utf-8"))
    report = merge_batch(batch, write=not args.dry_run)
    verb = "would add" if args.dry_run else "added"
    for table, count in report.added.items():
        print(f"{table}: {verb} {count}, already there {report.unchanged[table]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
