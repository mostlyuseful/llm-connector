---
id: review.remedy-found-issues
title: Remedy issues found in code review
status: done
priority: p1
domain: cli
slice: reliability
depends_on:
- review.code-review
tags:
- cli
- bugs
- refactor
- tests
context_files:
- tasks/done/review.code-review.md
- src/llm_connector/llc.py
- tests/test_models.py
---

# Remedy issues found in code review

## Goal
Address the highest-value correctness, UX, and maintainability issues identified in the completed code review.

## Acceptance Criteria
- [x] Remove or fix the dead `chat_request()` helper so it cannot send `model = None`.
- [x] Make model-picker cancellation semantics intentional and documented; avoid conflating cancel with hard failure if practical.
- [x] Fix picker visibility so the selected item remains visible when navigating long match lists.
- [x] Reduce duplicated request/response handling in `chat_cmd()` by extracting shared helpers.
- [x] Review and improve `/dev/tty` dependence in `chat --continue`.
- [x] Add tests for newly extracted helpers and relevant bug-prone paths.
- [x] Update docs/help text if behavior changes.

## Context
This task follows findings recorded in `tasks/done/review.code-review.md`.

## Out of Scope
- Large redesigns of the overall CLI UX.
- Unrelated cleanup not tied to review findings.

## Notes
Prefer fixing the must-fix items first, then the highest-impact should-fix items in the same pass if still coherent.

Progress in this pass:
- Removed the dead `chat_request()` helper.
- Changed model-picker cancel to exit with code `130` instead of generic failure `1`.
- Added a `visible_model_window()` helper so long result lists keep the selected item in view.
- Added unit tests for visible-window behavior.
- Documented Esc cancellation behavior in `README.md`.

Additional progress in this pass:
- Reintroduced `chat_request()` as a valid shared helper that always includes the model.
- Added `_run_chat_exchange()` to centralize chat request/response handling across piped and interactive flows.
- Added `_rollback_last_user_message()` to deduplicate failure cleanup.
- Added `_open_interactive_input()` to probe the controlling terminal via `os.ctermid()` first, then `/dev/tty`, and to close the stream cleanly.
- Added unit tests for `chat_request()` payload construction and non-stream interactive chat rendering.

Remaining work:
- None for this task.
