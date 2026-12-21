import io
import json
import os
import unittest
import urllib.error
from unittest.mock import patch

import llm_provider
import vlp
import vlp_patch

SCHEMA = vlp._schema_array(vlp._object({
    "quote": {"type": "string"},
    "kind": {"type": "string", "enum": ["behavior", "condition"]},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
}))
ENV_KEYS = ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL", "OPENAI_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY",
            "EMBEDDING_PROVIDER", "EMBEDDING_BASE_URL", "EMBEDDING_MODEL", "EMBEDDING_API_KEY", "LLM_MAX_TOKENS",
            "LLM_REASONING_EFFORT", "OPENAI_STRUCTURED_API", "OPENAI_BASE_URL", "OPENAI_MODEL")


def chat_reply(content):
    return {"choices": [{"message": {"content": content}}]}


class EnvCase(unittest.TestCase):
    def setUp(self):
        self.addCleanup(vlp_patch.restore)
        for patcher in (patch.dict(os.environ, {k: "" for k in ENV_KEYS}), patch.object(vlp, "load_local_env")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def env(self, **values):
        patcher = patch.dict(os.environ, values)
        patcher.start()
        self.addCleanup(patcher.stop)


class SelectionAndInstallTests(EnvCase):
    def test_unconfigured_install_changes_nothing(self):
        before = (vlp._structured_response, vlp._embeddings, vlp.configured_model, vlp.run_vlp)
        self.assertFalse(llm_provider.install())
        self.assertEqual(before, (vlp._structured_response, vlp._embeddings, vlp.configured_model, vlp.run_vlp))
        self.assertFalse(vlp_patch.installed())

    def test_reasoning_effort_defaults_to_low_and_can_be_omitted(self):
        self.env(LLM_BASE_URL="https://example.test/v1", LLM_API_KEY="k", LLM_MODEL="m")
        sent = []
        reply = chat_reply(json.dumps({"items": []}))
        with patch.object(llm_provider, "post_json", side_effect=lambda url, payload, key: sent.append(payload) or reply):
            llm_provider.structured_response("n", "i", {}, SCHEMA)
            self.env(LLM_REASONING_EFFORT="none")
            llm_provider.structured_response("n", "i", {}, SCHEMA)
        self.assertEqual(sent[0]["reasoning_effort"], "low")
        self.assertNotIn("reasoning_effort", sent[1])

    def test_structured_api_switch_routes_vlp_through_chat_completions(self):
        self.env(OPENAI_STRUCTURED_API="chat_completions", OPENAI_BASE_URL="https://example.test/v1",
                 OPENAI_API_KEY="k", OPENAI_MODEL="glm")
        self.assertEqual((llm_provider.base_url(), llm_provider.model()), ("https://example.test/v1", "glm"))
        with patch.object(llm_provider, "post_json", return_value=chat_reply(json.dumps({"items": []}))) as post:
            self.assertEqual(vlp._structured_response("n", "i", {}, SCHEMA), {"items": []})
        self.assertEqual(post.call_args.args[0], "https://example.test/v1/chat/completions")

    def test_openrouter_key_alone_selects_openrouter_with_local_embeddings(self):
        self.env(OPENROUTER_API_KEY="k", LLM_MODEL="m")
        self.assertEqual(llm_provider.base_url(), llm_provider.OPENROUTER_BASE_URL)
        self.assertEqual(llm_provider.api_key(llm_provider.base_url()), "k")
        self.assertEqual(llm_provider.embedding_mode(), "lexical")

    def test_key_is_chosen_by_host_and_explicit_key_wins(self):
        self.env(GROQ_API_KEY="g", OPENAI_API_KEY="o")
        self.assertEqual(llm_provider.api_key("https://api.groq.com/openai/v1"), "g")
        self.assertEqual(llm_provider.api_key("https://example.test/v1"), "o")
        self.env(LLM_API_KEY="x")
        self.assertEqual(llm_provider.api_key("https://api.groq.com/openai/v1"), "x")

    def test_embedding_provider_override(self):
        self.env(LLM_BASE_URL="https://example.test/v1", LLM_API_KEY="chat", EMBEDDING_PROVIDER="remote",
                 EMBEDDING_BASE_URL="https://emb.test/v1/", EMBEDDING_MODEL="e", EMBEDDING_API_KEY="ek")
        reply = {"data": [{"index": 1, "embedding": [2.0]}, {"index": 0, "embedding": [1.0]}]}
        with patch.object(llm_provider, "post_json", return_value=reply) as post:
            self.assertEqual(llm_provider.embeddings(["a", "b"]), [[1.0], [2.0]])
        url, payload, key = post.call_args.args
        self.assertEqual((url, payload["model"], key), ("https://emb.test/v1/embeddings", "e", "ek"))
        self.env(EMBEDDING_PROVIDER="lexical")  # explicit lexical wins even with EMBEDDING_BASE_URL set
        with patch.object(llm_provider, "post_json") as post:
            self.assertEqual(len(llm_provider.embeddings(["a"])), 1)
        post.assert_not_called()
        self.assertEqual(llm_provider.embedding_model(), "lexical-hash-v1")

    def test_install_patches_and_restore_undoes(self):
        self.env(LLM_BASE_URL="https://example.test/v1", LLM_MODEL="m")
        original = vlp._structured_response
        self.assertTrue(llm_provider.install())
        self.assertIs(vlp._structured_response, llm_provider.structured_response)
        self.assertEqual(vlp.configured_model(), "m")
        vlp_patch.restore()
        self.assertIs(vlp._structured_response, original)

    def test_signature_guard_matches_current_vlp(self):
        llm_provider.check_compat()  # fails loudly when upstream changes a replaced function

    def test_signature_guard_detects_upstream_change(self):
        with patch.object(vlp, "_embeddings", lambda texts, extra: []), self.assertRaises(RuntimeError):
            llm_provider.check_compat()

    def test_missing_model_raises_safe_error(self):
        self.env(OPENROUTER_API_KEY="k")
        with self.assertRaises(vlp.VLPError):
            llm_provider.structured_response("n", "i", {}, SCHEMA)


class ChatCompletionsTests(EnvCase):
    def setUp(self):
        super().setUp()
        self.env(LLM_BASE_URL="https://example.test/v1", LLM_API_KEY="secret", LLM_MODEL="m")

    def call(self, reply_or_exc, **kw):
        side = reply_or_exc if isinstance(reply_or_exc, list) else [reply_or_exc]
        with patch.object(llm_provider, "post_json", side_effect=side) as post:
            return llm_provider.structured_response("name", "instr", {"x": 1}, SCHEMA), post

    def test_request_uses_chat_completions_with_strict_schema_stated_in_prompt(self):
        good = json.dumps({"items": [{"quote": "a", "kind": "behavior", "confidence": 0.5}]})
        result, post = self.call(chat_reply(good))
        url, payload, key = post.call_args.args
        self.assertEqual((url, key), ("https://example.test/v1/chat/completions", "secret"))
        self.assertTrue(payload["messages"][0]["content"].startswith("instr"))
        self.assertIn('"required": ["items"]', payload["messages"][0]["content"])
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])
        self.assertEqual(result["items"][0]["quote"], "a")

    def test_rows_violating_schema_are_dropped(self):
        rows = [{"quote": "ok", "kind": "behavior", "confidence": 1}, {"quote": "no kind", "confidence": 0.1},
                {"quote": "bad enum", "kind": "constraint", "confidence": 0.1},
                {"quote": "bad range", "kind": "behavior", "confidence": 3}]
        result, _ = self.call(chat_reply(json.dumps({"items": rows})))
        self.assertEqual([r["quote"] for r in result["items"]], ["ok"])

    def test_fenced_json_is_accepted(self):
        result, _ = self.call(chat_reply('```json\n{"items": []}\n```'))
        self.assertEqual(result, {"items": []})

    def test_format_failure_retries_with_higher_temperature(self):
        result, post = self.call([llm_provider.VLPFormatError("x"), chat_reply(json.dumps({"items": []}))])
        self.assertEqual(result, {"items": []})
        self.assertEqual([c.args[1]["temperature"] for c in post.call_args_list], [0, 0.3])

    def test_persistent_format_failure_raises_after_three_tries(self):
        with patch.object(llm_provider, "post_json", side_effect=llm_provider.VLPFormatError("x")) as post, \
                self.assertRaises(vlp.VLPError):
            llm_provider.structured_response("n", "i", {}, SCHEMA)
        self.assertEqual(post.call_count, 3)

    def test_non_array_object_schema_is_supported(self):
        schema = vlp._object({"pre": {"type": "string"}, "raises": {"type": "array", "items": {"type": "string"}}})
        reply = chat_reply(json.dumps({"pre": "x > 0", "raises": ["ValueError"]}))
        with patch.object(llm_provider, "post_json", return_value=reply):
            self.assertEqual(llm_provider.structured_response("n", "i", {}, schema)["pre"], "x > 0")

    def test_invalid_replies_raise_safe_error(self):
        for reply in (chat_reply("not json"), chat_reply('{"units": []}'), {"error": {"message": "secret prompt"}}, {"choices": []}):
            with patch.object(llm_provider, "post_json", return_value=reply), self.assertRaises(vlp.VLPError) as ctx:
                llm_provider.structured_response("n", "i", {}, SCHEMA)
            self.assertNotIn("secret prompt", str(ctx.exception))


def http_429(message):
    body = json.dumps({"error": {"message": message, "code": "rate_limit_exceeded"}}).encode()
    return urllib.error.HTTPError("https://x.test", 429, "429", {}, io.BytesIO(body))


class QuotaTests(EnvCase):
    def post(self, message):
        with patch("urllib.request.urlopen", side_effect=http_429(message)), patch.object(llm_provider.time, "sleep"):
            llm_provider.post_json("https://x.test/v1", {}, "key")

    def test_daily_limit_is_a_quota_error(self):
        with self.assertRaises(llm_provider.VLPQuotaError):
            self.post("Rate limit reached on tokens per day (TPD): Limit 200000")

    def test_per_minute_limit_is_retried_not_quota(self):
        with self.assertRaises(vlp.VLPError) as ctx:
            self.post("Rate limit reached on tokens per minute (TPM): Limit 8000")
        self.assertNotIsInstance(ctx.exception, llm_provider.VLPQuotaError)


class LexicalTests(unittest.TestCase):
    def test_related_text_ranks_first_and_is_deterministic(self):
        texts = ["return the highest score", "Trả về `max(scores)` highest score", "Phát sinh `ValueError`"]
        v = llm_provider.lexical_embeddings(texts)
        self.assertEqual(v, llm_provider.lexical_embeddings(texts))
        self.assertGreater(vlp._cosine(v[0], v[1]), vlp._cosine(v[0], v[2]))
        self.assertEqual(llm_provider._lexical_tokens("highScores camelCase")[:3], ["high", "score", "camel"])


if __name__ == "__main__":
    unittest.main()
