"""Phân tích độ nhạy và số đo bổ sung, chỉ đọc dữ liệu đã lưu.

1. RQ1 PR100: precision/recall khi cho phép lệch 0, 1, 2 dòng giữa liên kết dự đoán và chuẩn.
2. RQ2 LLM-21 (GLM 5.3 qua GreenNode, có và không có add-on): đếm theo cặp (ca, loại) như PR100,
   và tỷ lệ ca sạch bị báo nhầm.
3. Độ phủ bộ kiểm tra API trên 16 PR Python của BKplusSoft.
Chạy: python3 Experiments/stats/sensitivity.py  (ghi Experiments/stats/sensitivity.json)
"""
import glob
import json
from collections import Counter
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "Experiments"


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(k / n, 4), round((c - h) / d, 4), round((c + h) / d, 4)]


def trace_tolerance():
    local = json.loads((REPORTS / "pr100/local.json").read_text())
    oracle = {o["id"]: o for o in json.loads((REPORTS / "pr100/oracle.json").read_text())}
    out = {}
    for tol in (0, 1, 2):
        hit_pred = n_pred = hit_gold = n_gold = 0
        for row in local["rows"]:
            pred = [tuple(x) for x in row["trace_links"]]
            gold = [tuple(x) for x in oracle[row["id"]]["trace_targets"]]
            near = lambda a, b: a[0] == b[0] and a[1] == b[1] and abs(a[2] - b[2]) <= tol
            hit_pred += sum(any(near(a, b) for b in gold) for a in pred)
            hit_gold += sum(any(near(b, a) for a in pred) for b in gold)
            n_pred += len(pred)
            n_gold += len(gold)
        out[f"tolerance_{tol}"] = {"precision": wilson(hit_pred, n_pred), "precision_counts": [hit_pred, n_pred],
                                   "recall": wilson(hit_gold, n_gold), "recall_counts": [hit_gold, n_gold]}
    offsets = Counter()
    for row in local["rows"]:
        pred = {tuple(x) for x in row["trace_links"]}
        for (i, f, line) in {tuple(x) for x in oracle[row["id"]]["trace_targets"]} - pred:
            cands = {pl - line for (pi, pf, pl) in pred if pi == i and pf == f}
            if not cands:
                offsets["none"] += 1
                continue
            # Report a tie (predictions on both sides at the same distance) explicitly;
            # picking one side would depend on set iteration order.
            best = sorted(d for d in cands if abs(d) == min(abs(x) for x in cands))
            offsets["±%d" % abs(best[0]) if len(best) > 1 else "%+d" % best[0]] += 1
    out["exact_fn_nearest_offset_pred_minus_gold"] = dict(offsets)
    return out


def llm_dedup():
    out = {}
    for name, fname in (("glm-5.3", "benchmark_llm_glm-5.3.json"), ("glm-5.3_addons", "benchmark_llm_glm-5.3_addons.json")):
        data = json.loads((REPORTS / fname).read_text())
        tp = fp = fn = 0
        for case in data["cases"]:
            found = set(case["found"])
            gold = {case["kind"]} if case["label"] == "positive" else set()
            tp += len(found & gold)
            fp += len(found - gold)
            fn += len(gold - found)
        raw = {k: sum(v[k] for v in data["per_kind"].values()) for k in ("tp", "fp", "fn")}
        negatives = [c for c in data["cases"] if c["label"] == "negative"]
        out[name] = {"per_finding": raw, "per_case_kind": {"tp": tp, "fp": fp, "fn": fn},
                     "precision_per_case_kind": wilson(tp, tp + fp), "recall": wilson(tp, tp + fn),
                     "clean_cases_flagged": [sum(bool(c["found"]) for c in negatives), len(negatives)]}
    return out


def bkplus_api_coverage():
    totals = Counter()
    files = sorted(glob.glob(str(ROOT / "Industrial_Evaluation/codetrust-pilot-evidence/api-python-codebase-*.json")))

    def find(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "api_checks" and isinstance(value, dict) and "checked_calls" in value:
                    yield value
                else:
                    yield from find(value)
        elif isinstance(node, list):
            for item in node:
                yield from find(item)

    for path in files:
        check = next(find(json.loads(Path(path).read_text())), None)
        if not check:
            continue
        totals["prs"] += 1
        totals["checked_calls"] += check["checked_calls"]
        totals["violations"] += len(check["violations"])
        totals["warnings"] += len(check["warnings"])
        totals["kb_misses"] += len(check["kb_misses"]) if isinstance(check["kb_misses"], list) else check["kb_misses"]
        totals["unresolved"] += len(check["unresolved"]) if isinstance(check["unresolved"], list) else check["unresolved"]
    heldout = json.loads((REPORTS / "s06_api_benchmark_heldout.json").read_text())
    seeds = heldout["results"]["kb_v2_full"]["coverage"]["seeds"]
    return {"bkplus_python_prs": dict(totals),
            "heldout_seed_coverage": {"in_kb": seeds["in_kb"], "stdlib_calls": seeds["stdlib_calls"],
                                      "ratio": wilson(seeds["in_kb"], seeds["stdlib_calls"])}}


if __name__ == "__main__":
    result = {"rq1_trace_tolerance": trace_tolerance(), "rq2_llm21_units": llm_dedup(),
              "api_coverage": bkplus_api_coverage()}
    (Path(__file__).with_name("sensitivity.json")).write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(json.dumps(result, ensure_ascii=False, indent=1))
