import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from lusy_ai_toolkit import parse_object, redact, retry
from lusy_ai_toolkit.providers import openai_text, anthropic_text


class ToolkitTests(unittest.TestCase):
    def test_json(self):
        self.assertEqual(parse_object('```json\n{"ok":true}\n```'), {"ok": True})

    def test_invalid_json(self):
        for text in ('[]', '{"a":1,"a":2}', '{"a":NaN}', '{"a":1} trailing'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_object(text)

    def test_redact(self):
        original = {"nested": [{"API-Key": "private", "ok": 1}]}
        self.assertEqual(redact(original), {"nested": [{"API-Key": "[REDACTED]", "ok": 1}]})
        self.assertEqual(original["nested"][0]["API-Key"], "private")

    def test_retry(self):
        operation = Mock(side_effect=[TimeoutError(), TimeoutError(), "ok"])
        sleep = Mock()
        self.assertEqual(retry(operation, retry_on=(TimeoutError,), sleep=sleep), "ok")
        self.assertEqual([x.args[0] for x in sleep.call_args_list], [0.25, 0.5])

    def test_no_retry_unlisted_exception(self):
        operation = Mock(side_effect=ValueError("bad"))
        with self.assertRaises(ValueError):
            retry(operation, retry_on=(TimeoutError,), sleep=Mock())
        self.assertEqual(operation.call_count, 1)

    def test_exhaustion(self):
        with self.assertRaises(TimeoutError):
            retry(Mock(side_effect=TimeoutError), attempts=1, retry_on=(TimeoutError,))

    def test_openai_adapter(self):
        client = Mock()
        client.responses.create.return_value.output_text = "ok"
        self.assertEqual(openai_text("hi", model="example", client=client), "ok")
        client.responses.create.assert_called_once_with(model="example", input="hi")

    def test_anthropic_adapter(self):
        client = Mock()
        client.messages.create.return_value.content = [
            SimpleNamespace(type="text", text="ok"), SimpleNamespace(type="tool_use")]
        self.assertEqual(anthropic_text("hi", model="example", client=client), "ok")


if __name__ == "__main__":
    unittest.main()
