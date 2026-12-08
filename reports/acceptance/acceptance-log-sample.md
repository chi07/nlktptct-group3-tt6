# Log nghiệm thu đầu-cuối CodeTrust

- Thời điểm: 2026-12-08T17:36:34+0700
- Đối tượng: PR mẫu `/api/sample/repair` (`clamp.py`), tiêu chí: “clamp must bound the value to [0, hi]”
- Môi trường: server cục bộ `make run`, không AI ngoài.

| Bước | HTTP | ms | Kết quả |
|---|---:|---:|---|
| import_pr `` | 200 | 1.5 | snapshot ab2a5bc1 (1 tệp) |
| analyze `` | 201 | 4.3 | review e58a7b7b, 4 mệnh đề |
| validate_statement `clamp.py:1:1` | 200 | 0.9 | ok |
| validate_statement `clamp.py:2:2` | 200 | 0.9 | ok |
| validate_statement `clamp.py:3:3` | 200 | 0.8 | ok |
| validate_statement `clamp.py:4:4` | 200 | 0.8 | ok |
| add_contract `` | 201 | 0.8 | contract cho `clamp` |
| propose_checks `` | 200 | 0.7 | 1 kiểm tra |
| run_checks `` | 200 | 159.6 | contract-clamp.py:2:2=counterexample |
| repair_propose `` | 201 | 62215.4 | proposed |
| repair_apply `` | 201 | 12.3 | {"status": "not_run", "reason": "Chưa chạy: cần reviewer xác nhận mệnh đề, phê d |
| validate_child `clamp.py:1:1` | 200 | 0.6 | {} |
| validate_child `clamp.py:2:2` | 200 | 0.5 | {} |
| validate_child `clamp.py:3:3` | 200 | 0.5 | {} |
| validate_child `clamp.py:4:4` | 200 | 0.7 | {} |
| validate_child `clamp.py:4:5` | 200 | 0.6 | {} |
| add_contract_child `` | 201 | 1.1 | {} |
| propose_child `` | 200 | 0.9 | {"status": "not_run", "reason": "Các kiểm tra đang chờ reviewer phê duyệt trước  |
| run_child `` | 200 | 352.9 | {"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "e0c80a94eb |
| final_state `` | 200 | 1.4 | {"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e740 |

Kết quả CrossHair cuối: `{"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e7409dba054a378915a2e0de63b2cb6de8d8419b1b2a1bc628be6dcbcb", "validation_sequence": 4}`
