# Task shards

This directory breaks the requested work into small, reviewable shards.

## Suggested order

1. `01-pyproject-metadata.md`
2. `02-code-review.md`
3. `03-models-star-globbing.md`
4. `04-feature-ux-review.md`
5. `05-unit-tests.md`

## Dependency notes

- `03-models-star-globbing.md` depends on understanding current model filtering behavior from `02-code-review.md`.
- `05-unit-tests.md` should cover both existing behavior and the new `*` globbing feature from `03-models-star-globbing.md`.
- `04-feature-ux-review.md` should be done after or alongside `03-models-star-globbing.md` so the UX review reflects the implemented behavior.
