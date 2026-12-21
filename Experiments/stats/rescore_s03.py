"""Rescore saved S03/LLM-21 results with false positives attributed to the predicted kind.

The original runners added every false alarm to the oracle kind of the case, so the
per-kind FP column was misattributed (totals were right). This recomputes `per_kind`
from the saved findings; no model is called. Run from repo root:
    python3 Experiments/stats/rescore_s03.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Code"))
from benchmark.run_resumable import summarize  # noqa: E402

FILES = ("benchmark_llm_glm-5.3.json", "benchmark_llm_glm-5.3_addons.json",
         "s03_groq_qwen3.8-27b_addons.json")


def totals(per_kind):
    return [sum(v[k] for v in per_kind.values()) for k in ("tp", "fp", "fn")]


def main():
    for name in FILES:
        path = ROOT / "Experiments" / name
        data = json.loads(path.read_text())
        before = data["per_kind"]
        after = summarize(data["cases"])["per_kind"]
        assert totals(before) == totals(after), name
        for kind, row in after.items():
            old = before.get(kind, {})
            assert (row["tp"], row["fn"], row["localized"]) == (old.get("tp", 0), old.get("fn", 0), old.get("localized", 0)), (name, kind)
        data["per_kind"] = after
        data["scoring"] = "fp_by_predicted_kind (rescored 2026-12-14, Experiments/stats/rescore_s03.py)"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(name, "TP/FP/FN", totals(after))
        for kind in sorted(after):
            o, n = before.get(kind, {}), after[kind]
            print(f"  {kind:28s} {o.get('tp',0)}/{o.get('fp',0)}/{o.get('fn',0)} -> {n['tp']}/{n['fp']}/{n['fn']}")


if __name__ == "__main__":
    main()
