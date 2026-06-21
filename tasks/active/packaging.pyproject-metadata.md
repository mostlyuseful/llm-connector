---
id: packaging.pyproject-metadata
title: Fill missing pyproject metadata
status: active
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
- [ ] Replace the placeholder `description`.
- [ ] Add useful `keywords`.
- [ ] Add `classifiers` matching current Python support and CLI status.
- [ ] Add project URLs (`Homepage`, `Repository`, `Issues`, and docs if distinct).
- [ ] Verify README and console script metadata are correct.
- [ ] `uv build` succeeds.

## Context
Current state:
- `description` is still `"Add your description here"`.
- Optional metadata fields appear to be missing.
- Author metadata exists but publication intent is still unclear.

## Out of Scope
- Publishing to PyPI.
- License selection unless explicitly decided.

## Notes
Open questions:
- Should this project declare a license field?
- Is the project intended to be published publicly?
