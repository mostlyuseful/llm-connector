---
id: models.star-globbing
title: Add star globbing to model picker
status: active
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
- [ ] `*` matches any sequence of characters.
- [ ] Matching applies to the display string `owned_by:model_id`.
- [ ] Non-glob queries preserve substring matching behavior.
- [ ] Matching is case-insensitive.
- [ ] Empty query still shows all models.
- [ ] Result ordering remains stable.
- [ ] README and/or help text documents the behavior.

## Context
Example expectations:
- `openai:*mini*` matches `openai:gpt-4o-mini`.
- `*:vision*` matches any owner with a model id containing `vision`.
- Clarify whether patterns like `gpt*` are anchored or behave only on the full display string.

## Out of Scope
- Fuzzy matching beyond `*` wildcard support.
- Non-interactive `models` output modes.

## Notes
Implement matching in an isolated helper so it can be unit-tested without terminal I/O.
