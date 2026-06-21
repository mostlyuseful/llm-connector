---
id: ux.help-and-secret-defaults
title: Improve help text and hide secret defaults
status: done
priority: p1
domain: ux
slice: cli-help
depends_on:
- ux.feature-review
tags:
- ux
- cli
- security
context_files:
- tasks/done/ux.feature-review.md
- src/llm_connector/llc.py
- README.md
---

# Improve help text and hide secret defaults

## Goal
Address the highest-value UX follow-ups from the feature review by improving command help text and avoiding secret exposure in help output.

## Acceptance Criteria
- [x] `models --help` explains the interactive picker and `*` wildcard matching.
- [x] Secret-valued defaults are not shown literally in `--help` output.
- [x] Picker empty-state copy is more instructive.
- [x] Docs/help remain consistent with implemented behavior.
- [x] Relevant tests/checks pass.

## Context
Follow-up to `tasks/done/ux.feature-review.md`.

## Out of Scope
- Larger interaction model changes.
- Reworking token handling beyond help/default presentation.

## Notes
Prefer a minimal change that improves first-run UX and avoids accidental credential disclosure in screenshots or shared terminals.

Implemented in this pass:
- Added explicit `models` command help describing the interactive picker, `owned_by:model_id` filtering, and `*` wildcard matching.
- Switched token options to `envvar="OPENAI_API_KEY"` with `show_default=False` so help output no longer reveals the literal token value.
- Improved the picker empty state to suggest clearing the filter or trying `*`.
- Verified `--help` output for `models`, `chat`, and `completions` with `OPENAI_API_KEY` set.
