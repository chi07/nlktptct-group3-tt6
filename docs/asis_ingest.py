r"""Tổng hợp dữ liệu hiện trạng thật thành bảng LaTeX cho báo cáo.

Đầu vào (đặt trong docs/asis_data/, chỉ dữ liệu thật đã được BKplusSoft duyệt):
  survey.csv      xuất từ Google/Microsoft Forms, tên cột S1..S12 theo docs/asis_survey.md
  interviews.csv  theo mẫu biên bản trong docs/asis_interviews.md
  metrics_*.json  đầu ra của docs/asis_metrics.py, một tệp mỗi kho
Đầu ra: output/latex/asis_results.tex (\input vào báo cáo) và docs/asis_data/summary.json
Chạy: python3 docs/asis_ingest.py
"""
import csv, glob, json, statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "docs/asis_data"

def num(v):
    try: return float(str(v).replace(",", "."))
    except ValueError: return None

def q(vals):
    v = sorted(x for x in vals if x is not None)
    if not v: return "NA"
    if len(v) < 4: return f"{statistics.median(v):g} (n={len(v)})"
    a, _, b = statistics.quantiles(v, n=4)
    return f"{statistics.median(v):g} [{a:g}; {b:g}] (n={len(v)})"

def main():
    out, summary = [], {}
    survey = list(csv.DictReader(open(D / "survey.csv", encoding="utf-8-sig"))) if (D / "survey.csv").exists() else []
    interviews = list(csv.DictReader(open(D / "interviews.csv", encoding="utf-8-sig"))) if (D / "interviews.csv").exists() else []
    metrics = [json.load(open(f)) for f in sorted(glob.glob(str(D / "metrics_*.json")))]
    summary["n_survey"] = len(survey); summary["roles"] = dict(Counter(r["S1"] for r in survey))
    summary["n_interview_rows"] = len(interviews)
    summary["interview_roles"] = dict(Counter(r["role"] for r in interviews))
    summary["confirmed_rows"] = sum(bool(r.get("confirmed_by")) for r in interviews)
    rows = [("Người trả lời khảo sát", f"{len(survey)} ({', '.join(f'{k}: {v}' for k, v in summary['roles'].items()) or 'NA'})"),
            ("PR đã review trong 4 tuần (S3)", q(num(r["S3"]) for r in survey)),
            ("Phút chủ động cho PR 20--50 dòng (S4)", q(num(r["S4"]) for r in survey)),
            ("Số lần hỏi lại vì thiếu ngữ cảnh, 4 tuần (S9)", q(num(r["S9"]) for r in survey)),
            ("Phút sẵn sàng thêm mỗi PR (S12)", q(num(r["S12"]) for r in survey))]
    for k in ("S7", "S8"):
        c = Counter(r[k] for r in survey); summary[k] = dict(c)
        rows.append((f"Phân bố Likert {k} (1..5)", " / ".join(str(c.get(str(i), 0)) for i in range(1, 6)) if survey else "NA"))
    src = Counter(x.strip() for r in survey for x in r.get("S6", "").split(",") if x.strip()); summary["S6"] = dict(src)
    rows.append(("Nguồn tiêu chí (S6)", ", ".join(f"{k} {v}" for k, v in src.most_common()) or "NA"))
    for m in metrics:
        rows.append((f"{m['repo']}: PR / đã merge", f"{m['n_prs']} / {m['merged']}"))
        for k in ("hours_to_first_review", "hours_to_approve", "reviews_per_pr"):
            med = m[k]["median"]
            rows.append((f"{m['repo']}: trung vị {k}", f"{med:g} (n={m[k]['n']})" if med is not None else "NA"))
    rows.append(("Dòng biên bản phỏng vấn / đã xác nhận", f"{len(interviews)} / {summary['confirmed_rows']}"))
    esc = lambda s: str(s).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")
    out.append(r"\begin{table}[H]\centering\small" "\n" r"\caption{Hiện trạng review tại BKplusSoft (dữ liệu khảo sát, phỏng vấn và log GitHub)}\label{tab:asis}")
    out.append(r"\begin{tabularx}{\textwidth}{@{}lX@{}}\toprule" "\n" r"Chỉ số & Giá trị: trung vị [Q1; Q3]\\\midrule")
    out += [f"{esc(a)} & {esc(b)}\\\\" for a, b in rows]
    out.append(r"\bottomrule\end{tabularx}\end{table}")
    (ROOT / "output/latex/asis_results.tex").write_text("\n".join(out) + "\n")
    json.dump(summary, open(D / "summary.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    main()
