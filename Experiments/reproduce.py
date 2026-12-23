"""Offline reproduction from the repository root, using temporary outputs."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    print("+", *args, flush=True)
    subprocess.run([sys.executable, *args], cwd=cwd, check=True)


def check(path, reference, fields):
    expected = json.loads((ROOT / "Experiments" / reference).read_text())
    actual = json.loads(path.read_text())
    if "results" in fields:
        # Repository coverage depends on the checkout, unlike the frozen seeds.
        for name, result in expected["results"].items():
            old = result["coverage"].pop("codetrust_source")
            new = actual["results"][name]["coverage"].pop("codetrust_source")
            if old != new:
                print("NOTE", name, "current source coverage differs from archived checkout")
    for field in fields:
        if expected[field] != actual[field]:
            raise ValueError(f"{reference}: mismatch in {field}")
    print("PASS", reference, *fields, flush=True)


def main():
    code = ROOT / "Code"
    run("-m", "unittest", "discover", "-s", "tests", "-p", "test_figure3.py", cwd=code)
    run("Experiments/s03x/analyze.py", "--check")
    run("Experiments/pr100/trace_baselines.py", "--check", cwd=ROOT)
    run("Experiments/trace_language.py", "--check")
    run("Experiments/industrial_replay/analyze.py", "--check")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        run("-m", "benchmark.pr_run", tmp, cwd=code)
        check(folder / "local.json", "pr100/local.json", ("n", "trace", "mismatch", "per_kind"))
        run("-m", "benchmark.pr_contracts", tmp, cwd=code)
        check(folder / "crosshair.json", "pr100/crosshair.json", ("status_counts",))
        api = folder / "api.json"
        run("-m", "benchmark.api_run", "--seed-set", "heldout", "--out", api, cwd=code)
        check(api, "s06_api_benchmark_heldout.json", ("seed_set", "cases", "seeds", "results"))


if __name__ == "__main__":
    main()
