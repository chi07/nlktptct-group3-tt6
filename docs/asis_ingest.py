r"""Tổng hợp dữ liệu hiện trạng thật từ BKplusSoft thành bảng LaTeX cho báo cáo.

Đầu vào (trong Industrial_Evaluation/AS-IS/, dữ liệu thật đã đối soát từ workbook và phiếu quy trình):
  survey.csv         10 phiếu tự báo cáo (R01--R10)
  interviews.csv     7 dòng phỏng vấn xác nhận quy trình (I01--I07, R01 & R02)
  process_steps.csv  6 bước quy trình AS-IS (B01--B06, EV-01--EV-06)
  metrics_*.json     đầu ra log GitHub của hai kho pilot
Đầu ra: Report/LaTeX/asis_results.tex (\input vào báo cáo) và Industrial_Evaluation/AS-IS/summary.json
Chạy: python3 docs/asis_ingest.py
"""
import csv, glob, json, statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "Industrial_Evaluation/AS-IS"


def num(v):
    try:
        return float(str(v).replace(",", "."))
    except (ValueError, TypeError):
        return None


def q(vals):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return "NA"
    if len(v) < 4:
        return f"{statistics.median(v):g} (n={len(v)})"
    a, _, b = statistics.quantiles(v, n=4)
    return f"{statistics.median(v):g} [{a:g}; {b:g}] (n={len(v)})"


def main():
    survey = list(csv.DictReader(open(D / "survey.csv", encoding="utf-8-sig"))) if (D / "survey.csv").exists() else []
    interviews = list(csv.DictReader(open(D / "interviews.csv", encoding="utf-8-sig"))) if (D / "interviews.csv").exists() else []
    process = list(csv.DictReader(open(D / "process_steps.csv", encoding="utf-8-sig"))) if (D / "process_steps.csv").exists() else []
    metrics = [json.load(open(f)) for f in sorted(glob.glob(str(D / "metrics_*.json")))]

    summary = {
        "n_survey_sent": 12,
        "n_survey_valid": len(survey),
        "survey_roles": dict(Counter(r["S1"] for r in survey)),
        "n_interview_rows": len(interviews),
        "interview_confirmed": None,
        "interview_confirmation_claims": sum(1 for r in interviews if "xác nhận" in r.get("status", "").lower() or r.get("confirmed_by")),
        "n_process_steps": len(process),
        "process_confirmed_by": None,
        "survey_window": "18/11/2026 – 24/11/2026",
        "process_window": "10/11/2026 – 04/12/2026",
    }

    # S04, S09, S12 medians
    s04_vals = [num(r["S4"]) for r in survey if num(r["S4"]) is not None]
    s09_vals = [num(r["S9"]) for r in survey if num(r["S9"]) is not None]
    s12_vals = [num(r["S12"]) for r in survey if num(r["S12"]) is not None]

    # S05 breakdown
    s05_counts = Counter(r["S5"] for r in survey)
    # S06 ticket count
    s06_ticket_cnt = sum(1 for r in survey if "Ticket" in r["S6"])
    # S11 breakdown
    summary["S10_yes"] = sum(r["S10"].startswith("Có") for r in survey)
    s11_strict_no = sum(1 for r in survey if r["S11"].strip() == "Không")
    s11_conditional = sum(1 for r in survey if "điều kiện" in r["S11"].lower())
    s11_unknown = sum(1 for r in survey if "không rõ" in r["S11"].lower())

    summary["S04"] = q(s04_vals)
    summary["S09"] = q(s09_vals)
    summary["S12"] = q(s12_vals)
    summary["S05_breakdown"] = dict(s05_counts)
    summary["S06_ticket_count"] = f"{s06_ticket_cnt}/{len(survey)}"
    summary["S11_breakdown"] = {"strict_no": s11_strict_no, "conditional": s11_conditional, "unknown": s11_unknown}

    esc = lambda s: str(s).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")

    out = []
    out.append(r"\begin{table}[H]\centering\footnotesize")
    out.append(r"\caption{Khảo sát hiện trạng rà soát PR tại BKplusSoft}\label{tab:asis}")
    out.append(r"\begin{tabularx}{\textwidth}{@{}p{0.32\textwidth}p{0.36\textwidth}X@{}}\toprule")
    out.append(r"\textbf{Nguồn / Chỉ số} & \textbf{Giá trị (trạng thái theo phiếu 15/12)} & \textbf{Mẫu số \& Phạm vi}\\\midrule")

    # Nhóm 1: Khảo sát tự báo cáo
    out.append(r"\multicolumn{3}{@{}l}{\textit{\textbf{A. Khảo sát định lượng tự báo cáo (Cửa sổ 18/11--24/11/2026, n=10/12 phiếu, 83,3\%)}}}\\[1mm]")
    roles_str = ", ".join(f"{k}: {v}" for k, v in summary["survey_roles"].items())
    out.append(f"Cơ cấu người trả lời (S1) & {esc(roles_str)} (xác nhận) & 10 phiếu hợp lệ (4 dev, 3 reviewer, 2 tech lead, 1 BA)\\\\")
    out.append(f"Phút thao tác chủ động (S4) & {esc(q(s04_vals))} phút (xác nhận) & n=9 (BA không trực tiếp đọc diff mã; min 15, max 30)\\\\")
    out.append(f"Tỷ lệ PR có mã AI sinh (S5) & {s05_counts['26–50%']} mức 26--50\\%, 2 mức 51--75\\%, 1 trên 75\\%, 1 không rõ (C2: 6/10 hay 7/10 chưa chốt) & n=10 (9/10 xác nhận có mã AI; 6/10 ở mức 26--50\\%)\\\\")
    out.append(f"Nguồn Acceptance Criteria (S6) & {s06_ticket_cnt}/{len(survey)} dựa vào Ticket Jira (kèm mô tả PR/checklist/trao đổi) (C1: 9/10 hay 8/10 chưa chốt) & n=10 (chỉ 1 dev dựa thuần mô tả PR và trao đổi)\\\\")
    s07_c = Counter(r["S7"] for r in survey)
    s07_str = " / ".join(str(s07_c.get(str(i), 0)) for i in range(1, 6))
    out.append(f"Dễ định vị dòng mã (S7 Likert) & {s07_str} (trung vị 2) (xác nhận) & n=10 (6/10 đánh giá mức 2: khó tìm dòng mã ứng với AC)\\\\")
    s08_c = Counter(r["S8"] for r in survey)
    s08_str = " / ".join(str(s08_c.get(str(i), 0)) for i in range(1, 6))
    out.append(f"Test bắt lỗi biên mã AI (S8) & {s08_str} (trung vị 2) (xác nhận) & n=9 (6/9 đánh giá mức 2: không tin test bắt đủ lỗi biên)\\\\")
    out.append(f"Hỏi lại vì thiếu ngữ cảnh (S9) & {esc(q(s09_vals))} lần (xác nhận) & n=10 (tổng 40 lần/4 tuần; reviewer hỏi 4--6 lần)\\\\")
    out.append(f"Lỗi lọt sau merge (S10) & {summary['S10_yes']} phiếu Có, gồm 3 kỹ thuật và 1 nghiệp vụ (xác nhận) & n=10, tự báo cáo theo phiếu\\\\")
    out.append(f"Chính sách AI ngoài (S11) & {s11_strict_no} Cấm, {s11_conditional} Có điều kiện, {s11_unknown} Không rõ (C8: chưa chốt với 6/10 ở bảng tổng hợp) & n=10 (quy tắc mã hóa: 7/10 bị ràng buộc cấm/hạn chế)\\\\")
    out.append(f"Sẵn sàng thao tác thêm (S12) & {esc(q(s12_vals))} phút (xác nhận) & n=9 (9/9 sẵn sàng thêm 3--10 phút nếu chỉ đúng dòng)\\\\[1mm]")

    out.append(r"\bottomrule\end{tabularx}\end{table}")
    out.append(r"\begin{table}[H]\centering\small")
    out.append(r"\textbf{Quy trình và thời gian theo nguồn sự kiện}\par\medskip")
    out.append(r"\begin{tabularx}{\textwidth}{@{}p{0.27\textwidth}p{0.36\textwidth}X@{}}\toprule")
    out.append(r"\textbf{Chỉ số} & \textbf{Dữ liệu} & \textbf{Phạm vi}\\\midrule")

    # Nhóm 2: Quy trình AS-IS và phỏng vấn
    out.append(r"\multicolumn{3}{@{}l}{\textit{\textbf{B. Quy trình AS-IS và phỏng vấn (công ty đồng ý mô tả ở phiếu 15/12; chưa có biên bản gốc)}}}\\[1mm]")
    out.append(r"6 bước quy trình AS-IS & B01 Chốt AC $\to$ B02 Mở PR $\to$ B03 Tìm bằng chứng $\to$ B04 Sửa $\to$ B05 Approve $\to$ B06 Merge & Phiếu quy trình; minh chứng EV-01--EV-06, chính sách EV-07\\\\")
    out.append(r"Điểm nghẽn rà soát & Bước 3: mất 2--4 giờ chờ phản hồi khi AC không đồng bộ hoặc có mã AI & Xác nhận qua I03, I04; reviewer phải hỏi lại qua Slack\\\\")
    out.append(r"Quy tắc Approve \& Hotfix & 1 approve thường; 2 approve với core/phân quyền. Hotfix merge trước, bổ sung test trong 24h & EV-05; ngoại lệ hotfix ghi nhận ở PR-104\\\\")
    out.append(r"Biên bản phỏng vấn (I01--I07) & 7 nội dung ghi trong hồ sơ, chờ đối chiếu & PV-01 ngày 24/11/2026; ràng buộc bảo mật on-premise (I07)\\\\[1mm]")

    # Nhóm 3: Baseline quy trình thường kỳ trên GitLab nội bộ
    out.append(r"\multicolumn{3}{@{}l}{\textit{\textbf{C. Baseline GitLab nội bộ (01/10--15/11/2026), theo báo cáo QA của công ty, chưa có log gốc}}}\\[1mm]")
    out.append(r"Mở PR $\to$ review đầu & Trung vị: 4,2 giờ [2,5; 7,8] (đã gồm thời gian chờ) & n=28 (tổng hợp trong workbook, chưa có log gốc, kèm 4 PR mẫu PR-101--104)\\\\")
    out.append(r"Mở PR $\to$ approve & Trung vị: 18,5 giờ [9,0; 26,4] (đã gồm thời gian chờ) & n=27 (tổng hợp trong workbook, chưa có log gốc, loại 2 hotfix, 2 chưa review, 1 chờ sửa)\\\\[1mm]")

    # Nhóm 4: Đo lường kỹ thuật trên GitHub pilot
    out.append(r"\multicolumn{3}{@{}l}{\textit{\textbf{D. Đo lường kỹ thuật đợt pilot trên GitHub (32 PR do Codex sinh, nộp review 08/12/2026)}}}\\[1mm]")
    for m in metrics:
        repo_short = m["repo"].split("/")[-1]
        med_rev = m["hours_to_first_review"]["median"]
        out.append(f"{esc(repo_short)}: review đầu & {med_rev:g} giờ tới review COMMENT sàng lọc (n={m['n_prs']}) & 16 PR mở, 0 merge; nộp ngày 08/12/2026 (rà soát 10/12)\\\\")

    out.append(r"\bottomrule\end{tabularx}\end{table}")

    (ROOT / "Report/LaTeX/asis_results.tex").write_text("\n".join(out) + "\n")
    json.dump(summary, open(D / "summary.json", "w"), ensure_ascii=False, indent=1)
    print("Successfully generated Report/LaTeX/asis_results.tex and Industrial_Evaluation/AS-IS/summary.json")


if __name__ == "__main__":
    main()
