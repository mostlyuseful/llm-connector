---
id: packaging.pyproject-metadata
title: Fill missing pyproject metadata
status: done
priority: p1
domain: packaging
slice: metadata
depends_on: []
tags:
- packaging
- metadata
- pyproject
context_files:
- pyproject.toml
- README.md
---

# Fill missing pyproject metadata

## Goal
Replace placeholder packaging metadata with real project metadata suitable for publishing or internal distribution.

## Acceptance Criteria
- [x] Replace the placeholder `description`.
- [x] Add useful `keywords`.
- [x] Add `classifiers` matching current Python support and CLI status.
- [x] Add project URLs (`Homepage`, `Repository`, `Issues`, and docs if distinct).
- [x] Verify README and console script metadata are correct.
- [x] `uv build` succeeds.

## Context
Current state:
- `description` is still `"Add your description here"`.
- Optional metadata fields appear to be missing.
- Author metadata exists but publication intent is still unclear.

## Out of Scope
- Publishing to PyPI.
- License selection unless explicitly decided.

## Notes
Decisions:
- Project URLs all point to `https://github.com/mostlyuseful/llm-connector` for now.
- Distribution target is a public uv-runnable git repository, not PyPI.
- No license field was added in this pass.
