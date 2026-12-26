---
status: done
---

# Phase 4 - Look: palette, type, layout

## Overview

The visual pass, once the structure of phase 3 works: a path that reads at a glance on a phone, larger type, a palette of its own, light and dark themes kept.
Context: [`00_start.md`](00_start.md), depends on [`03_lesson_page.md`](03_lesson_page.md).
Detailed on 2026-12-26 from the phase 3 screenshots at 390x844 and the user's phone check ("the conversation makes me scroll but works; exercises look good").

## Goals

1. The closing exchange fits a phone screen without scrolling for the longest exchange (four lines), or, where it cannot, the newest line and the next button are always in view.
2. The next/continue button is in reach without scrolling on every lesson screen.
3. A palette of the page's own, in light and dark, every text pair at WCAG AA contrast (4.5:1 for body text, 3:1 for large text and UI borders).
4. No change to what the page does: the page tests pass unchanged, unless a test reads a style.

## Plan

- **Exchange as a chat**: speaker A's lines on the left, B's on the right, as bubbles; inside a bubble the Rapa Nui line, the respelling and the translation, tighter spacing than now; the speaker label once per bubble, small.
  One AI badge per line: when the line is AI generated, its single badge covers the line and its respelling; a sourced line keeps the respelling's badge only.
  Each new line scrolls into view.
- **Sticky action bar**: the next/continue/check button sits in a bar fixed to the bottom of the viewport on the lesson view, with the page's bottom padding to match, so no content hides under it.
- **A thin progress bar** under the lesson title for the practice part (question n of N), beside the existing step text.
- **Compact header inside a lesson**: the tagline hides on the lesson view, so the stage starts higher.
- **Palette**, a start to tune for contrast: sand and basalt.
  Light: background a warm sand, surface off-white, text near-black brown, accent a deep ocean teal; dark: background basalt grey, surface a lighter basalt, text warm off-white, accent a light sea blue.
  The "next" mark on the path and the right/wrong colors keep their meaning; the AI badge keeps its own amber.
  A small scratch script computes the contrast of every text-on-background pair of both themes and the result is noted here.
- **Type**: Rapa Nui prompts and lines one step larger than now; the meaning and the translation in the body size; system fonts as now, no web font (no outside request).
- Screenshots at 390x844 of the path, a meet card, a question, the exchange and the end, in light and dark, for the user.

## Out of scope

- New exercise types, new content, any change under `web/words/`.
- A web font or any outside request.

## Done when

- `make check` passes.
- The contrast table for both themes is in "What the implementation found", every pair at AA.
- The user has seen it on a phone, in light and dark, and approved it.

## What the implementation found

Built by a subagent from this sub-plan (`d2a91a5`); reviewed from the diff and the screenshots, `make check` 304 passed, page tests unchanged.

Palette and contrast (WCAG ratio, light / dark; need 4.5 for text, 3 for borders):

| Pair | Light | Dark |
| ---- | ----- | ---- |
| text on bg (#f1e8d6 / #1b1e20) | 12.98 | 14.39 |
| text on surface (#fffcf5 / #272b2e) | 15.42 | 12.26 |
| muted on bg | 6.52 | 8.05 |
| muted on surface | 7.74 | 6.86 |
| accent (#0a5463 / #6cc3e0) on bg | 7.01 | 8.39 |
| accent on surface | 8.33 | 7.15 |
| accent-text on accent | 8.53 | 8.40 |
| ai on ai-bg | 6.71 | 9.41 |
| good on surface | 7.43 | 8.46 |
| bad on surface | 7.19 | 7.23 |
| border on surface (3:1) | 4.06 | 3.20 |
| border on bg (3:1) | 3.41 | 3.76 |

- The four-line exchange of lesson 1 fits 390x844 with no scroll; the Finish button sits in the bottom bar.
- The "Conversation" step line above the exchange went: it repeated the instruction, and the screen needed the room.
- The action bar hides itself with `:has()` when it has no button; a browser without `:has()` would show an empty bar.
- The user looked at it on a phone and approved it ("Looks good").
