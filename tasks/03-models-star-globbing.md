# 03 — Feature: `models` CLI command with `*` star globbing

## Goal
Allow model filtering in the interactive `llc models` picker to support `*` glob-style matching, improving discovery for partial patterns.

## Desired behavior
- `*` matches any sequence of characters.
- Matching should apply to the current display string: `owned_by:model_id`.
- Existing substring matching should keep working for queries without `*`.

## Example expectations
- `openai:*mini*` matches `openai:gpt-4o-mini`.
- `*:vision*` matches any owner with a model id containing `vision`.
- `gpt*` should match display names beginning with `gpt` only if that is the intended UX; otherwise define whether matching is anchored or translated to substring globbing.

## Shards

### Shard A — Define matching semantics
- Decide whether globbing is case-insensitive.
- Decide whether `*` is the only special token.
- Decide whether plain text remains substring-based or is translated to an implicit `*query*` glob.

### Shard B — Implement helper logic
- Isolate matching into a helper separate from `filter_models` if needed.
- Preserve current behavior for non-glob queries.
- Ensure invalid/edge patterns degrade gracefully.

### Shard C — Integrate with picker UX
- Keep filtering responsive while typing.
- Ensure result ordering remains stable.
- Ensure empty query still shows all models.

### Shard D — Update docs
- Add examples to `README.md` and `--help` text if needed.
- Clarify that matching is performed against `owned_by:model_id`.

## Acceptance criteria
- `*` globbing works in the interactive models picker.
- Non-glob queries preserve current matching behavior unless intentionally changed.
- Behavior is documented.

## Risks / edge cases
- Literal `*` currently has no meaning; behavior change should be explicit.
- Pattern semantics should be predictable across owners and model ids.
