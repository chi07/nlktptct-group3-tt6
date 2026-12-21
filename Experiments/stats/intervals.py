"""Khoảng tin cậy Wilson 95% cho các tỷ lệ trong báo cáo và Cohen's kappa của hai oracle BKplusSoft.
Chạy: python3 Experiments/stats/intervals.py  -> Experiments/stats/intervals.json"""
import json, math, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def wilson(k, n, z=1.959964):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(k / n, 4), round(max(0, c - h), 4), round(min(1, c + h), 4)]
pr = json.load(open(ROOT / "Experiments/pr100/local.json"))
t, m = pr["trace"], pr["mismatch"]
def sums(f):
    pk = json.load(open(ROOT / f))["per_kind"]; return [sum(v[x] for v in pk.values()) for x in ("tp", "fp", "fn")]
gl, ga = sums("Experiments/benchmark_llm_glm-5.3.json"), sums("Experiments/benchmark_llm_glm-5.3_addons.json")
o = json.load(open(ROOT / "Industrial_Evaluation/codetrust-ai-comparison/oracle-scores.json"))["modes"]
H = ROOT / "Industrial_Evaluation/codetrust-ai-comparison"
r1 = {x["pr"]: x["status"] for x in json.load(open(H / "oracle-r1.json"))}
r2 = {x["pr"]: x["status"] for x in json.load(open(H / "oracle-r2.json"))}
keys = sorted(r1); n = len(keys); agree = sum(r1[k] == r2[k] for k in keys)
c1, c2 = collections.Counter(r1.values()), collections.Counter(r2.values())
pe = sum(c1[c] * c2[c] for c in set(c1) | set(c2)) / n / n
kappa = (agree / n - pe) / (1 - pe)
res = {
 "pr100_trace_precision": wilson(t["tp"], t["tp"] + t["fp"]), "pr100_trace_recall": wilson(t["tp"], t["tp"] + t["fn"]),
 "pr100_mismatch_recall": wilson(m["tp"], m["tp"] + m["fn"]),
 "pr100_crosshair_detect": wilson(10, 10), "pr100_crosshair_clean_ok": wilson(10, 10),
 "api_heldout_recall_all": wilson(308, 568), "api_heldout_recall_inkb": wilson(308, 420), "api_heldout_precision": wilson(308, 308),
 "api_dev_version_full": wilson(19, 19), "api_dev_version_ablated": wilson(9, 19),
 "llm_glm_precision": wilson(gl[0], gl[0] + gl[1]), "llm_glm_recall": wilson(gl[0], gl[0] + gl[2]),
 "llm_glm_addons_precision": wilson(ga[0], ga[0] + ga[1]), "llm_glm_addons_recall": wilson(ga[0], ga[0] + ga[2]),
 **{f"bkplus_{k}_recall_met": wilson(v["tp"], v["tp"] + v["fn"]) for k, v in o.items()},
 "bkplus_defect_recall": wilson(0, 4),
 "bkplus_oracle_raw_agreement": [agree, n], "bkplus_oracle_kappa": round(kappa, 3),
 "bkplus_oracle_confusion": {f"{a}|{b}": c for (a, b), c in collections.Counter((r1[k], r2[k]) for k in keys).items()},
}
json.dump(res, open(Path(__file__).with_name("intervals.json"), "w"), indent=1)
for k, v in res.items(): print(k, v)
