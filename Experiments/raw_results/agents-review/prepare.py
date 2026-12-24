"""Build blind review packets for the 4-agent panel from the PR100 pilot kit.

Packets hold only the criterion, changed files, diff and (mode B) local CodeTrust output.
The oracle stays in Experiments/raw_results/agents-review/<run>/kit/coordinator and is never copied into a packet.
Run: PILOT_CORPUS=Experiments/pr_hard PILOT_RUN=pr_hard .venv/bin/python Experiments/raw_results/agents-review/prepare.py
"""
import csv
import io
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path[:0] = [str(ROOT / "Experiments/pilot_pr100"), str(ROOT / "Experiments"), str(ROOT / "Code")]
import os  # noqa: E402
import pilot  # noqa: E402

RUN = os.environ.get("PILOT_RUN", "pr100")
HERE = BASE / RUN

AGENTS = ["AG1", "AG2", "AG3", "AG4"]
PERSONAS = {
    "AG1": "Reviewer thận trọng: chỉ kết luận met khi mã chứng minh trực tiếp toàn bộ tiêu chí; nếu không chắc thì abstain.",
    "AG2": "Reviewer nhanh, thiên về chấp nhận: met nếu hành vi đúng có khả năng cao; unmet chỉ khi thấy rõ lỗi.",
    "AG3": "Reviewer chú trọng điều kiện biên: thử các giá trị ở ngưỡng, rỗng, âm, năm nhuận; unmet khi có đầu vào vi phạm tiêu chí.",
    "AG4": "Reviewer bám nghĩa đen: tách tiêu chí thành từng vế và đối chiếu từng vế với mã; met chỉ khi mọi vế đều có.",
}
ANSWER = """Ghi câu trả lời vào `{answer}` đúng một đối tượng JSON:
{{"evidence": "<path>:<line> hoặc rỗng", "verdict": "met|unmet|abstain", "note": "<lý do ngắn>"{extra}}}
"""


def main():
    kit = HERE / "kit"
    if kit.exists():
        raise SystemExit(f"{kit.relative_to(ROOT)} đã tồn tại; xóa thủ công nếu muốn dựng lại.")
    pilot.build(kit, AGENTS)
    schedule = pilot.read_csv(kit / "coordinator/schedule.csv")
    criteria = {r["pr_id"]: r for r in pilot.read_csv(kit / "coordinator/criteria.csv")}
    with tempfile.TemporaryDirectory() as tmp:
        repo = pilot.clone(Path(tmp) / "repo")
        for row in schedule:
            git = lambda *a: subprocess.check_output(["git", "-C", str(repo), *a], text=True)
            changed = git("diff", "--name-only", row["base_sha"], row["head_sha"]).split()
            files = "\n\n".join(f"### {p}\n```python\n" + "".join(f"{i:>3}| {l}\n" for i, l in enumerate(git("show", f"{row['head_sha']}:{p}").splitlines(), 1)) + "```" for p in changed)
            tool = ""
            if row["mode"] == "B":
                buffer = io.StringIO()
                with redirect_stdout(buffer):
                    pilot.codetrust_view(repo, row, criteria[row["pr_id"]]["criterion"])
                tool = "\n## Đầu ra CodeTrust (cục bộ, gợi ý có thể sai)\n```\n" + buffer.getvalue().strip() + "\n```\n"
            extra = (', "contract": {"function": "<tên hàm hoặc rỗng>", "post": "<hậu điều kiện Python, ví dụ __return__ == (quantity >= 1), hoặc rỗng>"}'
                     if row["mode"] == "B" else "")
            folder = HERE / "packets" / row["reviewer_id"]
            folder.mkdir(parents=True, exist_ok=True)
            answer = f"{HERE.relative_to(ROOT)}/answers/{row['reviewer_id']}/{row['session_id']}.json"
            (folder / f"{row['session_id']}.md").write_text(
                f"# Phiên {row['session_id']} · chế độ {row['mode']}\n\nVai trò: {PERSONAS[row['reviewer_id']]}\n\n"
                f"## Tiêu chí\n{criteria[row['pr_id']]['criterion']}\n\n## Tệp thay đổi (số dòng ở đầu)\n{files}\n\n"
                f"## Diff\n```diff\n{git('diff', row['base_sha'], row['head_sha'])}```\n{tool}\n"
                + ANSWER.format(answer=answer, extra=extra), encoding="utf-8")
    print(f"Đã tạo {len(schedule)} gói trong {HERE.relative_to(ROOT)}/packets/")


if __name__ == "__main__":
    main()
