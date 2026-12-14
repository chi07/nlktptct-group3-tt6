"""Optional OpenAI-compatible *chat-completions* provider for the VLP pipeline.

Works with GreenNode (GLM 5.3), OpenRouter, Groq, DeepSeek or any OpenAI-compatible endpoint. Nothing here runs unless
``install()`` is called, so the shared pipeline keeps its default behavior (vlp.py's
OPENAI_BASE_URL + /responses path). When installed it replaces, in-process only:
``vlp._structured_response``, ``vlp._embeddings`` and ``vlp.configured_model``.

Environment (also read from codetrust/.env): ``LLM_BASE_URL`` (or just ``OPENROUTER_API_KEY``,
which selects OpenRouter), ``LLM_API_KEY`` (falls back to OPENROUTER_API_KEY / GROQ_API_KEY /
OPENAI_API_KEY by host), ``LLM_MODEL`` (required; free model ids rotate), ``LLM_MAX_TOKENS``,
``LLM_TIMEOUT``, ``LLM_REASONING_EFFORT`` (default low), ``EMBEDDING_PROVIDER`` (lexical|remote), ``EMBEDDING_BASE_URL``,
``EMBEDDING_MODEL``, ``EMBEDDING_API_KEY``.
"""

from __future__ import annotations

import inspect
import json
import os
import re
import time
import urllib.error
import urllib.request
import zlib
from typing import Any
from urllib.parse import urlparse

import vlp
import vlp_patch

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
LOOPBACK = {"localhost", "127.0.0.1", "::1"}


class VLPQuotaError(vlp.VLPError):
    """Provider quota or daily limit is exhausted; retrying today cannot succeed."""


class VLPFormatError(vlp.VLPError):
    """The provider failed to produce schema-valid JSON (retryable with another temperature)."""


def _env(name: str) -> str:
    vlp.load_local_env()
    return os.environ.get(name, "").strip()


def base_url() -> str:
    explicit = _env("LLM_BASE_URL").rstrip("/")
    if explicit:
        return explicit
    if _env("OPENAI_STRUCTURED_API").lower() == "chat_completions":
        return vlp.base_url()
    return OPENROUTER_BASE_URL if _env("OPENROUTER_API_KEY") else ""


def configured() -> bool:
    return bool(base_url())


def is_local(url: str | None = None) -> bool:
    return urlparse(url or base_url()).hostname in LOOPBACK


def api_key(url: str) -> str:
    key = _env("LLM_API_KEY")
    if key:
        return key
    for host, name in (("openrouter.ai", "OPENROUTER_API_KEY"), ("groq.com", "GROQ_API_KEY")):
        if host in url:
            return _env(name)
    return _env("OPENAI_API_KEY")


def model() -> str:
    return _env("LLM_MODEL") or (vlp.configured_model() if _env("OPENAI_STRUCTURED_API").lower() == "chat_completions" else "")


def reasoning_effort() -> str:
    """Sent as ``reasoning_effort``; team default is low. Set LLM_REASONING_EFFORT=none to omit it."""
    return _env("LLM_REASONING_EFFORT") or "low"


def embedding_mode() -> str:
    mode = _env("EMBEDDING_PROVIDER").lower()
    return mode if mode in {"remote", "lexical"} else ("remote" if _env("EMBEDDING_BASE_URL") else "lexical")


def embedding_model() -> str:
    return "lexical-hash-v1" if embedding_mode() == "lexical" else (_env("EMBEDDING_MODEL") or "text-embedding-3-small")


def provider_info() -> dict[str, str]:
    """Non-secret description of the active provider, for result provenance."""
    return {"api": "chat_completions", "base_url": base_url(), "model": model(), "embedding": embedding_model(),
            "reasoning_effort": reasoning_effort()}


def post_json(url: str, payload: dict[str, Any], key: str) -> dict[str, Any]:
    if not key and not is_local(url):
        raise vlp.VLPError("Chưa cấu hình khóa API mô hình ở máy chủ.")
    headers = {"Content-Type": "application/json", "User-Agent": "codetrust-client/1.0"}  # Cloudflare blocks urllib's default UA
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers=headers, method="POST")
    timeout = float(_env("LLM_TIMEOUT") or (900 if is_local(url) else 180))
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                with exc:
                    detail = exc.read().decode("utf-8", "replace")
            except (OSError, ValueError):  # ValueError: body already closed
                pass
            if exc.code == 429:
                try:
                    error = json.loads(detail).get("error", {})
                except (json.JSONDecodeError, AttributeError):
                    error = {}
                code, message = str(error.get("code", "")).lower(), str(error.get("message", "")).lower()
                quota_terms = ("insufficient_quota", "billing quota", "run out of credits", "no balance left",
                               "free-models-per-day", "per-day", "daily limit", "per day", "(tpd)", "(rpd)")
                if code == "insufficient_quota" or any(term in message for term in quota_terms):
                    raise VLPQuotaError("Nhà cung cấp báo hết quota hoặc hạn mức ngày; hãy đổi model hoặc chờ sang ngày mới.") from None
                if attempt < 4:
                    try:
                        delay = min(float(exc.headers.get("Retry-After", 2 ** (attempt + 2))), 30.0)
                    except (TypeError, ValueError):
                        delay = float(2 ** (attempt + 2))
                    time.sleep(max(delay, 0.5))
                    continue
                raise vlp.VLPError("Nhà cung cấp tiếp tục giới hạn tốc độ sau khi đã thử lại có giãn cách.") from None
            # Never forward provider bodies: they can echo submitted text.
            if exc.code == 400 and "json_validate_failed" in detail:
                raise VLPFormatError("Mô hình không sinh được JSON đúng schema.") from None
            if exc.code in {401, 403}:
                raise vlp.VLPError("Nhà cung cấp từ chối khóa API hoặc quyền truy cập.") from None
            if exc.code == 404:
                raise vlp.VLPError("Nhà cung cấp không tìm thấy model hoặc endpoint (kiểm tra LLM_MODEL, LLM_BASE_URL).") from None
            raise vlp.VLPError(f"Dịch vụ mô hình trả lỗi HTTP {exc.code}.") from None
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            raise vlp.VLPError("Không kết nối hoặc không đọc được phản hồi từ dịch vụ mô hình.") from None
    raise vlp.VLPError("Dịch vụ mô hình không hoàn tất yêu cầu.")


def conforms(schema: dict[str, Any], value: Any) -> bool:
    """Minimal JSON-schema check for providers that only guarantee valid JSON."""
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict) or any(n not in value for n in schema.get("required", [])):
            return False
        return all(conforms(sub, value[n]) for n, sub in schema.get("properties", {}).items() if n in value)
    if kind == "array":
        return isinstance(value, list) and all(conforms(schema.get("items", {}), row) for row in value)
    if kind == "string":
        return isinstance(value, str) and ("enum" not in schema or value in schema["enum"])
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return (isinstance(value, (int, float)) and not isinstance(value, bool)
                and schema.get("minimum", value) <= value <= schema.get("maximum", value))
    if kind == "boolean":
        return isinstance(value, bool)
    return True


def parse_json_text(text: str) -> Any:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return json.loads(text)


def structured_response(name: str, instructions: str, data: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    base, mdl = base_url(), model()
    if not mdl:
        raise vlp.VLPError("Chưa cấu hình LLM_MODEL cho nhà cung cấp đã chọn.")
    # Not every provider enforces strict schemas, so the schema is also stated in the prompt.
    # Format failures retry with higher temperature (greedy decoding can loop on repetition).
    system = (instructions + "\nRespond with a single JSON object that exactly matches this JSON schema "
              "(use these exact key names):\n" + json.dumps(schema, ensure_ascii=False))
    response: dict[str, Any] = {}
    for temperature in (0, 0.3, 0.6):
        payload = {
            "model": mdl, "temperature": temperature, "max_tokens": int(_env("LLM_MAX_TOKENS") or 8000),
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
            "response_format": {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}},
        }
        if reasoning_effort().lower() != "none":
            payload["reasoning_effort"] = reasoning_effort()
        try:
            response = post_json(f"{base}/chat/completions", payload, api_key(base))
            break
        except VLPFormatError:
            continue
    else:
        raise vlp.VLPError("Mô hình không sinh được JSON đúng schema sau nhiều lần thử.")
    if not isinstance(response, dict) or response.get("error") or not response.get("choices"):
        raise vlp.VLPError("Dịch vụ mô hình không trả về kết quả hợp lệ.")
    content = response["choices"][0].get("message", {}).get("content") or ""
    try:
        result = parse_json_text(content)
    except (json.JSONDecodeError, IndexError):
        raise vlp.VLPError("Mô hình không trả về JSON hợp lệ.") from None
    row_schema = schema.get("properties", {}).get("items", {}).get("items", {})
    if isinstance(result, dict) and isinstance(result.get("items"), list):
        result["items"] = [row for row in result["items"] if conforms(row_schema, row)]
        return result
    # Non-array schemas (e.g. contract/repair suggestions): accept only a conforming object.
    if isinstance(result, dict) and conforms(schema, result):
        return result
    raise vlp.VLPError("Mô hình không trả về kết quả đúng cấu trúc.")


def _lexical_tokens(text: str) -> list[str]:
    words = re.findall(r"[^\W_]+", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text).lower())
    tokens = [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words]
    return tokens + [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]


def lexical_embeddings(texts: list[str], dim: int = 1024) -> list[list[float]]:
    vectors = []
    for text in texts:
        vector = [0.0] * dim
        for token in _lexical_tokens(text):
            vector[zlib.crc32(token.encode("utf-8")) % dim] += 1.0
        vectors.append(vector)
    return vectors


def embeddings(texts: list[str]) -> list[list[float]]:
    if embedding_mode() == "lexical":
        return lexical_embeddings(texts)
    base = _env("EMBEDDING_BASE_URL").rstrip("/") or base_url()
    key = _env("EMBEDDING_API_KEY") or api_key(base)
    vectors: list[list[float]] = []
    for start in range(0, len(texts), 128):
        result = post_json(f"{base}/embeddings", {"model": embedding_model(), "input": texts[start:start + 128],
                                                  "encoding_format": "float"}, key)
        vectors.extend(row["embedding"] for row in sorted(result["data"], key=lambda row: row["index"]))
    return vectors


EXPECTED = {"_structured_response": ["name", "instructions", "data", "schema"], "_embeddings": ["texts"],
            "configured_model": [], "run_vlp": ["review"]}


def check_compat() -> None:
    """Fail loudly if upstream changed a function this add-on replaces."""
    for name, params in EXPECTED.items():
        actual = list(inspect.signature(getattr(vlp, name)).parameters)
        if actual != params:
            raise RuntimeError(f"vlp.{name} đổi chữ ký ({actual} != {params}); cần cập nhật llm_provider.py.")


def install() -> bool:
    """Activate the provider if one is configured. Returns False (and changes nothing) otherwise."""
    if not configured():
        return False
    check_compat()
    vlp_patch.patch("_structured_response", structured_response)
    vlp_patch.patch("_embeddings", embeddings)
    vlp_patch.patch("configured_model", model)

    def with_provenance(original):
        def run(review):
            out = original(review)
            out.setdefault("vlp", {}).update({
                "provider": provider_info(), "embedding_model": embedding_model(),
                "endpoint_host": urlparse(base_url()).hostname, "endpoint_local": is_local(),
            })
            return out
        return run

    vlp_patch.wrap("run_vlp", with_provenance)
    return True
