"""Run from root with PYTHONPATH=codetrust and the CrossHair interpreter."""
import json
from pathlib import Path

import server
import verifier


def main():
    browser = json.loads((Path(__file__).parent / "browser/evidence.json").read_text())
    sample = server.sample_pr_snapshot("/api/sample/repair")
    original = sample["files"][0]["content"]
    revised = original.replace("return x\n", "return min(x, hi)\n")
    rows = []
    for version, code in (("parent", original), ("child", revised)):
        files = [{"path": "clamp.py", "content": code}]
        review = server.analyze({**sample, "files": files}, persist=False)
        digest = review["snapshot_sha256"]
        if digest != browser[version + "_hash"]:
            raise ValueError(f"Unexpected {version} snapshot")
        for pre in ("", "hi >= 0"):
            for post in ("__return__ <= hi", "0 <= __return__ <= hi"):
                contract = {"pre": pre, "post": post, "raises": []}
                result = verifier.run_check(files, "clamp.py", "clamp", contract=contract)
                rows.append({"version": version, "snapshot": digest, "result": result})
    # Negative control: a constant implementation meets the range alone.
    constant = original.replace("return x\n", "return 0\n")
    for version, code in (("constant", constant), ("child", revised)):
        files = [{"path": "clamp.py", "content": code}]
        digest = server.analyze({**sample, "files": files}, persist=False)["snapshot_sha256"]
        for post in ("0 <= __return__ <= hi", "__return__ == (0 if x < 0 else hi if x > hi else x)"):
            contract = {"pre": "hi >= 0", "post": post, "raises": []}
            result = verifier.run_check(files, "clamp.py", "clamp", contract=contract)
            rows.append({"experiment": "negative_control", "version": version,
                         "snapshot": digest, "result": result})
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
