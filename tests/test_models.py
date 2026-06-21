import unittest

from llm_connector.llc import fetch_models, filter_models, model_display_name, model_matches_query


class DummyResponse:
    def __init__(self, payload, status_code=200, text=""):
        self._payload = payload
        self.status_code = status_code
        self.text = text
        self.encoding = None

    def json(self):
        return self._payload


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
        self.assertTrue(model_matches_query(model, "*:gpt-4o*"))
        self.assertTrue(model_matches_query(model, "OPENAI:*MINI"))
        self.assertFalse(model_matches_query(model, "gpt*"))
        self.assertFalse(model_matches_query(model, "anthropic:*"))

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
