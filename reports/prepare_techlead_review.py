"""Draw a stratified random sample of pilot PRs for one human reviewer and emit blank review forms.

Oracle labels are used only for stratification and are written to an internal file, never to the form.
"""
import argparse
import csv
import json
import random
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CMP = ROOT / "bkpussoft-pilot-reports" / "codetrust-ai-comparison"
CATALOG = ROOT / "bkpussoft-pilot-reports" / "codetrust-pilot-evidence" / "catalog.json"
FIELDS = ["order", "pr", "repo", "url", "head", "arm", "start", "end", "verdict",
          "location", "evidence", "confidence_1_5", "tool_helpful", "tool_comment"]


def draw(locked, seed, per_lang, unmet_per_lang):
    rng = random.Random(seed)
    picks = []
    for lang in "PT":
        prs = sorted(p for p in locked if p[0] == lang)
        unmet = [p for p in prs if locked[p]["status"] == "unmet"]
        met = [p for p in prs if locked[p]["status"] == "met"]
        chosen = rng.sample(unmet, unmet_per_lang) + rng.sample(met, per_lang - unmet_per_lang)
        arms = ["A", "B"] * (per_lang // 2)
        rng.shuffle(arms)
        rng.shuffle(chosen)
        picks += [(p, a) for p, a in zip(chosen, arms)]
    rng.shuffle(picks)
    return picks


def form_entry(i, pr, arm, data, url):
    lines = [f"## {i}. {pr} — Nhánh {arm}", "",
             f"- Link: {url}", f"- Head SHA: `{data['head']}`",
             f"- Tiêu chí (AC): {data['criterion']}", ""]
    if arm == "B":
        h = data["heuristic"]
        lines.append("**Gợi ý của CodeTrust (đầu ra công cụ, có thể sai):**")
        lines += [f"- Vị trí ứng viên: `{l['path']}:{l['line']}`" for l in h.get("links", [])[:3]]
        lines += [f"- Câu hỏi: {f['question']}" for f in h.get("findings", [])[:3]]
        lines.append("")
    else:
        lines += ["*Nhánh A: review như bình thường, chỉ dùng diff và tiêu chí.*", ""]
    lines += ["| Trường | Tech lead điền |", "|---|---|",
              "| Bắt đầu (DD/MM/YYYY HH:MM) | |", "| Kết thúc (DD/MM/YYYY HH:MM) | |",
              "| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |",
              "| Vị trí bằng chứng (tệp:dòng) | |", "| Bằng chứng (1–2 câu) | |",
              "| Độ chắc chắn (1–5) | |"]
    if arm == "B":
        lines += ["| CodeTrust giúp / không giúp / gây nhiễu | |", "| Nhận xét về công cụ | |"]
    return lines + [""]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "pilot_templates" / "techlead")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--per-lang", type=int, default=4)
    ap.add_argument("--unmet-per-lang", type=int, default=1)
    args = ap.parse_args()
    seed = args.seed if args.seed is not None else secrets.randbits(32)
    locked = json.load(open(CMP / "oracle-scores.json"))["locked"]
    urls = {(r["repo"], r["head"]): r["url"] for r in json.load(open(CATALOG))["rows"]}
    picks = draw(locked, seed, args.per_lang, args.unmet_per_lang)
    args.out.mkdir(parents=True, exist_ok=True)

    form = ["# Phiếu review PR — pilot CodeTrust tại BKplusSoft", "",
            "Review theo đúng thứ tự dưới đây. Không approve, không merge.",
            "Với mỗi PR: ghi ngày giờ bắt đầu khi mở diff, ngày giờ kết thúc khi có kết luận.",
            "Nhánh A chỉ dùng diff và tiêu chí. Nhánh B được xem thêm gợi ý của CodeTrust.", ""]
    rows, internal = [], []
    for i, (pr, arm) in enumerate(picks, 1):
        data = json.load(open(CMP / "input-B" / f"{pr}.json"))
        url = urls.get((data["repo"], data["head"]), "")
        form += form_entry(i, pr, arm, data, url)
        rows.append({**{k: "" for k in FIELDS}, "order": i, "pr": pr, "repo": data["repo"],
                     "url": url, "head": data["head"], "arm": arm})
        internal.append({"order": i, "pr": pr, "arm": arm, "oracle": locked[pr]["status"],
                         "oracle_locations": locked[pr]["locations"]})
    (args.out / "phieu_review_techlead.md").write_text("\n".join(form), encoding="utf-8")
    with open(args.out / "ket_qua_techlead.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    (args.out / "_NOI_BO_KHONG_GUI_boc_tham.json").write_text(json.dumps(
        {"seed": seed, "per_lang": args.per_lang, "unmet_per_lang": args.unmet_per_lang,
         "picks": internal}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"seed={seed}", *[f"{i}. {p} {a}" for i, (p, a) in enumerate(picks, 1)], sep="\n")


if __name__ == "__main__":
    main()
