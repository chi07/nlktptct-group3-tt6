"""Prepare blind local worksheets and compare two independently completed copies."""
import argparse
import csv
import hashlib
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {"trace": {"yes", "no"}, "bk": {"met", "unmet", "pending"},
          "titles": {"include", "exclude"}}


def git(repo, *args):
    return subprocess.check_output(["git", "--git-dir", str(repo), *args], text=True)


def prepare(dest):
    dest.mkdir(parents=True, exist_ok=False)
    corpus = ROOT / "Experiments/pr100"
    manifest = json.loads((corpus / "manifest.json").read_text())
    candidates = []
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "pr.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(corpus / "pr100.bundle"), str(repo)], check=True)
        for row in manifest:
            paths = git(repo, "diff", "--name-only", row["base"], row["head"]).splitlines()
            context = []
            for path in paths:
                lines = git(repo, "show", row["head"] + ":" + path).splitlines()
                context.append(path + "\n" + "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1)))
                for i, line in enumerate(lines, 1):
                    if line.strip() and not line.startswith(("from ", "import ")):
                        candidates.append((row["id"], row["head"], row["prompt"], path, i, line, context))
        # Round-robin across task positions, one candidate per PR, no reference labels.
        candidates.sort(key=lambda x: hashlib.sha256(str(x[:5]).encode()).digest())
        used = set()
        trace = []
        for slot in list(range(10)) * 3:
            r = next(r for r in candidates if r[0] not in used and (int(r[0][-3:])-1) % 10 == slot)
            used.add(r[0])
            (dest / (r[0]+".txt")).write_text(r[2]+"\n\n"+"\n\n".join(r[-1])+"\n")
            trace.append(r[:-1])
    base = ROOT / "Industrial_Evaluation/codetrust-ai-comparison/input-A"
    bk = []
    for f in sorted(base.glob("*.json")):
        r = json.loads(f.read_text())
        bk.append((r["pr"], r["head"], r["repo"], r["criterion"]))
    if len(bk) != 32:
        raise ValueError("Expected 32 PRs")
    with (ROOT / "Reference/Literature_Review/human_screening_blank.csv").open() as f:
        titles = [(r["record_id"], r["title"]) for r in csv.DictReader(f)]
    for kind, fields, rows in [
        ("trace", ["head", "requirement", "path", "line", "code"], trace),
        ("bk", ["head", "repo", "criterion"], bk),
        ("titles", ["title"], titles),
    ]:
        with (dest / (kind+".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id", *fields, "reviewer", "decision", "reason", "date"])
            for row in rows:
                w.writerow([*row, "", "", "", ""])


def compare(kind, first, second):
    def read(path):
        with path.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        data = {}
        for row in rows:
            ident = row["id"]
            label = row.pop("decision").strip()
            reviewer = row.pop("reviewer").strip().casefold()
            if (not reviewer or not row.pop("reason").strip() or not row.pop("date").strip()
                    or label not in LABELS[kind] or ident in data or not ident):
                raise ValueError(f"Incomplete, invalid or duplicate row: {ident}")
            data[ident] = (label, reviewer, row)
        if len(data) != (32 if kind == "bk" else 30) or len({v[1] for v in data.values()}) != 1:
            raise ValueError("Require a complete sheet from one reviewer")
        return data
    a, b = read(first), read(second)
    if a.keys() != b.keys() or any(a[i][1] == b[i][1] or a[i][2] != b[i][2] for i in a):
        raise ValueError("Require distinct reviewers and identical items")
    n = len(a)
    x, y = (Counter(v[0] for v in d.values()) for d in (a, b))
    expected = sum(x[k]*y[k] for k in LABELS[kind])
    conflicts = [i for i in a if a[i][0] != b[i][0]]
    same = n - len(conflicts)
    kappa = (n*same-expected)/(n*n-expected) if expected != n*n else None
    return dict(n=n, same=same, kappa=kappa, conflicts=conflicts, counts=[x, y])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", *LABELS])
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path, nargs="?")
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.first)
    elif args.second:
        print(json.dumps(compare(args.mode, args.first, args.second), indent=2))
    else:
        parser.error("Supply two completed files")
