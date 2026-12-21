# Log nghiệm thu đầu-cuối CodeTrust

- Thời điểm: 2026-12-08T17:11:40+0700
- Đối tượng: PR #11 kho `BKplusSoftInc/api-python-codebase`, tiêu chí: “Role endpoints must enforce permission checks for superuser scope”
- Môi trường: server cục bộ `make run`, không AI ngoài.

| Bước | HTTP | ms | Kết quả |
|---|---:|---:|---|
| import_pr `` | 201 | 4920.3 | snapshot 01b133ec (2 tệp) |
| analyze `` | 201 | 13.4 | review 352454f5, 64 mệnh đề |
| validate_statement `app.py:1:1` | 200 | 0.8 | ok |
| validate_statement `app.py:2:2` | 200 | 0.6 | ok |
| validate_statement `app.py:3:3` | 200 | 0.5 | ok |
| validate_statement `app.py:4:4` | 200 | 0.5 | ok |
| validate_statement `app.py:5:5` | 200 | 0.5 | ok |
| validate_statement `app.py:6:6` | 200 | 0.5 | ok |
| validate_statement `app.py:7:7` | 200 | 0.4 | ok |
| validate_statement `app.py:8:8` | 200 | 0.5 | ok |
| validate_statement `app.py:9:9` | 200 | 0.5 | ok |
| validate_statement `app.py:10:10` | 200 | 0.5 | ok |
| validate_statement `app.py:12:11` | 200 | 0.4 | ok |
| validate_statement `app.py:12:12` | 200 | 0.4 | ok |
| validate_statement `app.py:16:13` | 200 | 0.4 | ok |
| validate_statement `app.py:17:14` | 200 | 0.4 | ok |
| validate_statement `app.py:15:15` | 200 | 0.4 | ok |
| validate_statement `app.py:19:16` | 200 | 0.4 | ok |
| validate_statement `app.py:21:17` | 200 | 0.4 | ok |
| validate_statement `app.py:23:18` | 200 | 0.5 | ok |
| validate_statement `app.py:25:19` | 200 | 0.5 | ok |
| validate_statement `app.py:27:20` | 200 | 0.5 | ok |
| validate_statement `app.py:29:21` | 200 | 0.4 | ok |
| validate_statement `app.py:31:22` | 200 | 0.4 | ok |
| validate_statement `app.py:33:23` | 200 | 0.4 | ok |
| validate_statement `app.py:35:24` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:1:1` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:3:2` | 200 | 0.8 | ok |
| validate_statement `endpoints/roles_crud.py:4:3` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:7:4` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:8:5` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:8:6` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:9:7` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:9:8` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:10:9` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:11:10` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:14:11` | 200 | 0.7 | ok |
| validate_statement `endpoints/roles_crud.py:15:12` | 200 | 1.0 | ok |
| validate_statement `endpoints/roles_crud.py:15:13` | 200 | 0.7 | ok |
| validate_statement `endpoints/roles_crud.py:15:14` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:15:15` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:18:16` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:19:17` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:19:18` | 200 | 0.9 | ok |
| validate_statement `endpoints/roles_crud.py:19:19` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:19:20` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:22:21` | 200 | 0.6 | ok |
| validate_statement `endpoints/roles_crud.py:23:22` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:23:23` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:23:24` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:26:25` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:27:26` | 200 | 0.5 | ok |
| validate_statement `endpoints/roles_crud.py:27:27` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:27:28` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:27:29` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:27:30` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:30:31` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:31:32` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:31:33` | 200 | 0.3 | ok |
| validate_statement `endpoints/roles_crud.py:31:34` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:34:35` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:35:36` | 200 | 0.3 | ok |
| validate_statement `endpoints/roles_crud.py:36:37` | 200 | 0.3 | ok |
| validate_statement `endpoints/roles_crud.py:37:38` | 200 | 0.3 | ok |
| validate_statement `endpoints/roles_crud.py:38:39` | 200 | 0.4 | ok |
| validate_statement `endpoints/roles_crud.py:39:40` | 200 | 0.4 | ok |
| add_contract `` | 201 | 0.4 | contract cho `name` |
| propose_checks `` | 200 | 0.4 | 1 kiểm tra |
| run_checks `` | 200 | 157.1 | contract-endpoints/roles_crud.py:8:5=error |
| final_state `` | 200 | 2.3 | {"status": "ran", "outcomes": ["error"], "snapshot_sha256": "a6dd87398789e40329a |

Kết quả CrossHair cuối: `{"status": "ran", "outcomes": ["error"], "snapshot_sha256": "a6dd87398789e40329a017374f56b4f394995f678544cc917ac282e4dc6d422e", "validation_sequence": 64}`
