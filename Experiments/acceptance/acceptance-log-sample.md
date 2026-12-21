# Log nghiệm thu đầu-cuối CodeTrust

- Thời điểm: 2026-12-14T10:16:47+0700
- Đối tượng: PR mẫu `/api/sample/repair` (`clamp.py`), tiêu chí: “clamp must bound the value to [0, hi]”
- Môi trường: server cục bộ `make run`; đề xuất sửa: z-ai/glm-5.3 (reasoning low), được phép mô hình ngoài.

| Bước | HTTP | ms | Kết quả |
|---|---:|---:|---|
| import_pr `` | 200 | 0.7 | snapshot a9f2ad27 (1 tệp) |
| analyze `` | 201 | 2.1 | review 5628bf42, 4 mệnh đề |
| validate_statement `clamp.py:1:1` | 200 | 0.5 | ok |
| validate_statement `clamp.py:2:2` | 200 | 0.5 | ok |
| validate_statement `clamp.py:3:3` | 200 | 0.5 | ok |
| validate_statement `clamp.py:4:4` | 200 | 0.5 | ok |
| add_contract `clamp.py:2:2` | 201 | 0.4 | contract cho `clamp` |
| propose_checks `` | 200 | 0.4 | 1 kiểm tra |
| run_checks `` | 200 | 155.3 | contract-clamp.py:2:2=counterexample |
| repair_propose `` | 201 | 1377.8 | proposed |
| repair_apply `` | 201 | 2.9 | {"status": "not_run", "reason": "Chưa chạy: cần reviewer xác nhận mệnh đề, phê d |
| validate_child `clamp.py:1:1` | 200 | 0.7 | {} |
| validate_child `clamp.py:2:2` | 200 | 0.7 | {} |
| validate_child `clamp.py:3:3` | 200 | 0.7 | {} |
| validate_child `clamp.py:4:4` | 200 | 0.7 | {} |
| validate_child `clamp.py:5:5` | 200 | 0.7 | {} |
| validate_child `clamp.py:6:6` | 200 | 0.6 | {} |
| add_contract_child `` | 201 | 0.7 | {} |
| propose_child `` | 200 | 0.5 | {"status": "not_run", "reason": "Các kiểm tra đang chờ reviewer phê duyệt trước  |
| run_child `` | 200 | 164.2 | {"status": "ran", "outcomes": ["confirmed_all_paths"], "snapshot_sha256": "dc51f |
| final_state `` | 200 | 1.0 | {"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e740 |

Kết quả CrossHair cuối: `{"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e7409dba054a378915a2e0de63b2cb6de8d8419b1b2a1bc628be6dcbcb", "validation_sequence": 4}`
