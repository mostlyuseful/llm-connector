# 04 — Perform feature & UX review

## Goal
Review the CLI experience around model discovery and general command ergonomics, with special attention to the new globbing behavior.

## Shards

### Shard A — `models` command UX
- Review picker prompt wording.
- Review discoverability of filter syntax.
- Review empty-state messaging (`No matches`).
- Review cancel/escape behavior and exit codes.

### Shard B — Globbing UX
- Validate whether users can infer `*` support without docs.
- Decide whether the UI should hint `substring or * glob` in the prompt.
- Check whether case-insensitive matching is clear and helpful.

### Shard C — Output UX
- Confirm selected output remains raw model id.
- Confirm displayed entries (`owned_by:model_id`) are understandable.
- Check whether duplicate model ids across owners are handled clearly.

### Shard D — Broader CLI ergonomics
- Review consistency of flags across `chat`, `completions`, and `models`.
- Review error message clarity.
- Review whether examples in `README.md` match real behavior.

## Deliverable
A short UX review memo with:
- pain points
- proposed copy changes
- any behavior changes worth making before release

## Acceptance criteria
- Review includes at least one pass on first-run discoverability.
- Review calls out concrete wording/help-text changes if needed.
