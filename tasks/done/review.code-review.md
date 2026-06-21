---
id: review.code-review
title: Perform code review
status: done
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
- [x] Review URL normalization and API request handling.
- [x] Review streamed and non-streamed response parsing.
- [x] Review TTY and interactive behavior, including piped-input paths.
- [x] Review model sorting/filtering helpers and duplicate-display-name risks.
- [x] Identify high-complexity or repeated logic worth refactoring.
- [x] Identify missing tests and likely regression areas.
- [x] Deliver findings grouped by `must-fix`, `should-fix`, and `nice-to-have` with file/line references.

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

Review summary:

### Must-fix
- `src/llm_connector/llc.py:399-411` — `chat_request()` builds a payload with `"model": None` and is never used. If this helper is adopted later without fixing it, chat requests will silently send an invalid payload. Either delete the dead helper or make it accept `model` and use it consistently.
- `src/llm_connector/llc.py:491-492` — cancelling the model picker exits with code `1`, the same as real failures. Cancellation should usually be a distinct non-error outcome or at least be documented, because shell users may treat it as command failure.

### Should-fix
- `src/llm_connector/llc.py:227-229` — the picker only renders the first 10 matches and offers no scrolling window. Once the selection index moves past the first 10 entries, the highlighted selection can disappear from the visible list.
- `src/llm_connector/llc.py:658-817` — `chat_cmd()` contains heavily duplicated request/response/error handling across piped, piped-continue, and interactive branches. This is the main maintainability hotspot and is worth extracting into smaller helpers.
- `src/llm_connector/llc.py:709-710` — `chat --continue` still depends on `/dev/tty`, unlike the model picker. This may remain fragile in containerized or unusual terminal environments.
- `src/llm_connector/llc.py:152-159` — globbing is case-insensitive and only `*` is special, but the semantics are only described in README text, not in command help or tests for edge cases like a literal `*` query.

### Nice-to-have
- `src/llm_connector/llc.py:122-127` — `encode_image_to_data_url()` opens images without a context manager; cleanup is usually fine via GC, but `with Image.open(...)` would be cleaner.
- `src/llm_connector/llc.py:54-78` — `force_utf8_stdio()` mutates global stdio wrappers with broad exception swallowing. It works, but deserves a short rationale comment or narrower helper boundaries.
- `src/llm_connector/llc.py:130-145` — owner/id normalization is sensible, but duplicate `owned_by:model_id` display names are still possible and the picker has no disambiguation beyond the rendered text.

### Missing tests
- `tests/test_models.py:17-69` — no tests cover `fetch_models()` error paths (HTTP >= 400, invalid JSON, missing `data`).
- `tests/test_models.py:17-69` — no tests cover empty-query behavior or fallback owner handling (`owned_by` missing/blank).
- `src/llm_connector/llc.py:185-293` — no picker-focused tests cover visible-window behavior, cancellation semantics, or wildcard UX hints; these should target extracted helpers rather than full TTY interaction.
