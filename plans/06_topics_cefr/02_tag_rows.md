---
status: done
---

# Phase 2 - Tag the existing rows

## Overview

Give the 23 concepts their topics and the 23 senses their levels, by the rubric.
Context: [`00_start.md`](00_start.md); after [`01_model.md`](01_model.md).

## Goals

1. Every concept reviewed for topics: lang-tools' topics copied where it has them (its store, read only), ite's own otherwise, `culture` where it fits.
2. Every sense has a level from the rubric, `cefr_is_estimated: true`.

## Plan

- A short table in this phase's findings: sense, gloss, level, topics, and where lang-tools disagreed.
- The main agent does it: 23 rows do not need a subagent; the 07 folder reuses the same rubric at scale.
- Rebuild, `make data-check`.

## Done when

- No sense without a level; the checker green; the page shows levels after a rebuild.

## What the implementation found

| Sense | Gloss | Level | Topics | lang-tools |
| ----- | ----- | ----- | ------ | ---------- |
| ʻiorana | hello, goodbye | A1 | communication | same |
| pe hē | how | A1 | none | none |
| koe, au, ia | you, I, he/she | A1 | none | none (ia not in lang-tools) |
| riva | good | A1 | none | none |
| ʻe | and | A1 | none | none |
| māuru-uru | thank you | A1 | communication | same |
| hare | house | A1 | objects | same |
| vai | water | A1 | nature | materials, changed: a learner looks for water under nature |
| ika | fish | A1 | animals | same |
| taŋata | person | A1 | people | none, added |
| kai | eat | A1 | food | none, added |
| oho | go | A1 | movement | same |
| tikeʻa | see | A1 | senses | same |
| tahi ... rima | one ... five | A1 | numbers | same |
| hā | breathe | A2 | body | same |
| rima | hand | A1 | body | same |

- Every level is `cefr_is_estimated: true`; the greeting conversation is A1.
- Pronouns, "how", "good" and "and" stay without a topic, as in lang-tools.
