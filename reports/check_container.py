"""Pipe this script to python inside the isolated CodeTrust container."""
import json
import os
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path
from urllib.request import urlopen

assert os.getuid() != 0 and not Path(".env").exists()
assert Path("apikb/vendor.json").is_file()
assert version("crosshair-tool") == "0.0.113"
app = subprocess.Popen([sys.executable, "-c", "import server; server.HOST='0.0.0.0'; server.main()"])
try:
    for attempt in range(30):
        try:
            with urlopen("http://127.0.0.1:8000/", timeout=2) as r:
                assert r.status == 200
            break
        except OSError:
            time.sleep(.2)
    else:
        raise RuntimeError("Server did not start")
    for endpoint in ("/api/sample", "/api/sample/repair"):
        with urlopen("http://127.0.0.1:8000" + endpoint, timeout=3) as r:
            assert r.status == 200 and json.load(r)
    sample = [{"path": "demo.ts", "content": "export function plus(n: number) {return n + 1;}"}]
    parsed = subprocess.check_output(["node", "parse-typescript.cjs"], input=json.dumps(sample), text=True)
    assert json.loads(parsed)["items"]
    path = Path("/tmp/demo_contract.py")
    path.write_text('def inc(n: int) -> int:\n    """post: _ > n"""\n    return n\n')
    result = subprocess.run(["crosshair", "check", str(path)], text=True, capture_output=True, timeout=30)
    assert "false when calling" in result.stdout, result
    print(result.stdout.strip())
finally:
    app.terminate()
    app.wait()
