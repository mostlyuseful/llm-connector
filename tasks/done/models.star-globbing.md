---
id: models.star-globbing
title: Add star globbing to model picker
status: done
priority: p1
domain: models
slice: picker
depends_on:
- review.code-review
tags:
- cli
- models
- ux
context_files:
- src/llm_connector/llc.py
- README.md
- tests/test_models.py
---

# Add star globbing to model picker

## Goal
Allow filtering in the interactive `llc models` picker to support `*` glob-style matching against `owned_by:model_id`.

## Acceptance Criteria
- [x] `*` matches any sequence of characters.
- [x] Matching applies to the display string `owned_by:model_id`.
- [x] Non-glob queries preserve substring matching behavior.
- [x] Matching is case-insensitive.
- [x] Empty query still shows all models.
- [x] Result ordering remains stable.
- [x] README and/or help text documents the behavior.

## Context
Example expectations:
- `openai:*mini*` matches `openai:gpt-4o-mini`.
- `*:vision*` matches any owner with a model id containing `vision`.
- Clarify whether patterns like `gpt*` are anchored or behave only on the full display string.

## Out of Scope
- Fuzzy matching beyond `*` wildcard support.
- Non-interactive `models` output modes.

## Notes
Implemented via `model_matches_query()` so matching behavior is unit-testable without terminal I/O.
Behavior is defined against the full `owned_by:model_id` display string; `gpt*` is therefore anchored at the start of that full string, while `*:gpt*` matches model ids across owners.
