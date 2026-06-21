# 01 — Fill missing/placeholder fields in `pyproject.toml`

## Goal
Replace placeholder packaging metadata with real project metadata suitable for publishing or internal distribution.

## Current state
- `description` is still `"Add your description here"`.
- Optional metadata fields appear to be missing.

## Shards

### Shard A — Confirm intended package identity
- Verify the canonical package/CLI name is `llm-connector` / `llc`.
- Confirm whether this is meant for PyPI publishing or internal use only.
- Confirm the maintainer/author details are complete.

### Shard B — Fill minimum missing metadata
- Replace the placeholder `description`.
- Add useful `keywords`.
- Add `classifiers` matching current Python support and CLI status.

### Shard C — Add project URLs
- Add `Homepage`.
- Add `Repository`.
- Add `Issues` if available.
- Add documentation URL if distinct from the repository.

### Shard D — Packaging sanity review
- Verify the declared README path exists.
- Verify the console script entrypoint matches `src/llm_connector/llc.py`.
- Confirm dependency bounds are intentional.

## Acceptance criteria
- No placeholder text remains in `pyproject.toml`.
- Metadata is consistent with the README and actual repo layout.
- `uv build` succeeds.

## Open questions
- Should this project declare a license field?
- Is the project intended to be published publicly?
