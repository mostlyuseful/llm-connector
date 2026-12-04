import contextlib
import io
import unittest

from llm_connector.llc import (
    _run_chat_exchange,
    chat_request,
    fetch_models,
    filter_models,
    model_display_name,
    model_matches_query,
    visible_model_window,
)


class DummyResponse:
    def __init__(self, payload=None, status_code=200, text="", json_error=None):
        self._payload = payload
        self.status_code = status_code
        self.text = text
        self.encoding = None
        self._json_error = json_error

    def json(self):
        if self._json_error is not None:
            raise self._json_error
        return self._payload


class DummyConsole:
    def __init__(self):
        self.calls = []

    def print(self, *args, **kwargs):
        self.calls.append((args, kwargs))


class ModelHelpersTest(unittest.TestCase):
    def test_filter_models_returns_all_models_for_empty_query(self):
        models = [
            {"id": "gpt-5.4", "owned_by": "openai"},
            {"id": "gpt-5.5", "owned_by": "openai"},
            {"id": "gpt-5.4", "owned_by": "nanogpt"},
        ]
        filtered = filter_models(models, "")
        self.assertEqual(filtered, models)

    def test_model_display_name_uses_owner_prefix(self):
        model = {"id": "gpt-5.4", "owned_by": "openai"}
        self.assertEqual(model_display_name(model), "openai:gpt-5.4")

    def test_model_display_name_falls_back_to_unknown_owner(self):
        self.assertEqual(model_display_name({"id": "gpt-5.4"}), "unknown:gpt-5.4")
        self.assertEqual(model_display_name({"id": "gpt-5.4", "owned_by": "   "}), "unknown:gpt-5.4")

    def test_filter_models_matches_prefixed_display_name(self):
        models = [
            {"id": "gpt-5.4", "owned_by": "openai"},
            {"id": "gpt-5.5", "owned_by": "openai"},
            {"id": "gpt-5.4", "owned_by": "nanogpt"},
        ]
        filtered = filter_models(models, "nano")
        self.assertEqual([model_display_name(model) for model in filtered], ["nanogpt:gpt-5.4"])

    def test_model_matches_query_is_case_insensitive_substring(self):
        model = {"id": "GPT-4o-Mini", "owned_by": "OpenAI"}
        self.assertTrue(model_matches_query(model, "mini"))
        self.assertTrue(model_matches_query(model, "OPENAI:gpt"))

    def test_model_matches_query_supports_star_globbing(self):
        model = {"id": "gpt-4o-mini", "owned_by": "openai"}
        self.assertTrue(model_matches_query(model, "openai:*mini"))
        self.assertTrue(model_matches_query(model, "openai:*"))
        self.assertTrue(model_matches_query(model, "*:gpt-4o*"))
        self.assertTrue(model_matches_query(model, "OPENAI:*MINI"))
        self.assertFalse(model_matches_query(model, "gpt*"))
        self.assertFalse(model_matches_query(model, "anthropic:*"))

    def test_visible_model_window_keeps_selected_item_in_view(self):
        models = [{"id": f"model-{i:02d}", "owned_by": "openai"} for i in range(20)]
        visible, start = visible_model_window(models, "", index=12, max_items=10)
        self.assertEqual(start, 7)
        self.assertEqual(len(visible), 10)
        self.assertEqual(model_display_name(visible[12 - start]), "openai:model-12")

    def test_visible_model_window_handles_no_matches(self):
        models = [{"id": "gpt-4o-mini", "owned_by": "openai"}]
        visible, start = visible_model_window(models, "anthropic", index=0, max_items=10)
        self.assertEqual(visible, [])
        self.assertEqual(start, 0)

    def test_chat_stream_displays_reasoning_but_returns_only_answer(self):
        from llm_connector.llc import chat_stream_text, print_stream

        chunks = iter(
            [
                {"choices": [{"delta": {"reasoning_content": "Think "}}]},
                {"choices": [{"delta": {"reasoning": "first"}}]},
                {"choices": [{"delta": {"content": "Answer"}}]},
                {"choices": []},
            ]
        )
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = print_stream(chat_stream_text(chunks, show_reasoning=True), interactive=False)
        self.assertEqual(result, "Answer")
        self.assertEqual(stdout.getvalue(), "Answer")
        self.assertEqual(stderr.getvalue(), "[Reasoning] Think first\n")

    def test_chat_request_includes_model_in_payload(self):
        import llm_connector.llc as llc

        original_post = llc.requests.post

        def fake_post(endpoint, headers, json, timeout, stream):
            self.assertEqual(json["model"], "gpt-4o-mini")
            self.assertEqual(json["messages"], [{"role": "user", "content": "hello"}])
            self.assertFalse(stream)
            return DummyResponse({"choices": [{"message": {"content": "ok"}}]})

        llc.requests.post = fake_post
        try:
            resp = chat_request(
                "http://example.test/v1/chat/completions",
                {"Authorization": "Bearer x"},
                "gpt-4o-mini",
                [{"role": "user", "content": "hello"}],
                False,
            )
        finally:
            llc.requests.post = original_post

        self.assertEqual(resp.json()["choices"][0]["message"]["content"], "ok")

    def test_run_chat_exchange_nonstream_interactive_prints_response(self):
        import llm_connector.llc as llc

        original_post = llc.requests.post

        def fake_post(endpoint, headers, json, timeout, stream):
            return DummyResponse({"choices": [{"message": {"content": "hello back"}}]})

        llc.requests.post = fake_post
        console = DummyConsole()
        try:
            text = _run_chat_exchange(
                "http://example.test/v1/chat/completions",
                {"Authorization": "Bearer x"},
                "gpt-4o-mini",
                [{"role": "user", "content": "hello"}],
                False,
                interactive=True,
                console=console,
            )
        finally:
            llc.requests.post = original_post

        self.assertEqual(text, "hello back")
        self.assertEqual(console.calls[0][0][0], "hello back")

    def test_fetch_models_raises_http_error_for_error_status(self):
        import llm_connector.llc as llc

        original_get = llc.requests.get

        def fake_get(url, headers, timeout):
            return DummyResponse(status_code=503, text="service unavailable")

        llc.requests.get = fake_get
        try:
            with self.assertRaises(llc.requests.HTTPError) as ctx:
                fetch_models("http://example.test/v1", {"Authorization": "Bearer x"})
        finally:
            llc.requests.get = original_get

        self.assertIn("HTTP 503", str(ctx.exception))
        self.assertIn("service unavailable", str(ctx.exception))

    def test_fetch_models_raises_value_error_for_invalid_json(self):
        import llm_connector.llc as llc

        original_get = llc.requests.get

        def fake_get(url, headers, timeout):
            return DummyResponse(json_error=ValueError("bad json"))

        llc.requests.get = fake_get
        try:
            with self.assertRaises(ValueError) as ctx:
                fetch_models("http://example.test/v1", {"Authorization": "Bearer x"})
        finally:
            llc.requests.get = original_get

        self.assertIn("Invalid JSON response", str(ctx.exception))

    def test_fetch_models_raises_value_error_for_missing_data_list(self):
        import llm_connector.llc as llc

        original_get = llc.requests.get

        def fake_get(url, headers, timeout):
            return DummyResponse({"object": "list"})

        llc.requests.get = fake_get
        try:
            with self.assertRaises(ValueError) as ctx:
                fetch_models("http://example.test/v1", {"Authorization": "Bearer x"})
        finally:
            llc.requests.get = original_get

        self.assertIn("expected a 'data' list", str(ctx.exception))

    def test_fetch_models_sorts_by_owner_then_model_id(self):
        import llm_connector.llc as llc

        original_get = llc.requests.get

        def fake_get(url, headers, timeout):
            self.assertTrue(url.endswith("/v1/models"))
            self.assertEqual(timeout, llc.TIMEOUT_SECONDS)
            return DummyResponse(
                {
                    "data": [
                        {"id": "gpt-5.5", "owned_by": "openai"},
                        {"id": "gpt-5.4", "owned_by": "nanogpt"},
                        {"id": "gpt-5.4", "owned_by": "openai"},
                    ]
                }
            )

        llc.requests.get = fake_get
        try:
            models = fetch_models("http://example.test/v1", {"Authorization": "Bearer x"})
        finally:
            llc.requests.get = original_get

        self.assertEqual(
            [model_display_name(model) for model in models],
            ["nanogpt:gpt-5.4", "openai:gpt-5.4", "openai:gpt-5.5"],
        )


if __name__ == "__main__":
    unittest.main()
