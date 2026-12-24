"""Build the PR-hard corpus (bundle, manifest, oracle) and self-check every oracle label.
Run from the repository root: python3 Experiments/pr_hard/build_corpus.py
"""
import json
import subprocess
import tempfile
from pathlib import Path

from cases import CASES

HERE = Path(__file__).resolve().parent
ENV = {"GIT_AUTHOR_NAME": "CodeTrust", "GIT_AUTHOR_EMAIL": "codetrust@example.invalid",
       "GIT_COMMITTER_NAME": "CodeTrust", "GIT_COMMITTER_EMAIL": "codetrust@example.invalid",
       "GIT_AUTHOR_DATE": "2026-12-23T12:00:00+07:00", "GIT_COMMITTER_DATE": "2026-12-23T12:00:00+07:00"}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, env={**ENV, "PATH": "/usr/bin:/bin:/opt/homebrew/bin"}).strip()


def behaves_as_labelled(case):
    namespace = {}
    exec(case["source"], namespace)
    f = namespace
    checks = {
        "h01": lambda: f["discount_rate"](50000) == 10 and f["discount_rate"](10000) == 5 and f["discount_rate"](9999) == 0,
        "h02": lambda: f["can_refund"](0, 30, False) and not f["can_refund"](0, 31, False) and not f["can_refund"](0, 5, True),
        "h03": lambda: f["page"](list(range(5)), 1, 2) == [0, 1] and f["page"](list(range(5)), 3, 2) == [4] and f["page"](list(range(5)), 4, 2) == [],
        "h04": lambda: not f["can_cancel"](True, 1, 2, "cancelled") and f["can_cancel"](False, 2, 2, "new") and not f["can_cancel"](False, 1, 2, "new"),
        "h05": lambda: f["split"](10, 3) == [4, 3, 3] and sum(f["split"](101, 7)) == 101,
        "h06": lambda: (lambda calls: (f["send_with_retry"](lambda: calls.append(1) or False), len(calls))[1] == 4)([]),
        "h07": lambda: f["unique_emails"](["A@x.io", "b@x.io", "a@x.io"]) == ["A@x.io", "b@x.io"],
        "h08": lambda: f["age_on"](2000, 5, 10, 2018, 5, 10) == 18 and f["age_on"](2000, 5, 10, 2018, 5, 9) == 17,
        "h09": lambda: (lambda stock: (_raises(lambda: f["reserve"](stock, [("a", 1), ("b", 5)])), stock)[1] == {"a": 2, "b": 1})({"a": 2, "b": 1}),
        "h10": lambda: (lambda a, b: (f["add_item"](a, "x"), b["items"] == [])[1])(f["new_cart"](), f["new_cart"]()),
        "h11": lambda: f["tax_cents"](45, 0) == 5 and f["tax_cents"](100, 0) == 10,
        "h12": lambda: f["queue"]([(1, 5, "a"), (2, 9, "b"), (2, 3, "c")]) == [(2, 3, "c"), (2, 9, "b"), (1, 5, "a")],
    }
    return checks[case["id"]]()


def _raises(call):
    try:
        call()
    except ValueError:
        return True
    return False


def main():
    manifest, oracle = [], []
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "shop").mkdir()
        (repo / "shop/__init__.py").write_text('"""Shop service."""\n')
        for case in CASES:
            (repo / case["path"]).write_text('"""Placeholder module."""\n')
        git(repo, "add", ".")
        git(repo, "commit", "-q", "-m", "base")
        base = git(repo, "rev-parse", "HEAD")
        for case in CASES:
            assert behaves_as_labelled(case) == (case["kind"] is None), f"{case['id']} label disagrees with behaviour"
            lines = case["source"].splitlines()
            targets = [[0, case["path"], i] for i, line in enumerate(lines, 1) if any(e in line for e in case["evidence"])]
            assert len(targets) == len(case["evidence"]), f"{case['id']} evidence not unique"
            git(repo, "checkout", "-q", "-b", case["id"], base)
            (repo / case["path"]).write_text(case["source"])
            git(repo, "commit", "-q", "-am", f"{case['id']} change")
            manifest.append({"id": case["id"], "title": f"Update {case['path']}", "family": case["path"].split("/")[1][:-3],
                             "base": base, "head": git(repo, "rev-parse", "HEAD"), "branch": case["id"],
                             "prompt": case["prompt"], "group": case["group"]})
            oracle.append({"id": case["id"], "kind": case["kind"], "trace_targets": targets})
        git(repo, "bundle", "create", "-q", str(HERE / "corpus.bundle"), "--all")
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (HERE / "oracle.json").write_text(json.dumps(oracle, indent=2) + "\n")
    print(f"{len(manifest)} PRs; behaviour checks agree with all oracle labels")


if __name__ == "__main__":
    main()
