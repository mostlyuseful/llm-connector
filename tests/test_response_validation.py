import unittest

from llm_connector.llc import _nonstream_chat_text, _nonstream_completions_text


class ResponseValidationTest(unittest.TestCase):
    def test_rejects_errors_and_missing_choices(self):
        for parse in (_nonstream_chat_text, _nonstream_completions_text):
            for response in ({"error": {"message": "failed"}}, {}, [], {"choices": []}):
                with self.subTest(parse=parse, response=response), self.assertRaises(ValueError):
                    parse(response)

    def test_accepts_empty_text_but_not_missing_content(self):
        self.assertEqual(_nonstream_chat_text({"choices": [{"message": {"content": ""}}]}), "")
        self.assertEqual(_nonstream_completions_text({"choices": [{"text": ""}]}), "")
        with self.assertRaises(ValueError):
            _nonstream_chat_text({"choices": [{"message": {}}]})
        with self.assertRaises(ValueError):
            _nonstream_completions_text({"choices": [{}]})
