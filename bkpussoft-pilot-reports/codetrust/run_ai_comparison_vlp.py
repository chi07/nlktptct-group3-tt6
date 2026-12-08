"""Export model-assisted CodeTrust evidence for the reviewer AI comparison."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import time

import vlp

ROOT = Path("codetrust-ai-comparison")
EVIDENCE = Path("codetrust-pilot-evidence")


def load(path):
    return json.loads(path.read_text())


def measure(path):
    inputs = load(path)
    pr = inputs["pr"]
    review = load(EVIDENCE / f"{inputs['repo']}-{int(pr[1:]):02d}.json")
    if review["source"]["head_commit"] != inputs["head"]:
        raise ValueError(f"Head different from CodeTrust evidence for {pr}")
    review["requirements_text"] = inputs["criterion"]
    started = time.perf_counter()
    try:
        result = vlp.run_vlp(review)
        row = {"status": "completed", "vlp": result["vlp"], "links": result["trace_links"],
               "findings": result["findings"]}
    except (vlp.VLPError, OSError, ValueError) as exc:
        row = {"status": "failed", "reason": str(exc)}
    row.update(pr=pr, head=inputs["head"], seconds=round(time.perf_counter() - started, 3))
    print(f"{pr}: {row['status']} in {row['seconds']} s", flush=True)
    return row


def main():
    if not vlp.endpoint_is_local():
        raise SystemExit("Set a loopback OPENAI_BASE_URL first")
    target = ROOT / "native-C"
    target.mkdir(exist_ok=True)

    def save(path):
        destination = target / path.name
        if destination.exists() and load(destination)["status"] == "completed":
            return
        row = measure(path)
        destination.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n")

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(save, sorted((ROOT / "input-A").glob("*.json"))))


if __name__ == "__main__":
    main()
