# implementation tracking

The page becomes a short path of first lessons for a visitor: A1 and A2 split into small ordered lessons, tap-only exercises, a nicer look; the broad drill keeps working, unlinked from the landing.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- The lessons draw on the 07 data; nothing is deleted.
- The general-knowledge direction and the culture links are parked folders (09, 10).

## Phases

Draft: the sub-plans are written once `00_start.md` Q1 to Q9 are answered.

| #  | Phase                                  | Plan | Status |
| -- | -------------------------------------- | ---- | ------ |
| 1  | Syllabus and phrases, for review       | -    | draft  |
| 2  | Lessons in the data model and build    | -    | draft  |
| 3  | Lesson path and exercises on the page  | -    | draft  |
| 4  | Look: palette, type, layout            | -    | draft  |
| 5  | Speaker check and release 0.5.0        | -    | draft  |

Phase 1 reads the open phrase sources, decides the held-back spellings the lessons need, and writes the syllabus item by item (and the check sheet, per Q6); the user reviews it before any data is written.
Phase 2 adds a lessons table (order, step, title, items as sense and sentence ids, the closing exchange), its checks and its place in the built JSON, plus the new phrase rows.
Phase 3 makes the path and the lesson player the landing; the drill keeps working, unlinked from it (Q1 in `00_start.md`).
Phase 4 is the visual pass, after the structure works.
Phase 5 folds in what the speaker confirmed and ships.

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-26 : bootstrapped from the user's note; current state read (A1 77 cards, 4 sentences, 1 conversation); open phrase sources searched: the Italian Wikivoyage phrasebook is the one openly licensed lead; Q1 to Q9 raised; 09 and 10 created as parked drafts.
- 2026-12-26 : folded in `00_start.md` Q1: the drill stays working, unlinked from the landing; serving it is decided later.
