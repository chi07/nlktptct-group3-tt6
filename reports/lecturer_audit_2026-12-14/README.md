# Bằng chứng kiểm tra theo phiếu giảng viên, 14/12/2026

Kết luận và ma trận: [docs/lecturer_review_2026-12-14.md](../../docs/lecturer_review_2026-12-14.md).

- `environment.json`: phiên bản, HEAD và hash các tài liệu đã đọc; kết quả HTTP.
- `tests.txt`: log `make test` khi được phép mở localhost.
- `pr100-local.json`: phân tích lại đúng các SHA trong bundle lưu, không sinh corpus mới.
- `pr100-crosshair.json`: chạy lại 20 hợp đồng PR100. Giữ các trường isolation trong từng kết quả.
- `api-heldout-summary.json`: chỉ số từ lượt chạy held-out; oracle CPython dùng dữ liệu đã lưu.
- `s03-fp-attribution.json`: phép thử tối thiểu phân bổ FP sai nhóm trong runner S03.

Chạy tại gốc repo, không cần dịch vụ mô hình:

```sh
make test
node --check codetrust/static/app.js
python3 reports/verify_submission_evidence.py
(cd codetrust && ../.venv/bin/python -m benchmark.api_run --seed-set heldout --out /tmp/codetrust-audit-api-heldout.json)
```

Để kiểm tra PR100 khi Git chưa hỗ trợ các tùy chọn khởi tạo corpus, đánh giá bundle đã lưu:

```sh
PYTHONPATH=codetrust .venv/bin/python - <<'PY'
import json, subprocess, tempfile
from pathlib import Path
from benchmark.pr_run import evaluate
with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp) / 'repo'
    subprocess.run(['git', 'clone', '--quiet', str(Path('reports/pr100/pr100.bundle').resolve()), str(repo)], check=True)
    result, oracle = evaluate(repo, json.loads(Path('reports/pr100/manifest.json').read_text()))
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, indent=2))
PY
```

Chạy CrossHair trong bản sao để giữ nguyên kết quả cũ:

```sh
mkdir -p /tmp/codetrust-audit-contracts-copy
cp reports/pr100/manifest.json reports/pr100/pr100.bundle /tmp/codetrust-audit-contracts-copy/
PYTHONPATH=codetrust .venv/bin/python -m benchmark.pr_contracts /tmp/codetrust-audit-contracts-copy
```

Thời gian phụ thuộc máy. `confirmed_all_paths` chỉ áp dụng theo hợp đồng/kiểu/bound được ghi; lần này chưa có isolation mạng/filesystem. Không chạy lại mô hình LLM, oracle CPython đa phiên bản, browser acceptance hoặc build LaTeX trong hồ sơ này.
