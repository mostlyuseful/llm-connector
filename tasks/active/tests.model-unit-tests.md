---
id: tests.model-unit-tests
title: Add unit tests for model discovery and filtering
status: active
priority: p1
domain: tests
slice: models
depends_on:
  - models.star-globbing
tags:
  - tests
  - cli
  - models
context_files:
  - tests/test_models.py
  - src/llm_connector/llc.py
---

# Add unit tests for model discovery and filtering

## Goal
Increase confidence around model discovery/filtering and cover `*` globbing behavior.

## Acceptance Criteria
- [ ] Add tests for empty-query behavior.
- [ ] Add tests for case-insensitive matching.
- [ ] Add tests for wildcard patterns such as `*mini*`, `openai:*`, and `*:gpt*`.
- [ ] Confirm plain substring queries still behave as expected.
- [ ] Add error-path tests for invalid JSON, missing `data`, and HTTP errors from `fetch_models`.
- [ ] Keep tests focused on helper logic rather than brittle full-TTY interaction.
- [ ] Test suite passes under the chosen unittest command.

## Context
Current coverage already includes:
- display-name formatting
- substring filtering by owner
- sorting of fetched models

## Out of Scope
- End-to-end terminal interaction tests unless a stable seam exists.

## Notes
The matching helper should be the primary unit under test.
