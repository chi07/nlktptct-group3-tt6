"""Run the local CodeTrust analysis against the 32 BKplusSoft pilot PRs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time

import github_pr
import server

REPOS = ("api-python-codebase", "api-typescript-codebase")
ORG = "BKplusSoftInc"


def gh(route, query=None):
    command = ["gh", "api", route]
    if query:
        command.extend(["--jq", query])
    return json.loads(subprocess.check_output(command, text=True))


def retry(operation):
    for attempt in range(3):
        try:
            return operation()
        except (ValueError, OSError, subprocess.CalledProcessError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def measure(repo, item, output):
    number = item["number"]
    started = time.perf_counter()
    row = {"repo": repo, **item}
    try:
        imported = retry(lambda: github_pr.import_pr(str(number), f"{ORG}/{repo}"))
        source = imported["source"]
        if (source["base_commit"], source["head_commit"]) != (item["base"], item["head"]):
            raise ValueError("Base/head SHA changed between catalog and snapshot.")
        stored = server.store_snapshot(imported)
        review = server.analyze_pr({
            "snapshot_id": stored["id"],
            "prompt": item["title"],
            "prompt_source": "reconstructed",
            "ai_generated_files": [entry["path"] for entry in imported["files"]],
            "allow_external_ai": False,
        })
        evidence = output / f"{repo}-{number:02d}.json"
        evidence.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
        row.update(status="analyzed", evidence=evidence.name,
                   statements=len(review["statements"]), links=len(review["trace_links"]),
                   findings=len(review["findings"]), scope=review["ai_generated_files"],
                   api_checks=review["api_checks"].get("summary"),
                   coverage=review["grammar_coverage"], crosshair=review["crosshair"]["status"])
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        status = "unsupported" if "PR không có tệp .py hoặc .ts" in str(exc) else "failed"
        row.update(status=status, reason=str(exc))
    row["seconds"] = round(time.perf_counter() - started, 3)
    print(f"{repo} #{number}: {row['status']} ({row['seconds']} s)", flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    if not os.getenv("CODETRUST_GITHUB_TOKEN"):
        parser.error("Set CODETRUST_GITHUB_TOKEN and GH_TOKEN before running.")
    catalog = []
    fields = "{number,title,base:.base.sha,head:.head.sha,files:.changed_files,add:.additions,delete:.deletions,state,created_at,merged_at,url:.html_url}"
    for repo in REPOS:
        for number in range(1, 17):
            item = retry(lambda: gh(f"repos/{ORG}/{repo}/pulls/{number}", fields))
            catalog.append((repo, item))
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda job: measure(*job, output), catalog))
    source_dir = Path(__file__).resolve().parent
    tool_files = sorted([*source_dir.glob("*.py"), *source_dir.glob("*.cjs"),
                         source_dir / "package-lock.json", *source_dir.glob("apikb/*.json")])
    tool_hashes = {str(path.relative_to(source_dir)): sha256(path.read_bytes()).hexdigest()
                   for path in tool_files}
    (output / "catalog.json").write_text(json.dumps(
        {"tool_hashes": tool_hashes, "rows": rows}, ensure_ascii=False, indent=2) + "\n")
    return int(any(row["status"] == "failed" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
