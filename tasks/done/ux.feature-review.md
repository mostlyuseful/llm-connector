---
id: ux.feature-review
title: Perform feature and UX review
status: done
priority: p2
domain: ux
slice: models-picker
depends_on:
- models.star-globbing
tags:
- ux
- cli
- review
context_files:
- README.md
- src/llm_connector/llc.py
---

# Perform feature and UX review

## Goal
Review the CLI experience around model discovery and general command ergonomics, with special attention to globbing behavior.

## Acceptance Criteria
- [x] Review picker prompt wording and discoverability.
- [x] Review empty-state messaging and cancel behavior.
- [x] Review whether `*` wildcard support is obvious enough in-product.
- [x] Confirm selected output remains raw model id while displayed entries remain understandable.
- [x] Review broader CLI flag/error-message consistency across commands.
- [x] Produce a short UX memo with pain points and suggested copy/behavior changes.

## Context
Focus on first-run discoverability for the `models` command and model selection workflow.

## Out of Scope
- Rewriting the entire CLI interaction model.

## Notes
The review reflects the implemented picker behavior, not a hypothetical design.

## UX memo

### What works well
- Displaying results as `owned_by:model_id` is clear when the same model id may exist under different owners.
- Printing the raw model id on selection is good shell UX because it composes cleanly with command substitution.
- The picker prompt already hints arrow keys, Enter, Esc, and `*` wildcard support.
- The scrolling-window fix improved long-list usability substantially.

### Pain points
- `models --help` does not mention that the command opens an interactive picker or that filtering supports `*` wildcard matching.
- The picker explains `*`, but not the important detail that matching is against the full `owned_by:model_id` string. Users may still expect `gpt*` to match any model id.
- `No matches` is functional but not very instructive; it does not suggest clearing the filter or using `*`.
- Esc cancel behavior is documented in `README.md`, but not surfaced in CLI help output.
- Flag consistency is mostly good, but `models` is less self-describing than `chat` and `completions` because the command has no command-level help text beyond options.
- The generated `--help` currently surfaces the literal default token from the environment, which is a poor UX and a security footgun when sharing screenshots or recordings.

### Suggested copy changes
- Add command help for `models`, for example: `Interactive model picker for /v1/models; filter on owned_by:model_id, supports * wildcard matching.`
- Consider shortening the in-picker prompt to: `Pick a model (filter on owner:model, * wildcard, ↑/↓ move, Enter select, Esc cancel)`.
- Consider improving the empty state to: `No matches — clear the filter or try * as a wildcard`.
- Consider adding a one-line note to `models --help` that selection prints the raw model id.

### Suggested behavior changes
- Do not show the literal token value in `--help`; prefer no default display for secrets.
- If feasible, make cancel semantics explicit in CLI docs/help, not only README text.
- Optionally add `/` or another visual cue for filtering later, but this is not required for release.

### Release assessment
- The feature is usable and understandable for users who read the prompt or README.
- Biggest UX gap before wider sharing: `models --help` undersells the interactive behavior, and secret-valued defaults should not be displayed in help output.
