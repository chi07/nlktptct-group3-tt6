# Log nghiệm thu đầu-cuối CodeTrust

- Thời điểm: 2026-12-08T17:38:47+0700
- Đối tượng: PR #11 kho `BKplusSoftInc/api-typescript-codebase`, tiêu chí: “Role endpoints must enforce permission checks for superuser scope”
- Môi trường: server cục bộ `make run`, không AI ngoài.

| Bước | HTTP | ms | Kết quả |
|---|---:|---:|---|
| import_pr `` | 201 | 6025.2 | snapshot 19e59984 (2 tệp) |
| analyze `` | 201 | 471.1 | review d0c7046e, 68 mệnh đề |
| validate_statement `src/app.ts:1:1` | 200 | 1.1 | ok |
| validate_statement `src/app.ts:2:2` | 200 | 0.5 | ok |
| validate_statement `src/app.ts:3:3` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:4:4` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:5:5` | 200 | 0.5 | ok |
| validate_statement `src/app.ts:6:6` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:7:7` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:8:8` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:9:9` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:10:10` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:12:11` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:12:12` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:13:13` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:14:14` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:14:15` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:15:16` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:15:17` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:15:18` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:16:19` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:17:20` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:18:21` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:19:22` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:20:23` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:21:24` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:22:25` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:23:26` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:24:27` | 200 | 0.4 | ok |
| validate_statement `src/app.ts:25:28` | 200 | 0.3 | ok |
| validate_statement `src/app.ts:25:29` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:1:30` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:2:31` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:3:32` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:6:33` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:7:34` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:7:35` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:8:36` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:8:37` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:8:38` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:9:39` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:12:40` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:13:41` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:13:42` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:14:43` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:14:44` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:14:45` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:16:46` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:16:47` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:17:48` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:17:49` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:17:50` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:17:51` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:19:52` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:19:53` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:20:54` | 200 | 0.5 | ok |
| validate_statement `src/endpoints/roles-crud.ts:20:55` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:22:56` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:22:57` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:23:58` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:23:59` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:23:60` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:23:61` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:23:62` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:25:63` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:25:64` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:26:65` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:26:66` | 200 | 0.3 | ok |
| validate_statement `src/endpoints/roles-crud.ts:26:67` | 200 | 0.4 | ok |
| validate_statement `src/endpoints/roles-crud.ts:26:68` | 200 | 0.3 | ok |
| add_contract `src/app.ts:12:11` | 400 | 2.6 | Mệnh đề phải nằm trong hàm hoặc phương thức lớp cấp module. |
| propose_checks `` | 200 | 0.4 | 0 kiểm tra |
| run_checks `` | 400 | 0.4 | Chưa có kiểm tra nào được phê duyệt và đủ điều kiện chạy. |
| final_state `` | 200 | 6.6 | {"status": "not_run", "reason": "Các kiểm tra đang chờ reviewer phê duyệt trước  |

Kết quả CrossHair cuối: `{"status": "not_run", "reason": "Các kiểm tra đang chờ reviewer phê duyệt trước khi chạy CrossHair."}`
