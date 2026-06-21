# 02 — Perform code review

## Goal
Review the current implementation for correctness, maintainability, and edge cases before feature work lands.

## Review scope
- `src/llm_connector/llc.py`
- `tests/test_models.py`
- `pyproject.toml`
- `README.md`

## Shards

### Shard A — API/client correctness
- Check URL normalization around `/v1` handling.
- Check HTTP error handling consistency across commands.
- Check streamed vs non-streamed response parsing.
- Check whether any requests lack common helper usage.

### Shard B — TTY and interactive behavior
- Review `/dev/tty` assumptions.
- Review raw terminal mode cleanup paths.
- Review behavior when stdin is piped and no interactive TTY exists.
- Review cancellation and escape-key handling in model picker.

### Shard C — Data/model handling
- Review model sorting and filtering helpers.
- Review handling of missing `id` / `owned_by` fields.
- Review whether duplicate display names can cause ambiguous selection.

### Shard D — Code quality and maintainability
- Identify repeated request/response logic that could be factored.
- Note high-complexity functions worth splitting.
- Check naming consistency and docstring coverage for public helpers.

### Shard E — Test coverage review
- Identify untested paths.
- Identify regressions likely from adding glob support.
- List high-value unit tests missing today.

## Deliverable
A review report with:
- findings grouped by severity (`must-fix`, `should-fix`, `nice-to-have`)
- file/line references
- proposed fixes or follow-ups

## Acceptance criteria
- Review covers both functional correctness and developer ergonomics.
- Findings are actionable and prioritized.
