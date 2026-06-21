---
id: tests.model-unit-tests
title: Add unit tests for model discovery and filtering
status: done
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
- [x] Add tests for empty-query behavior.
- [x] Add tests for case-insensitive matching.
- [x] Add tests for wildcard patterns such as `*mini*`, `openai:*`, and `*:gpt*`.
- [x] Confirm plain substring queries still behave as expected.
- [x] Add error-path tests for invalid JSON, missing `data`, and HTTP errors from `fetch_models`.
- [x] Keep tests focused on helper logic rather than brittle full-TTY interaction.
- [x] Test suite passes under the chosen unittest command.

## Context
Current coverage already includes:
- display-name formatting
- substring filtering by owner
- sorting of fetched models

## Out of Scope
- End-to-end terminal interaction tests unless a stable seam exists.

## Notes
The matching helper is the primary unit under test.
Added coverage for:
- empty-query behavior
- case-insensitive matching
- wildcard cases including `openai:*` and `*:gpt*`
- fallback owner normalization
- `fetch_models()` HTTP, invalid-JSON, and missing-`data` error paths
