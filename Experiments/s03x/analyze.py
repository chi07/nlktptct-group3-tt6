"""Phân tích S03x (63 ca = 21 ca S03 gốc + 42 ca mở rộng), chỉ đọc kết quả đã lưu.

Mỗi tệp <model>_<config>.json do benchmark.run_resumable --corpus all ghi. Config:
  none    = pipeline chung (judge VLP gốc: "implements requirement")
  all     = add-on S05 đủ: judge quan hệ + phân rã + gộp trùng + truy vết
  nojudge = add-on S05 trừ judge (phân rã, gộp trùng, truy vết)
So hai cách chấm judge = all vs nojudge (chỉ khác judge); add-on trọn gói = all vs none.

Chấm lại từ "findings" bằng benchmark.run.tally (FP tính vào loại mô hình dự đoán), so oracle đã khóa
(kiểm tra SHA-256 với oracle_lock.json trước khi chấm). Ca lỗi hoặc chưa chạy không được tính vào mẫu số
và được báo riêng. Chạy: python3 Experiments/s03x/analyze.py  (ghi Experiments/s03x/results.json và bảng
Report/LaTeX/s03x_results.tex; không sửa tay tệp .tex sinh ra)
"""
import argparse
import hashlib
import json
import sys
from math import comb, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1] / "Code"
sys.path.insert(0, str(CODE))

from benchmark.cases import CASES  # noqa: E402
from benchmark.cases_s03x import CASES_X  # noqa: E402
from benchmark.oracle import ORACLE  # noqa: E402
from benchmark.oracle_s03x import ORACLE_X  # noqa: E402
from benchmark.run import KINDS, _empty, tally  # noqa: E402

MODELS = ("glm-5.3", "deepseek-v4.1-flash")
CONFIGS = ("none", "nojudge", "all")
ORACLE_ALL = {**ORACLE, **ORACLE_X}
CASE_BY_ID = {c["id"]: c for c in CASES + CASES_X}
SUBSETS = {"s03_goc_21": {c["id"] for c in CASES}, "s03x_moi_42": {c["id"] for c in CASES_X},
           "tong_63": set(CASE_BY_ID)}


def check_lock():
    lock = json.loads((HERE / "oracle_lock.json").read_text(encoding="utf-8"))
    for name, digest in lock["sha256"].items():
        actual = hashlib.sha256((CODE / name).read_bytes()).hexdigest()
        if actual != digest:
            sys.exit(f"{name} đã đổi sau khi khóa oracle; không chấm.")
    return lock["locked_at"]


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(p, 4), round((c - h) / d, 4), round((c + h) / d, 4)]


def mcnemar_exact(b, c):
    """Hai phía, nhị thức chính xác trên các cặp bất đồng."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n
    return round(min(1.0, 2 * tail), 4)


def usable(row):
    return "findings" in row and "error" not in row and "status" not in row


def score(rows, ids):
    rows = [r for r in rows if r["id"] in ids and usable(r)]
    stats = {k: _empty() for k in KINDS}
    pair = {"tp": 0, "fp": 0, "fn": 0}
    pos = [r for r in rows if ORACLE_ALL[r["id"]]["label"] == "positive"]
    neg = [r for r in rows if ORACLE_ALL[r["id"]]["label"] == "negative"]
    for r in rows:
        truth = ORACLE_ALL[r["id"]]
        tally(stats, CASE_BY_ID[r["id"]], truth, r["findings"])
        found = {f["kind"] for f in r["findings"]}
        gold = {truth["kind"]} if truth["label"] == "positive" else set()
        pair["tp"] += len(found & gold)
        pair["fp"] += len(found - gold)
        pair["fn"] += len(gold - found)
    f = {k: sum(v[k] for v in stats.values()) for k in ("tp", "fp", "fn", "localized")}
    return {
        "cases_scored": len(rows), "positives": len(pos), "negatives": len(neg),
        "per_finding": f,
        "precision_per_finding": wilson(f["tp"], f["tp"] + f["fp"]),
        "recall": wilson(f["tp"], f["tp"] + f["fn"]),
        "per_case_kind": pair,
        "precision_per_case_kind": wilson(pair["tp"], pair["tp"] + pair["fp"]),
        "clean_cases_flagged": [sum(bool(r["findings"]) for r in neg), len(neg)],
        "localized_of_tp": [f["localized"], f["tp"]],
        "per_kind": {k: {x: stats[k][x] for x in ("tp", "fp", "fn")} for k in KINDS},
    }


def detected(rows):
    """id -> True nếu ca lỗi được phát hiện đúng loại; ca sạch -> True nếu bị báo."""
    out = {}
    for r in rows:
        if not usable(r):
            continue
        truth = ORACLE_ALL[r["id"]]
        kinds = {f["kind"] for f in r["findings"]}
        out[r["id"]] = truth["kind"] in kinds if truth["label"] == "positive" else bool(kinds)
    return out


def paired(rows_a, rows_b, name_a, name_b):
    da, db = detected(rows_a), detected(rows_b)
    out = {}
    for label in ("positive", "negative"):
        ids = sorted(i for i in set(da) & set(db) if ORACLE_ALL[i]["label"] == label)
        only_a = [i for i in ids if da[i] and not db[i]]
        only_b = [i for i in ids if db[i] and not da[i]]
        out[label] = {"n": len(ids), f"chi_{name_a}": only_a, f"chi_{name_b}": only_b,
                      "both": sum(da[i] and db[i] for i in ids),
                      "mcnemar_exact_p": mcnemar_exact(len(only_a), len(only_b))}
    return out


LABEL = {"none": "pipeline chung", "nojudge": "add-on trừ judge", "all": "add-on đủ"}
TEX = HERE.parents[1] / "Report" / "LaTeX" / "s03x_results.tex"


def pct(w):
    return "--" if w is None else f"{w[0]*100:.1f}".replace(".", ",")


def ci(w):
    if w is None:
        return "--"
    return (f"{w[0]*100:.1f} [{w[1]*100:.1f}; {w[2]*100:.1f}]").replace(".", ",")


def render_tex(result):
    lines = ["% Sinh bởi Experiments/s03x/analyze.py từ Experiments/s03x/*.json. Không sửa tay.",
             "\\begin{tabular}{@{}llrrrrrrr@{}}\\toprule",
             "Mô hình & Cấu hình & Ca chấm & TP/FP/FN & Precision \\% & Recall \\% & R 21 gốc & R 42 mới & Sạch bị báo\\\\\\midrule"]
    skipped = []
    for model in MODELS:
        for cfg in CONFIGS:
            run = result["runs"].get(f"{model}_{cfg}")
            if not run:
                continue
            if run["subsets"]["tong_63"]["cases_scored"] < 21:
                skipped.append(f"{LABEL[cfg]} {run['subsets']['tong_63']['cases_scored']}/63")
                continue
            t, a, b = (run["subsets"][k] for k in ("tong_63", "s03_goc_21", "s03x_moi_42"))
            f = t["per_finding"]
            name = "GLM 5.3" if model.startswith("glm") else "DeepSeek V4.1 Flash"
            lines.append(f"{name} & {LABEL[cfg]} & {t['cases_scored']}/63 & {f['tp']}/{f['fp']}/{f['fn']} & "
                         f"{ci(t['precision_per_finding'])} & {ci(t['recall'])} & {pct(a['recall'])} & {pct(b['recall'])} & "
                         f"{t['clean_cases_flagged'][0]}/{t['clean_cases_flagged'][1]}\\\\")
    if skipped:
        lines.append("\\midrule\\multicolumn{9}{@{}l}{\\footnotesize DeepSeek chưa đủ ca để báo (OpenRouter trả HTTP 402): "
                     + ", ".join(skipped) + ".}\\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Đối chiếu JSON và LaTeX mà không ghi tệp")
    args = parser.parse_args()
    locked_at = check_lock()
    runs, result = {}, {"oracle_locked_at": locked_at, "runs": {}, "comparisons": {}}
    for model in MODELS:
        for cfg in CONFIGS:
            path = HERE / f"{model}_{cfg}.json"
            if not path.is_file():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            rows = data["cases"]
            runs[(model, cfg)] = rows
            result["runs"][f"{model}_{cfg}"] = {
                "complete": data["complete"], "completed": data["completed"], "errors": data["errors"],
                "total": data["total"], "run": data.get("run", {}),
                "subsets": {name: score(rows, ids) for name, ids in SUBSETS.items()},
            }
    for model in MODELS:
        if (model, "all") in runs and (model, "nojudge") in runs:
            result["comparisons"][f"{model}: judge (all vs nojudge)"] = paired(
                runs[(model, "all")], runs[(model, "nojudge")], "all", "nojudge")
        if (model, "all") in runs and (model, "none") in runs:
            result["comparisons"][f"{model}: add-on (all vs none)"] = paired(
                runs[(model, "all")], runs[(model, "none")], "all", "none")
    for cfg in CONFIGS:
        if all((m, cfg) in runs for m in MODELS):
            result["comparisons"][f"{cfg}: glm vs deepseek"] = paired(
                runs[(MODELS[0], cfg)], runs[(MODELS[1], cfg)], "glm", "deepseek")
    summary = HERE / "results.json"
    tex = render_tex(result)
    if args.check:
        if json.loads(summary.read_text(encoding="utf-8")) != result:
            parser.exit(1, "Kết quả chấm lại khác JSON đã lưu.\n")
        if TEX.read_text(encoding="utf-8") != tex:
            parser.exit(1, "Bảng tái tạo khác bảng LaTeX đã lưu.\n")
    else:
        TEX.write_text(tex, encoding="utf-8")
        summary.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, run in result["runs"].items():
        print(f"\n{name}: {run['completed']}/{run['total']} xong, {run['errors']} lỗi")
        for sub, s in run["subsets"].items():
            f, p, r = s["per_finding"], s["precision_per_finding"], s["recall"]
            fmt = lambda w: "—" if w is None else f"{w[0]*100:.1f}% [{w[1]*100:.1f}; {w[2]*100:.1f}]"
            print(f"  {sub:12s} n={s['cases_scored']:2d} TP/FP/FN {f['tp']}/{f['fp']}/{f['fn']}  "
                  f"P {fmt(p)}  R {fmt(r)}  sạch bị báo {s['clean_cases_flagged'][0]}/{s['clean_cases_flagged'][1]}")
    for name, cmp in result["comparisons"].items():
        print(f"\n{name}")
        for label, c in cmp.items():
            print("  ", label, {k: (len(v) if isinstance(v, list) else v) for k, v in c.items()})


if __name__ == "__main__":
    main()
