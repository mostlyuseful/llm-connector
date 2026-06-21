"""OpenAI-compatible CLI client for OpenAI-style Completions and Chat (vision) endpoints.

Usage examples:
- Piped, single-shot chat:
    echo "Explain photosynthesis" | uv run llc chat -u http://localhost:11434/v1 -m llama3
- Piped, then continue interactively (document ingest + Q&A):
    cat bigdoc.txt | uv run llc chat -u http://localhost:11434/v1 -m llama3 --continue
- Interactive, chat with images:
    uv run llc chat -u http://localhost:11434/v1 -m gpt-4o-mini --image ./diagram.png
- Piped, completions streaming:
    echo "Write a haiku about snow" | uv run llc completions -u http://localhost:11434/v1 -m gpt-3.5-turbo-instruct --stream
"""

import atexit
import base64
import io
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

import requests
import typer
from PIL import Image
from rich.console import Console

try:
    import readline  # type: ignore
except Exception:  # pragma: no cover
    readline = None  # Fallback if readline is unavailable

APP = typer.Typer(add_completion=False, help="OpenAI-compatible CLI client with chat and completions.")
TIMEOUT_SECONDS = 600
HISTORY_FILE = os.path.expanduser("~/.llc_history")


def force_utf8_stdio() -> None:
    try:
        sys.stdin.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        try:
            if hasattr(sys.stdin, "buffer"):
                sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")  # type: ignore[assignment]
        except Exception:
            pass
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        try:
            if hasattr(sys.stdout, "buffer"):
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")  # type: ignore[assignment]
        except Exception:
            pass
    try:
        sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        try:
            if hasattr(sys.stderr, "buffer"):
                sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")  # type: ignore[assignment]
        except Exception:
            pass


def default_base_url() -> str:
    """Default base URL from env or fallback."""
    return os.environ.get("OPENAI_API_BASE", "http://localhost:11434/v1")


def default_token() -> Optional[str]:
    """Default token from env (if any)."""
    return os.environ.get("OPENAI_API_KEY", "")


def ensure_base_v1(url: str) -> str:
    """Ensure the base URL ends with /v1 exactly once."""
    u = url.rstrip("/")
    if u.endswith("/v1"):
        return u
    return f"{u}/v1"


def build_headers(token: Optional[str], stream: bool = False) -> Dict[str, str]:
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if stream:
        headers["Accept"] = "text/event-stream"
    return headers


def is_piped_input() -> bool:
    try:
        return not sys.stdin.isatty()
    except Exception:
        return True


def read_stdin_text() -> str:
    data = sys.stdin.read()
    if data.endswith("\n"):
        data = data[:-1]  # strip one trailing newline only
    return data


def encode_image_to_data_url(path: Path) -> str:
    im = Image.open(path)
    with io.BytesIO() as buf:
        im.save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def stream_sse_lines(resp: requests.Response) -> Iterator[Dict[str, Any]]:
    """Yield JSON objects from an SSE stream, stopping on [DONE]."""
    for raw in resp.iter_lines(decode_unicode=True):
        if not raw:
            continue
        line = raw.strip()
        if not line or line.startswith(":"):
            continue
        if line.startswith("data:"):
            payload = line[len("data:") :].strip()
        else:
            # Ignore non-SSE lines
            continue
        if payload == "[DONE]":
            break
        try:
            obj = json.loads(payload)
        except Exception:
            continue
        yield obj


def _text_from_content_parts(parts: Any) -> str:
    # parts may be a string or a list of content parts
    if isinstance(parts, str):
        return parts
    if isinstance(parts, list):
        out: List[str] = []
        for p in parts:
            if isinstance(p, dict) and p.get("type") == "text" and isinstance(p.get("text"), str):
                out.append(p["text"])
        return "".join(out)
    return ""


def extract_text_from_chat_chunk(obj: Dict[str, Any]) -> str:
    """Extract textual delta from chat SSE chunk (OpenAI-compatible)."""
    try:
        choices = obj.get("choices") or []
        if not choices:
            return ""
        delta = choices[0].get("delta") or {}
        if "content" in delta:
            return _text_from_content_parts(delta["content"])
    except Exception:
        pass
    return ""


def extract_text_from_completions_chunk(obj: Dict[str, Any]) -> str:
    """Extract textual delta from completions SSE chunk."""
    try:
        choices = obj.get("choices") or []
        if not choices:
            return ""
        text = choices[0].get("text")
        if isinstance(text, str):
            return text
    except Exception:
        pass
    return ""


def print_stream(tokens_iter: Iterator[str], interactive: bool, console: Optional[Console] = None) -> str:
    """Print tokens incrementally; return accumulated text."""
    acc: List[str] = []
    if interactive and console is None:
        console = Console()
    for token in tokens_iter:
        if not token:
            continue
        acc.append(token)
        if interactive:
            assert console is not None
            console.print(token, style="green", end="", markup=False)
            console.file.flush()
        else:
            sys.stdout.write(token)
            sys.stdout.flush()
    if interactive and console is not None:
        console.print()  # newline after stream
    return "".join(acc)


def setup_readline() -> None:
    if readline is None:
        return
    try:
        readline.read_history_file(HISTORY_FILE)  # type: ignore
    except Exception:
        pass
    atexit.register(save_history)


def save_history() -> None:
    if readline is None:
        return
    try:
        readline.write_history_file(HISTORY_FILE)  # type: ignore
    except Exception:
        pass


def chat_request(
    endpoint: str,
    headers: Dict[str, str],
    messages: List[Dict[str, Any]],
    stream: bool,
) -> requests.Response:
    payload = {
        "model": None,
        "messages": messages,
        "stream": stream,
    }  # model set by caller later
    # The caller injects model into payload to avoid copying messages list here
    return requests.post(endpoint, headers=headers, json=payload, timeout=TIMEOUT_SECONDS, stream=stream)


def completions_request(
    endpoint: str,
    headers: Dict[str, str],
    model: str,
    prompt: str,
    stream: bool,
) -> requests.Response:
    payload = {"model": model, "prompt": prompt, "stream": stream}
    return requests.post(endpoint, headers=headers, json=payload, timeout=TIMEOUT_SECONDS, stream=stream)


def _nonstream_chat_text(obj: Dict[str, Any]) -> str:
    try:
        choice = (obj.get("choices") or [None])[0]
        if not choice:
            return ""
        msg = choice.get("message") or {}
        content = msg.get("content")
        return _text_from_content_parts(content)
    except Exception:
        return ""


def _nonstream_completions_text(obj: Dict[str, Any]) -> str:
    try:
        choice = (obj.get("choices") or [None])[0]
        if not choice:
            return ""
        text = choice.get("text")
        return text or ""
    except Exception:
        return ""


def _make_user_content(user_text: str, image_data_urls: List[str], include_images: bool) -> List[Dict[str, Any]]:
    parts: List[Dict[str, Any]] = [{"type": "text", "text": user_text}]
    if include_images:
        for url in image_data_urls:
            parts.append({"type": "image_url", "image_url": {"url": url}})
    return parts


@APP.command("completions")
def completions_cmd(
    url: str = typer.Option(
        default_base_url(),
        "--url",
        "-u",
        help="Base URL (default env OPENAI_API_BASE or http://localhost:11434/v1)",
    ),
    token: Optional[str] = typer.Option(default_token(), "--token", "-t", help="API token (default env OPENAI_API_KEY)"),
    model: str = typer.Option("gpt-4o-mini", "--model", "-m", help="Model name"),
    stream: bool = typer.Option(False, "--stream/--no-stream", help="Stream output incrementally"),
) -> None:
    base_v1 = ensure_base_v1(url)
    endpoint = f"{base_v1}/completions"
    headers = build_headers(token, stream=stream)

    if is_piped_input():
        prompt_text = read_stdin_text()
        try:
            resp = completions_request(endpoint, headers, model, prompt_text, stream)
            resp.encoding = "utf-8"
        except requests.RequestException as e:
            sys.stderr.write(f"Request error: {e}\n")
            raise typer.Exit(code=1)

        if resp.status_code >= 400:
            sys.stderr.write(f"HTTP {resp.status_code}: {resp.text}\n")
            raise typer.Exit(code=1)

        if stream:
            tokens = (extract_text_from_completions_chunk(obj) for obj in stream_sse_lines(resp))
            print_stream(tokens, interactive=False)
        else:
            try:
                data = resp.json()
            except Exception as e:
                sys.stderr.write(f"Invalid JSON response: {e}\n")
                raise typer.Exit(code=1)
            text = _nonstream_completions_text(data)
            sys.stdout.write(text)
            sys.stdout.flush()
        raise typer.Exit(code=0)
    else:
        console = Console()
        setup_readline()
        while True:
            try:
                user_text = console.input("[cyan]You:[/cyan] ")
            except EOFError:
                break
            if user_text.strip() == "/exit":
                break
            try:
                resp = completions_request(endpoint, headers, model, user_text, stream)
                resp.encoding = "utf-8"
            except requests.RequestException as e:
                console.print(f"[red]Request error: {e}[/red]")
                continue
            if resp.status_code >= 400:
                console.print(f"[red]HTTP {resp.status_code}: {resp.text}[/red]")
                continue
            if stream:
                tokens = (extract_text_from_completions_chunk(obj) for obj in stream_sse_lines(resp))
                print_stream(tokens, interactive=True, console=console)
            else:
                try:
                    data = resp.json()
                except Exception as e:
                    console.print(f"[red]Invalid JSON response: {e}[/red]")
                    continue
                text = _nonstream_completions_text(data)
                console.print(text, style="green")


@APP.command("chat")
def chat_cmd(
    url: str = typer.Option(
        default_base_url(),
        "--url",
        "-u",
        help="Base URL (default env OPENAI_API_BASE or http://localhost:11434/v1)",
    ),
    token: Optional[str] = typer.Option(default_token(), "--token", "-t", help="API token (default env OPENAI_API_KEY)"),
    model: str = typer.Option("gpt-4o-mini", "--model", "-m", help="Model name"),
    stream: bool = typer.Option(False, "--stream/--no-stream", help="Stream output incrementally"),
    system: List[str] = typer.Option(None, "--system", "-s", help="System prompt (repeatable)"),
    system_file: List[Path] = typer.Option(  # type: ignore
        None,
        "--system-file",
        "-S",
        help="Path to file whose full contents become a system prompt (repeatable)",
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        resolve_path=True,
    ),
    image: List[Path] = typer.Option(
        None,
        "--image",
        "-i",
        help="Image path to include on first user message (repeatable)",
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        resolve_path=True,
    ),
    continue_: bool = typer.Option(
        False,
        "--continue",
        "-C",
        help="After reading piped stdin as first user message, continue in interactive chat loop",
    ),
) -> None:
    base_v1 = ensure_base_v1(url)
    endpoint = f"{base_v1}/chat/completions"
    headers = build_headers(token, stream=stream)

    # Pre-encode images to data URLs
    image_data_urls: List[str] = []
    if image:
        for p in image:
            try:
                image_data_urls.append(encode_image_to_data_url(p))
            except Exception as e:
                if is_piped_input():
                    sys.stderr.write(f"Image error for {p}: {e}\n")
                    raise typer.Exit(code=1)
                else:
                    console = Console()
                    console.print(f"[red]Image error for {p}: {e}[/red]")

    def make_messages_base() -> List[Dict[str, Any]]:
        msgs: List[Dict[str, Any]] = []
        # First, add system messages from files (in order provided)
        if system_file:
            for f in system_file:
                try:
                    text = f.read_text(encoding="utf-8")
                except Exception as e:
                    # On piped single-shot mode we exit; otherwise show error and skip
                    if is_piped_input() and not continue_:
                        sys.stderr.write(f"System file error for {f}: {e}\n")
                        raise typer.Exit(code=1)
                    else:
                        console = Console()
                        console.print(f"[red]System file error for {f}: {e}[/red]")
                        continue
                msgs.append({"role": "system", "content": text})
        # Then add inline --system arguments
        if system:
            for s in system:
                if s is None:
                    continue
                msgs.append({"role": "system", "content": s})
        return msgs

    piped = is_piped_input()

    # Single-shot piped mode (default)
    if piped and not continue_:
        user_text = read_stdin_text()
        messages = make_messages_base()
        user_content = _make_user_content(user_text, image_data_urls, include_images=True)
        messages.append({"role": "user", "content": user_content})
        payload = {"model": model, "messages": messages, "stream": stream}
        try:
            resp = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=TIMEOUT_SECONDS,
                stream=stream,
            )
            resp.encoding = "utf-8"
        except requests.RequestException as e:
            sys.stderr.write(f"Request error: {e}\n")
            raise typer.Exit(code=1)

        if resp.status_code >= 400:
            sys.stderr.write(f"HTTP {resp.status_code}: {resp.text}\n")
            raise typer.Exit(code=1)

        if stream:
            tokens = (extract_text_from_chat_chunk(obj) for obj in stream_sse_lines(resp))
            print_stream(tokens, interactive=False)
        else:
            try:
                data = resp.json()
            except Exception as e:
                sys.stderr.write(f"Invalid JSON response: {e}\n")
                raise typer.Exit(code=1)
            text = _nonstream_chat_text(data)
            sys.stdout.write(text)
            sys.stdout.flush()
        raise typer.Exit(code=0)

    # Interactive loop (either pure interactive or piped + --continue)
    console = Console()
    setup_readline()
    messages = make_messages_base()
    first_turn = True

    # If we are in piped + --continue mode, stdin is a pipe and will be exhausted
    # after read_stdin_text(). For subsequent interactive turns we must read from
    # the controlling terminal instead of the (now closed) pipe. We attempt to
    # open /dev/tty for this purpose. If unavailable, we will exit gracefully.
    interactive_tty = None
    if piped and continue_:
        try:
            interactive_tty = open("/dev/tty", "r", encoding="utf-8", errors="replace")  # type: ignore[assignment]
        except Exception:
            interactive_tty = None  # No TTY available (e.g. running inside non-interactive pipeline)

    # If piped + --continue: process initial large document as first user turn
    if piped and continue_:
        user_text = read_stdin_text()
        user_content = _make_user_content(user_text, image_data_urls, include_images=True)
        messages.append({"role": "user", "content": user_content})
        payload = {"model": model, "messages": messages, "stream": stream}
        try:
            resp = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=TIMEOUT_SECONDS,
                stream=stream,
            )
            resp.encoding = "utf-8"
        except requests.RequestException as e:
            console.print(f"[red]Request error: {e}[/red]")
        else:
            if resp.status_code >= 400:
                console.print(f"[red]HTTP {resp.status_code}: {resp.text}[/red]")
            else:
                if stream:
                    tokens = (extract_text_from_chat_chunk(obj) for obj in stream_sse_lines(resp))
                    assistant_text = print_stream(tokens, interactive=True, console=console)
                else:
                    try:
                        data = resp.json()
                    except Exception as e:  # pragma: no cover - unlikely interactive parse issue
                        console.print(f"[red]Invalid JSON response: {e}[/red]")
                        assistant_text = ""
                    else:
                        assistant_text = _nonstream_chat_text(data)
                        console.print(assistant_text, style="green", markup=False)
                messages.append({"role": "assistant", "content": assistant_text})
                first_turn = False

    # If we expected to continue interactively but have no TTY, inform user & exit.
    if piped and continue_ and interactive_tty is None and not sys.stdin.isatty():
        console.print(
            "[red]No interactive TTY available after consuming piped input; cannot continue chat. Remove --continue or run from a terminal.[/red]"
        )
        return

    while True:
        try:
            if interactive_tty is not None:
                # Rich Console.input supports a 'stream' argument; use the real terminal
                user_text = console.input("[cyan]You:[/cyan] ", stream=interactive_tty)
            else:
                user_text = console.input("[cyan]You:[/cyan] ")
        except EOFError:
            break
        if user_text.strip() == "/exit":
            break
        user_content = _make_user_content(user_text, image_data_urls, include_images=first_turn)
        messages.append({"role": "user", "content": user_content})
        payload = {"model": model, "messages": messages, "stream": stream}
        try:
            resp = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=TIMEOUT_SECONDS,
                stream=stream,
            )
            resp.encoding = "utf-8"
        except requests.RequestException as e:
            console.print(f"[red]Request error: {e}[/red]")
            # Remove last user message on failure
            try:
                if messages and messages[-1].get("role") == "user":
                    messages.pop()
            except Exception:
                pass
            continue

        if resp.status_code >= 400:
            console.print(f"[red]HTTP {resp.status_code}: {resp.text}[/red]")
            try:
                if messages and messages[-1].get("role") == "user":
                    messages.pop()
            except Exception:
                pass
            continue

        if stream:
            tokens = (extract_text_from_chat_chunk(obj) for obj in stream_sse_lines(resp))
            assistant_text = print_stream(tokens, interactive=True, console=console)
        else:
            try:
                data = resp.json()
            except Exception as e:
                console.print(f"[red]Invalid JSON response: {e}[/red]")
                try:
                    if messages and messages[-1].get("role") == "user":
                        messages.pop()
                except Exception:
                    pass
                continue
            assistant_text = _nonstream_chat_text(data)
            console.print(assistant_text, style="green", markup=False)

        # Append assistant message to conversation
        messages.append({"role": "assistant", "content": assistant_text})
        first_turn = False


def main() -> None:
    force_utf8_stdio()
    APP()


if __name__ == "__main__":
    main()
