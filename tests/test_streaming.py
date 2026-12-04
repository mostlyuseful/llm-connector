import unittest
from unittest.mock import patch

import requests
import typer
from typer.testing import CliRunner

from llm_connector import llc


class Response:
    status_code = 200
    text = "failure"
    encoding = None

    def __init__(self, lines, error=None):
        self.lines = lines
        self.error = error
        self.closed = False

    def iter_lines(self, decode_unicode=True):
        yield from self.lines
        if self.error:
            raise self.error

    def close(self):
        self.closed = True


class StreamingTests(unittest.TestCase):
    def test_sse_multiline_comments_and_done(self):
        response = Response([": ping", "event: message", 'data: {"choices":', "data: []}", "", "data: [DONE]", ""])
        self.assertEqual(list(llc.stream_sse_lines(response)), [{"choices": []}])

    def test_bad_sse(self):
        cases = [
            (["data: {bad}", ""], "Invalid SSE JSON"),
            (["data: []", ""], "expected an object"),
            (['data: {"error": "oops"}', ""], "SSE error"),
            (["data: {}", ""], "Incomplete SSE"),
            (["data: [DONE]"], "Incomplete SSE"),
        ]
        for lines, message in cases:
            with self.subTest(lines=lines), self.assertRaisesRegex(ValueError, message):
                list(llc.stream_sse_lines(Response(lines)))

    def test_malformed_chat_shapes_do_not_crash(self):
        chunks = iter([{}, {"choices": {}}, {"choices": [None]}, {"choices": [{"delta": []}]}, {"choices": [{"delta": {"content": "ok"}}]}])
        self.assertEqual(list(llc.chat_stream_text(chunks)), ["ok"])

    def test_chat_cli_reasoning_is_opt_in(self):
        for show_reasoning in (False, True):
            with self.subTest(show_reasoning=show_reasoning):
                response = Response(
                    [
                        'data: {"choices":[{"delta":{"reasoning_content":"private reasoning","content":"answer"}}]}',
                        "",
                        "data: [DONE]",
                        "",
                    ]
                )
                args = ["chat", "--stream", "-m", "test"]
                if show_reasoning:
                    args.append("--show-reasoning")
                with (
                    patch.object(llc, "is_piped_input", return_value=True),
                    patch.object(llc, "chat_request", return_value=response),
                ):
                    result = CliRunner().invoke(llc.APP, args, input="hello")
                self.assertEqual(result.exit_code, 0, result.output)
                self.assertEqual(result.stdout, "answer")
                self.assertEqual(result.stderr, "[Reasoning] private reasoning\n" if show_reasoning else "")

    def test_chat_closes_response(self):
        for error in (None, requests.ConnectionError("disconnected")):
            with self.subTest(error=error):
                lines = ["data: [DONE]", ""] if error is None else []
                response = Response(lines, error)
                with patch.object(llc, "chat_request", lambda *args: response):
                    if error:
                        with self.assertRaisesRegex(RuntimeError, "Request error"):
                            llc._run_chat_exchange("", {}, "", [], True, False)
                    else:
                        self.assertEqual(llc._run_chat_exchange("", {}, "", [], True, False), "")
                self.assertTrue(response.closed)

    def test_piped_completions_closes_response(self):
        for error in (None, requests.ConnectionError("disconnected")):
            with self.subTest(error=error):
                lines = ["data: [DONE]", ""] if error is None else []
                response = Response(lines, error)
                with (
                    patch.object(llc, "is_piped_input", lambda: True),
                    patch.object(llc, "read_stdin_text", lambda: "hi"),
                    patch.object(llc, "completions_request", lambda *args: response),
                ):
                    with self.assertRaises(typer.Exit) as exc:
                        llc.completions_cmd(url="http://localhost", token=None, model="m", stream=True)
                self.assertEqual(exc.exception.exit_code, 1 if error else 0)
                self.assertTrue(response.closed)

    def test_interactive_completions_recovers_and_closes(self):
        response = Response([], requests.ConnectionError("disconnected"))
        inputs = iter(["hi", "/exit"])

        class Console:
            def input(self, prompt):
                return next(inputs)

            def print(self, *args, **kwargs):
                pass

        with (
            patch.object(llc, "Console", Console),
            patch.object(llc, "setup_readline"),
            patch.object(llc, "is_piped_input", lambda: False),
            patch.object(llc, "completions_request", lambda *args: response),
        ):
            llc.completions_cmd(url="http://localhost", token=None, model="m", stream=True)
        self.assertTrue(response.closed)

    def test_chat_http_error_closes(self):
        response = Response([])
        response.status_code = 500
        with patch.object(llc, "chat_request", lambda *args: response):
            with self.assertRaisesRegex(RuntimeError, "HTTP 500"):
                llc._run_chat_exchange("", {}, "", [], True, False)
        self.assertTrue(response.closed)
