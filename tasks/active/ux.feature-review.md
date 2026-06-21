---
id: ux.feature-review
title: Perform feature and UX review
status: active
priority: p2
domain: ux
slice: models-picker
depends_on:
  - models.star-globbing
tags:
  - ux
  - cli
  - review
context_files:
  - README.md
  - src/llm_connector/llc.py
---

# Perform feature and UX review

## Goal
Review the CLI experience around model discovery and general command ergonomics, with special attention to globbing behavior.

## Acceptance Criteria
- [ ] Review picker prompt wording and discoverability.
- [ ] Review empty-state messaging and cancel behavior.
- [ ] Review whether `*` wildcard support is obvious enough in-product.
- [ ] Confirm selected output remains raw model id while displayed entries remain understandable.
- [ ] Review broader CLI flag/error-message consistency across commands.
- [ ] Produce a short UX memo with pain points and suggested copy/behavior changes.

## Context
Focus on first-run discoverability for the `models` command and model selection workflow.

## Out of Scope
- Rewriting the entire CLI interaction model.

## Notes
The review should reflect the implemented picker behavior, not a hypothetical design.
