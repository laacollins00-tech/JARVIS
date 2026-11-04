"""Pin and response-contract tests for the selected Gemma 4 E4B model.

These use synthetic provider responses; they do not claim real CPU performance.
"""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from jarvis import local_ai
from jarvis.chat_preview import ChatPreview
from jarvis.local_ai import Ollama, configured_backend, local_model_health

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MODEL = "gemma4:e4b-it-q4_K_M"
EXPECTED_DIGEST = "dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c"


class GemmaModelPinTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "local_model.json").read_text(encoding="utf-8"))

    def test_exact_operator_installed_pin(self):
        self.assertEqual(self.config, {
            "model": EXPECTED_MODEL, "digest": EXPECTED_DIGEST, "enabled": True,
        })
        self.assertEqual(local_ai.MODEL, EXPECTED_MODEL)
        self.assertEqual(local_ai.PROCESSING, "local-ollama-gemma4-e4b-q4")
        self.assertEqual(ChatPreview.CONTEXT["model"], EXPECTED_MODEL)
        self.assertEqual(local_ai.CONTEXT_TOKENS, 4096)
        self.assertNotIn("qwen", local_ai.SYSTEM.lower())

    def test_backend_reads_exact_digest_without_repinning(self):
        backend = configured_backend(ROOT)
        self.assertIsInstance(backend, Ollama)
        self.assertEqual(backend.expected_digest, EXPECTED_DIGEST)

    def test_real_model_identity_checked_before_generation(self):
        response = {
            "model": EXPECTED_MODEL, "done": True, "done_reason": "stop",
            "message": {"role": "assistant", "content": "Hello.", "thinking": ""},
            "prompt_eval_count": 8, "eval_count": 3,
        }
        with patch.object(Ollama, "verify") as verify, \
             patch("jarvis.local_ai.local_request", return_value=response) as request:
            result = Ollama(EXPECTED_DIGEST).generate_messages(
                [{"role": "system", "content": "Be concise."},
                 {"role": "user", "content": "Hello"}], max_tokens=96, timeout=240
            )
            verify.assert_called_once_with()
        self.assertEqual(result["text"], "Hello.")
        payload = request.call_args.args[1]
        self.assertEqual(payload["model"], EXPECTED_MODEL)
        self.assertFalse(payload["think"])
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["options"], {
            "temperature": 0, "num_ctx": 4096, "num_predict": 96,
        })
        self.assertNotIn("tools", payload)
        self.assertEqual(request.call_args.args[2], 240)

    def test_local_health_does_not_change_installed_pin(self):
        calls = []
        def provider(path, payload=None, timeout=3):
            calls.append(path)
            if path == "/api/tags":
                return {"models": [{"name": EXPECTED_MODEL, "digest": EXPECTED_DIGEST}]}
            if path == "/api/show":
                return {"model_info": {"general.architecture": "gemma4"}}
            raise AssertionError("unexpected endpoint")
        result = local_model_health(ROOT, request=provider)
        self.assertEqual(result["state"], "ready")
        self.assertEqual(calls, ["/api/tags", "/api/show"])
        self.assertFalse(result["generation_tested"])

    def test_original_qwen_digest_cannot_authorize_gemma(self):
        original_digest = "f3817196d142eaf72ce79dfebe53dcb20bd21da87ce13e138a8f8e10a866b3a4"
        with patch("jarvis.local_ai.local_request", return_value={
            "models": [{"name": EXPECTED_MODEL, "digest": EXPECTED_DIGEST}],
        }):
            with self.assertRaises(ValueError):
                Ollama(original_digest).verify()

    def test_no_auto_weights_download_or_deletion(self):
        source = (ROOT / "jarvis/local_ai.py").read_text(encoding="utf-8")
        for forbidden in ("ollama pull", "ollama rm", "subprocess.Popen", "os.remove(",
                          "requests.get(", "https://"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
