import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import server
from benchmark import run as bench

SOURCE = '''import os

@decorator
def f(a, /, b: int = 2, *args: int, key: str = "x", flag=True, **kw: str):
    r = os.path.join(a, "z", sep=1, **kw)
    for i in range(3):
        pass
    else:
        r = 1
    while r:
        break
    else:
        r = 2
    raise ValueError("x") from None

def g():
    try:
        pass
    except KeyError as e:
        raise RuntimeError("y") from e
'''


def texts():
    review = server.analyze({"files": [{"path": "m.py", "content": SOURCE}], "ai_generated_files": ["m.py"], "prompt": "join"})
    return [item["text"] for item in review["statements"]]


class FidelityTests(unittest.TestCase):
    def test_signature_keeps_defaults_annotations_and_markers(self):
        sig = next(t for t in texts() if t.startswith("Khai báo hàm `f("))
        self.assertIn("f(a, /, b: int = 2, *args: int, key: str = 'x', flag = True, **kw: str)", sig)
        self.assertIn("@decorator", sig)

    def test_call_keeps_keyword_arguments(self):
        self.assertTrue(any("os.path.join(a, 'z', sep=1, **kw)" in t for t in texts() if t.startswith("Gọi")))

    def test_raise_cause_and_loop_else_are_described(self):
        found = texts()
        self.assertTrue(any("from None" in t for t in found))
        self.assertTrue(any("`from e`" in t or "nguyên nhân `e`" in t for t in found))
        self.assertEqual(sum("khối `else` của vòng lặp" in t for t in found), 2)

    def test_identifier_words_are_split(self):
        self.assertIn("order", server.words("order_total"))
        self.assertIn("total", server.words("orderTotal"))


class LocalServer:
    def __enter__(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        with urllib.request.urlopen(self.base + "/api/sample") as response:
            self.sample = json.load(response)
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()

    def post(self, headers):
        body = json.dumps({
            "snapshot_id": self.sample["id"], "ai_generated_files": self.sample["changed_files"],
        }).encode()
        request = urllib.request.Request(self.base + "/api/reviews/analyze", data=body, method="POST", headers=headers)
        try:
            with urllib.request.urlopen(request) as response:
                return response.status
        except urllib.error.HTTPError as exc:
            exc.close()
            return exc.code


class RequestGuardTests(unittest.TestCase):
    def test_cross_site_and_rebinding_requests_are_rejected(self):
        with LocalServer() as srv:
            self.assertEqual(srv.post({"Content-Type": "application/json"}), 201)
            self.assertEqual(srv.post({"Content-Type": "text/plain"}), 403)
            self.assertEqual(srv.post({"Content-Type": "application/json", "Origin": "http://evil.example"}), 403)
            self.assertEqual(srv.post({"Content-Type": "application/json", "Host": "evil.example"}), 403)

    def test_health_reports_real_crosshair_state(self):
        with LocalServer() as srv:
            data = json.load(urllib.request.urlopen(srv.base + "/api/health"))
            self.assertIn(data["crosshair"], {"available", "not-installed"})


class LocalDetectorTests(unittest.TestCase):
    def test_local_baseline_runs_without_oracle_or_network(self):
        result = bench.evaluate(bench.local_detector)
        self.assertEqual(len(result["cases"]), 21)


if __name__ == "__main__":
    unittest.main()
