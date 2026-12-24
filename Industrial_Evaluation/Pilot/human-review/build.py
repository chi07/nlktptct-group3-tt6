"""Gom bộ gửi người review: một tệp HTML offline cho mỗi người và phiếu κ trống.

Run: .venv/bin/python Industrial_Evaluation/Pilot/human-review/build.py RV1 RV2 [RV3 RV4]
Tạo Industrial_Evaluation/Pilot/human-review/coordinator/ (GIỮ LẠI, có oracle) và Industrial_Evaluation/Pilot/human-review/send/<bí danh>/ (gửi đi).
Mặc định dùng tập khó Experiments/pr_hard; đặt PILOT_CORPUS để đổi tập.
"""
import io
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__import__("os").environ.get("HUMAN_REVIEW_OUT", Path(__file__).resolve().parent))
os.environ.setdefault("PILOT_CORPUS", str(ROOT / "Experiments/pr_hard"))
sys.path[:0] = [str(ROOT / "Experiments/pilot_pr100"), str(ROOT / "Experiments"), str(ROOT / "Code")]
import pilot  # noqa: E402

GUIDE = """# Hướng dẫn cho người tham gia (khoảng 1–1,5 giờ)

Cảm ơn bạn đã tham gia. Bạn đánh giá 12 thay đổi mã Python nhỏ: mỗi thay đổi có một tiêu chí, bạn tìm dòng mã thể hiện tiêu chí và kết luận mã có đạt tiêu chí không.

1. Mở `review_{alias}.html` bằng Chrome, Edge hoặc Firefox (bấm đúp). Không cần mạng hay cài đặt.
2. Làm lần lượt từng phiên. Bấm **Bắt đầu phiên** chỉ khi đã sẵn sàng; đồng hồ chạy từ lúc đó.
3. Bấm vào dòng mã liên quan (hoặc **Không tìm được**), rồi chọn **Đạt / Không đạt / Không chắc**.
4. Ở chế độ B có khung gợi ý của công cụ CodeTrust. Gợi ý có thể sai, hãy tự kiểm tra.
5. Làm một mạch, không mở tab khác, không hỏi người khác, không dùng AI. Có thể nghỉ giữa hai phiên.
6. Xong thì bấm **Xuất kết quả** và gửi tệp `ket_qua_{alias}.json` cho điều phối viên. Không sửa tệp này.

Trang tự lưu tiến độ trong trình duyệt; nếu lỡ đóng, mở lại đúng tệp trên cùng trình duyệt để tiếp tục.

Phần thứ hai (nếu được nhờ): điền cột `reviewer`, `decision`, `reason`, `date` trong `titles.csv` và `trace.csv` bằng Excel, làm một mình, rồi gửi lại.
"""


def main(aliases):
    if (HERE / "coordinator").exists():
        raise SystemExit("Industrial_Evaluation/Pilot/human-review/coordinator đã tồn tại; bộ đã được khóa. Xóa thủ công nếu thật sự muốn dựng lại.")
    kit = HERE / "coordinator" / "kit"
    pilot.build(kit, aliases)
    kit_id = secrets.token_hex(8)
    schedule = pilot.read_csv(kit / "coordinator/schedule.csv")
    criteria = {r["pr_id"]: r for r in pilot.read_csv(kit / "coordinator/criteria.csv")}
    template = (Path(__file__).resolve().parent / "form_template.html").read_text(encoding="utf-8")
    labels = HERE / "coordinator" / "label_sheets"
    subprocess.run([sys.executable, str(ROOT / "Experiments/independent_labels.py"), "prepare", str(labels)], check=True, stdout=subprocess.DEVNULL)
    with tempfile.TemporaryDirectory() as tmp:
        repo = pilot.clone(Path(tmp) / "repo")
        git = lambda *a: subprocess.check_output(["git", "-C", str(repo), *a], text=True)
        for alias in aliases:
            sessions = []
            for row in (r for r in schedule if r["reviewer_id"] == alias):
                changed = git("diff", "--name-only", row["base_sha"], row["head_sha"]).split()
                tool = ""
                if row["mode"] == "B":
                    buffer = io.StringIO()
                    with redirect_stdout(buffer):
                        pilot.codetrust_view(repo, row, criteria[row["pr_id"]]["criterion"])
                    tool = buffer.getvalue().replace("--- CodeTrust (chạy cục bộ) ---", "").strip()
                sessions.append({"session_id": row["session_id"], "mode": row["mode"], "criterion": criteria[row["pr_id"]]["criterion"],
                                 "files": [{"path": p, "lines": git("show", f"{row['head_sha']}:{p}").splitlines()} for p in changed],
                                 "diff": git("diff", row["base_sha"], row["head_sha"]), "tool": tool})
            out = HERE / "send" / alias
            out.mkdir(parents=True)
            meta = {"kit_id": kit_id, "alias": alias, "corpus": Path(os.environ["PILOT_CORPUS"]).name}
            (out / f"review_{alias}.html").write_text(template.replace("__ALIAS__", alias).replace("__KIT__", json.dumps(meta))
                                                      .replace("__SESSIONS__", json.dumps(sessions, ensure_ascii=False)), encoding="utf-8")
            (out / "HUONG_DAN.md").write_text(GUIDE.format(alias=alias), encoding="utf-8")
            for name in ("titles.csv", "trace.csv"):
                shutil.copy(labels / name, out / name)
    (HERE / "coordinator" / "kit_id.txt").write_text(kit_id + "\n")
    print(f"Đã tạo gói cho {', '.join(aliases)} tại {HERE / 'send'}. Khóa {kit / 'coordinator/LOCK.json'} trước khi gửi.")


if __name__ == "__main__":
    if len(sys.argv) - 1 not in (2, 4):
        raise SystemExit(__doc__)
    main(sys.argv[1:])
