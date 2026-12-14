# implementation tracking

One thin slice end to end: data model and checker, spelling, about 20 words, JSON build and a flashcard page.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- The slice holds about 20 words and one four-turn conversation; `Sentence` and `Conversation` are in the model from the start.
- Static page in `web/`, plain HTML/CSS/JS; publishing is out of scope.

## Phases

| #  | Phase                       | Plan                                         | Status |
| -- | --------------------------- | -------------------------------------------- | ------ |
| 1  | Data model and checker      | [`01_data_model.md`](01_data_model.md)       | planned |
| 2  | Spelling                    | [`02_spelling.md`](02_spelling.md)           | planned |
| 3  | The 20 words and the conversation | [`03_seed_words.md`](03_seed_words.md)       | planned |
| 4  | Build and flashcard page    | [`04_build_and_page.md`](04_build_and_page.md) | planned |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : bootstrapped from the roadmap's Q7 (thin slice) after the source survey; read lang-tools' models and the drill repos for reference; raised Q1-Q5.
- 2026-12-14 : folded in Q1-Q5 as recommended; Q3 expanded and the model widened with Sentence and Conversation for one four-turn conversation, at the user's request; phases planned.
