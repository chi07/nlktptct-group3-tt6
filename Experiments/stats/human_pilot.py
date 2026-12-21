"""Khoảng tin cậy và kiểm định mô tả cho pilot người 48 phiên (dữ liệu BKplusSoft gửi).
Đọc ket_qua_pilot.json do tinh_ket_qua.py sinh. Không đổi ngưỡng đã đăng ký ngày 14/12/2026.
Chạy: python3 Experiments/stats/human_pilot.py  -> Experiments/stats/human_pilot.json"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/ket_qua/ket_qua_pilot.json"
Z = 1.959964


def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    c, h = (p + Z * Z / (2 * n)) / d, Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return [k, n, round(p, 4), round(max(0, c - h), 4), round(min(1, c + h), 4)]


def newcombe(k1, n1, k2, n2):
    """Khoảng Newcombe (ghép hai khoảng Wilson) cho hiệu p2 - p1 của hai tỷ lệ độc lập."""
    (_, _, p1, l1, u1), (_, _, p2, l2, u2) = wilson(k1, n1), wilson(k2, n2)
    diff = p2 - p1
    return [round(diff, 4), round(diff - math.hypot(p2 - l2, u1 - p1), 4), round(diff + math.hypot(u2 - p2, p1 - l1), 4)]


def sign_test(values):
    """p hai phía của kiểm định dấu chính xác với H0: trung vị hiệu bằng 0."""
    n, k = len(values), sum(v > 0 for v in values)
    tail = sum(math.comb(n, i) for i in range(max(k, n - k), n + 1)) / 2 ** n
    return [k, n, min(1.0, 2 * tail)]


def main():
    d = json.load(open(SOURCE))
    a, b = d["criterion_counts"]["A"], d["criterion_counts"]["B"]
    unmet_a, unmet_b = a["tp"] + a["fn"], b["tp"] + b["fn"]
    reductions = d["rq1_reduction"]["by_reviewer"]
    result = {
        "rq1_reduction_by_reviewer": {k: round(v, 4) for k, v in reductions.items()},
        "rq1_reduction_range": [round(min(reductions.values()), 4), round(max(reductions.values()), 4)],
        "rq1_sign_test_positive_n_p": sign_test(list(reductions.values())),
        "rq1_location_A": wilson(a["located"], a["eligible"]),
        "rq1_location_B_with_tool_error": wilson(b["located"], b["eligible"]),
        "rq1_location_diff_B_minus_A": newcombe(a["located"], a["eligible"], b["located"], b["eligible"]),
        "rq2_recall_A": wilson(a["tp"], unmet_a),
        "rq2_recall_B": wilson(b["tp"], unmet_b),
        "rq2_recall_diff_B_minus_A": newcombe(a["tp"], unmet_a, b["tp"], unmet_b),
        "rq2_precision_A": wilson(a["tp"], a["tp"] + a["fp"]),
        "rq2_precision_B": wilson(b["tp"], b["tp"] + b["fp"]),
        "rq2_one_decision_in_points": round(100 / unmet_b, 2),
        "rq3_corrected": wilson(d["rq3_turns"]["corrected"], d["rq3_n"]),
        "rq3_worsened": wilson(d["rq3_turns"].get("worsened", 0), d["rq3_n"]),
        "note": "Các lượt chấm lồng trong 4 reviewer và 12 PR nên không độc lập; khoảng tin cậy chỉ mang tính mô tả.",
    }
    json.dump(result, open(Path(__file__).with_name("human_pilot.json"), "w"), ensure_ascii=False, indent=1)
    for key, value in result.items():
        print(key, value)


if __name__ == "__main__":
    main()
