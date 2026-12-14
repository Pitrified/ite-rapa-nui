# implementation tracking

Small page steps: version and deployed commit on the page, a theme switch, a Settings view. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- The version is `pyproject.toml`'s, built into the JSON; the deployed commit comes from a `build.json` the Pages workflow writes.
- Settings are a tab, stored apart from progress.

## Phases

| #  | Phase                          | Plan                                             | Status  |
| -- | ------------------------------ | ------------------------------------------------ | ------- |
| 1  | Version and deployed commit    | [`01_version.md`](01_version.md)                 | done |
| 2  | Settings view and theme        | [`02_settings_theme.md`](02_settings_theme.md)   | done |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-14 : planned the folder with 06_topics_cefr and 07_vocabulary_pass, on the user's request.
- 2026-12-14 : phase 1 - version 0.2.0 built into the JSON, deploy stamp in the Pages workflow, footer (7aa083b); 203 tests.
- 2026-12-14 : phase 2 reviewed: plan stands; the existing dark palette in `style.css` becomes the `data-theme="dark"` palette.
- 2026-12-14 : phase 2 - Settings tab and theme (c1cee3e); 219 tests; folder done.
