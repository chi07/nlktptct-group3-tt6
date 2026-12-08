# Log nghiệm thu đầu-cuối CodeTrust

- Thời điểm: 2026-12-08T17:11:35+0700
- Đối tượng: PR mẫu `/api/sample/repair` (`clamp.py`), tiêu chí: “clamp must bound the value to [0, hi]”
- Môi trường: server cục bộ `make run`, không AI ngoài.

| Bước | HTTP | ms | Kết quả |
|---|---:|---:|---|
| import_pr `` | 200 | 1.2 | snapshot c8572e86 (1 tệp) |
| analyze `` | 201 | 2.8 | review af7ea8b1, 4 mệnh đề |
| validate_statement `clamp.py:1:1` | 200 | 0.7 | ok |
| validate_statement `clamp.py:2:2` | 200 | 0.6 | ok |
| validate_statement `clamp.py:3:3` | 200 | 0.6 | ok |
| validate_statement `clamp.py:4:4` | 200 | 0.6 | ok |
| add_contract `` | 201 | 0.6 | contract cho `clamp` |
| propose_checks `` | 200 | 0.5 | 1 kiểm tra |
| run_checks `` | 200 | 230.4 | contract-clamp.py:2:2=counterexample |
| final_state `` | 200 | 1.0 | {"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e740 |

Kết quả CrossHair cuối: `{"status": "ran", "outcomes": ["counterexample"], "snapshot_sha256": "c26181e7409dba054a378915a2e0de63b2cb6de8d8419b1b2a1bc628be6dcbcb", "validation_sequence": 4}`
