"""Browser-test fixture ONLY: deterministic fake model, real HTTP API and CrossHair.

Not imported by the application. Never use this fixture as evidence of LLM quality.
"""
import os
import server


def fake_model(prompt, function_source, evidence):
    return {"revised_function": "def clamp(x: int, hi: int) -> int:\n    if x < 0:\n        return 0\n    return min(x, hi)",
            "explanation_vi": "Fixture kiểm thử: thêm giới hạn trên hi, giữ nguyên chữ ký."}


if __name__ == "__main__":
    os.environ["OPENAI_MODEL"] = "deterministic-test-fixture"
    os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:0/v1"
    server.propose_repair = fake_model
    app = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    print(f"http://127.0.0.1:{app.server_port}", flush=True)
    app.serve_forever()
