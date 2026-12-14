import io
import json
import unittest
from unittest.mock import patch

import vlp
from benchmark import run as bench


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class EndpointTests(unittest.TestCase):
    def call(self, env, path="responses", payload=None):
        seen = {}

        def fake(request, timeout=None):
            seen.update(url=request.full_url, headers={k.lower(): v for k, v in request.header_items()}, body=json.loads(request.data), timeout=timeout)
            return FakeResponse(b'{"output": []}')

        with patch.dict("os.environ", env, clear=False), patch("urllib.request.urlopen", fake), patch.object(vlp, "load_local_env"):
            vlp._post_json(path, payload or {})
        return seen

    def test_loopback_endpoint_never_receives_the_api_key(self):
        seen = self.call({"OPENAI_BASE_URL": "http://localhost:11434/v1/", "OPENAI_API_KEY": "sk-secret"})
        self.assertEqual(seen["url"], "http://localhost:11434/v1/responses")
        self.assertNotIn("authorization", seen["headers"])
        self.assertGreaterEqual(seen["timeout"], 900)

    def test_remote_endpoint_uses_key_and_requires_it(self):
        seen = self.call({"OPENAI_BASE_URL": "https://example.test/v1", "OPENAI_API_KEY": "sk-x"}, "embeddings")
        self.assertEqual((seen["url"], seen["headers"]["authorization"], seen["timeout"]), ("https://example.test/v1/embeddings", "Bearer sk-x", 90))
        with patch.dict("os.environ", {"OPENAI_BASE_URL": "https://example.test/v1", "OPENAI_API_KEY": ""}), patch.object(vlp, "load_local_env"):
            with self.assertRaises(vlp.VLPError):
                vlp._post_json("responses", {})

    def test_reasoning_parameter_is_only_sent_to_remote_endpoints(self):
        for url, expected in [("http://127.0.0.1:1234/v1", False), ("https://api.openai.com/v1", True)]:
            with patch.dict("os.environ", {"OPENAI_BASE_URL": url, "OPENAI_API_KEY": "k", "OPENAI_STRUCTURED_API": "",
                                           "OPENAI_REASONING_EFFORT": ""}), patch.object(vlp, "load_local_env"), \
                    patch.object(vlp, "_post_json", return_value={"output": []}) as post:
                with self.assertRaises(vlp.VLPError):
                    vlp._structured_response("n", "i", {}, {})
            self.assertEqual("reasoning" in post.call_args.args[1], expected, url)
            if expected:
                self.assertEqual(post.call_args.args[1]["reasoning"], {"effort": "low"})


class BenchmarkResilienceTests(unittest.TestCase):
    def test_a_failing_case_is_recorded_and_the_run_continues(self):
        def flaky(payload):
            if payload["id"] == "case_01":
                raise vlp.VLPError("boom")
            return []

        result = bench.evaluate(flaky)
        self.assertEqual(result["errors"], 1)
        self.assertEqual(len(result["cases"]), 21)
        self.assertIn("error", result["cases"][0])


if __name__ == "__main__":
    unittest.main()
