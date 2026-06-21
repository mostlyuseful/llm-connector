---
id: review.code-review
title: Perform code review
status: active
priority: p1
domain: review
slice: code-quality
depends_on: []
tags:
  - review
  - correctness
  - maintainability
context_files:
  - src/llm_connector/llc.py
  - tests/test_models.py
  - pyproject.toml
  - README.md
---

# Perform code review

## Goal
Review the current implementation for correctness, maintainability, and edge cases before more feature work lands.

## Acceptance Criteria
- [ ] Review URL normalization and API request handling.
- [ ] Review streamed and non-streamed response parsing.
- [ ] Review TTY and interactive behavior, including piped-input paths.
- [ ] Review model sorting/filtering helpers and duplicate-display-name risks.
- [ ] Identify high-complexity or repeated logic worth refactoring.
- [ ] Identify missing tests and likely regression areas.
- [ ] Deliver findings grouped by `must-fix`, `should-fix`, and `nice-to-have` with file/line references.

## Context
Review scope:
- `src/llm_connector/llc.py`
- `tests/test_models.py`
- `pyproject.toml`
- `README.md`

## Out of Scope
- Implementing all follow-up fixes discovered in the review.

## Notes
Pay special attention to interactive terminal behavior because the model picker was recently changed.
