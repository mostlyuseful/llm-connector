# 05 — Add unit tests

## Goal
Increase confidence around model discovery/filtering and cover the new `*` globbing behavior.

## Current coverage
- display-name formatting
- substring filtering by owner
- sorting of fetched models

## Shards

### Shard A — Extend model filtering tests
- Add tests for empty query.
- Add tests for case-insensitive matching.
- Add tests for missing/blank owner handling if behavior is intentional.

### Shard B — Add globbing tests
- `*mini*`-style contains match.
- prefix glob (for example `openai:*`).
- cross-owner wildcard patterns (for example `*:gpt*`).
- confirm plain substring queries still behave as expected.

### Shard C — Add error-path tests
- invalid JSON from `/v1/models`
- missing `data` list
- HTTP error propagation from `fetch_models`

### Shard D — Consider picker-adjacent unit tests
- test matching helper independently from terminal I/O
- avoid brittle full-TTY tests unless a small seam can be isolated

## Acceptance criteria
- New matching semantics are covered by focused unit tests.
- Existing model helper behavior remains covered.
- Test suite passes under `uv run python -m unittest` or the project’s chosen test command.
