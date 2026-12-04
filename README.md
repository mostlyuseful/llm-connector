llm-connector CLI
=================

Simple OpenAI-compatible CLI for chat, vision, and completions endpoints.
Supports piping a large document as the first user turn via `--continue`, then
continuing interactively.

Setup
-----

Install dependencies with `uv`:

```bash
uv sync
```

Run the CLI directly from the project:

```bash
uv run llc --help
```

Discover models interactively from the configured `/v1/models` endpoint:

```bash
uv run llc models
```

This opens a terminal picker with a single editable filter line. Results are
shown as `owned_by:model_id`, but the final selection printed to stdout is the
raw model id. Filtering is case-insensitive; use `*` as a wildcard when needed
(for example `openai:*mini*`). Matching is performed against the full
`owned_by:model_id` display string, so a pattern like `gpt*` does not match
`openai:gpt-4o-mini`, while `*:gpt*` does. Press Esc to cancel model selection;
that exits without selecting a model.

Usage examples
--------------

Single-shot chat from stdin:

```bash
echo "Explain photosynthesis" | uv run llc chat -m "$(uv run llc models)" -u http://localhost:11434/v1
```

Ingest a long document, then keep chatting:

```bash
cat bigdoc.txt | uv run llc chat -m llama3 --continue
```

Interactive chat with image(s) on the first turn:

```bash
uv run llc chat -m gpt-4o-mini --image diagram.png
```

Completions streaming:

```bash
echo "Write a haiku about snow" | uv run llc completions -m gpt-3.5-turbo-instruct --stream
```

File-based system prompt plus inline addition:

```bash
uv run llc chat -m llama3 -S system_base.txt -s "You are concise." --stream
```

Key flags
---------

- `--continue` / `-C`: when stdin is piped, treat that text as the first user
  message, send it, print the reply, then continue in the interactive REPL.
- `--stream`: enable server-sent events incremental streaming output.
- `--show-reasoning` (chat only): with `--stream`, show provider reasoning
  (`reasoning_content` or `reasoning`) on stderr when available. It is hidden
  by default; the answer remains on stdout.
- `--readline-history` / `--no-readline-history` (chat and completions):
  enable or disable interactive prompt history. It is off by default; when off,
  an existing history file is neither read nor changed.
- `--system`: provide one or more system messages.
- `--system-file` / `-S`: provide one or more files whose entire contents are
  sent as separate system messages.
- `--image`: provide one or more image files added to the first user turn.

Exit the interactive loop with `/exit` or Ctrl-D. Piped `--continue` requires a
controlling terminal; without one it exits with an error before sending input.

When enabled, interactive readline history is saved in `~/.llc_history` and may contain
sensitive prompts. The CLI restricts the file to the current user (mode 0600)
and replaces it on save. Delete the file when no longer needed; filesystem
backups and other copies are not removed. History is unavailable if readline
or the history file cannot be used.

Environment variables
---------------------

- `OPENAI_API_BASE` overrides the base URL. Default:
  `http://localhost:11434/v1`
- `OPENAI_API_KEY` sets the bearer token.
