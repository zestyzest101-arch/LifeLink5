import os
import sys
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from services import ai


class FakeMessage:
    content = "Hello from a generated language model response."


class FakeChoice:
    message = FakeMessage()


class FakeCompletion:
    choices = [FakeChoice()]


class FakeClient:
    last_kwargs = None

    def __init__(self, **kwargs):
        FakeClient.client_kwargs = kwargs
        self.chat = types.SimpleNamespace(completions=self)

    def create(self, **kwargs):
        FakeClient.last_kwargs = kwargs
        return FakeCompletion()


class AITests(unittest.TestCase):
    def test_missing_token_explains_setup(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch.object(ai, "_get_secret", return_value=""):
                self.assertIn("HF_TOKEN", ai.answer_with_ai("Hello"))

    def test_calls_real_model_client_and_returns_generated_text(self):
        fake_module = types.SimpleNamespace(InferenceClient=FakeClient)
        with patch.dict(sys.modules, {"huggingface_hub": fake_module}):
            with patch.object(ai, "_get_secret", side_effect=lambda name, default="": "test-token" if name == "HF_TOKEN" else default):
                answer = ai.answer_with_ai("Hello", [{"role": "user", "content": "Earlier question"}])
        self.assertEqual(answer, "Hello from a generated language model response.")
        self.assertEqual(FakeClient.client_kwargs["api_key"], "test-token")
        self.assertTrue(any(m["role"] == "system" for m in FakeClient.last_kwargs["messages"]))
        self.assertTrue(any(m.get("content") == "Earlier question" for m in FakeClient.last_kwargs["messages"]))


if __name__ == "__main__":
    unittest.main()
