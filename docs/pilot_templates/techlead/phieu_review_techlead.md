# Phiếu review PR — pilot CodeTrust tại BKplusSoft

Review theo đúng thứ tự dưới đây. Không approve, không merge.
Với mỗi PR: ghi ngày giờ bắt đầu khi mở diff, ngày giờ kết thúc khi có kết luận.
Nhánh A chỉ dùng diff và tiêu chí. Nhánh B được xem thêm gợi ý của CodeTrust.

## 1. T15 — Nhánh B

- Link: https://github.com/BKplusSoftInc/api-typescript-codebase/pull/15
- Head SHA: `96f14fa5b3e8deec70bb85173b2056e22a541d76`
- Tiêu chí (AC): GET /v1/me/permissions trả danh sách quyền hiện tại không trùng và trạng thái superuser.

**Gợi ý của CodeTrust (đầu ra công cụ, có thể sai):**
- Vị trí ứng viên: `src/app.ts:31`
- Vị trí ứng viên: `src/app.ts:2`
- Vị trí ứng viên: `src/app.ts:29`
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Trả về `{ superuser: user.superuser, permissions: grants.rows.map(grant => grant.name) }`. — đây có phải hành vi dự kiến không?

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |
| CodeTrust giúp / không giúp / gây nhiễu | |
| Nhận xét về công cụ | |

## 2. T06 — Nhánh A

- Link: https://github.com/BKplusSoftInc/api-typescript-codebase/pull/6
- Head SHA: `bafc644891e030a8aefe6cf03052d0f56849497d`
- Tiêu chí (AC): GET /v1/me trả hồ sơ của token hợp lệ, không có password hash. Thiếu token nhận 401.

*Nhánh A: review như bình thường, chỉ dùng diff và tiêu chí.*

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |

## 3. T09 — Nhánh B

- Link: https://github.com/BKplusSoftInc/api-typescript-codebase/pull/9
- Head SHA: `2be3b2d5d6651da7a61d0542c65d97a0f7f5123f`
- Tiêu chí (AC): Người có quyền có thể kích hoạt hoặc vô hiệu hóa user. Vô hiệu hóa làm session cũ mất hiệu lực.

**Gợi ý của CodeTrust (đầu ra công cụ, có thể sai):**
- Vị trí ứng viên: `src/endpoints/activation.ts:12`
- Vị trí ứng viên: `src/endpoints/activation.ts:12`
- Vị trí ứng viên: `src/app.ts:20`
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Kiểm tra `typeof value !== 'boolean'` để chọn nhánh if. — đây có phải hành vi dự kiến không?
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Kiểm tra `!value` để chọn nhánh if. — đây có phải hành vi dự kiến không?
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Trả về `account`. — đây có phải hành vi dự kiến không?

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |
| CodeTrust giúp / không giúp / gây nhiễu | |
| Nhận xét về công cụ | |

## 4. T12 — Nhánh A

- Link: https://github.com/BKplusSoftInc/api-typescript-codebase/pull/12
- Head SHA: `d40e62ef76639feb027d9df92df3e382d0282c64`
- Tiêu chí (AC): Danh mục permission hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa permission.

*Nhánh A: review như bình thường, chỉ dùng diff và tiêu chí.*

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |

## 5. P05 — Nhánh B

- Link: https://github.com/BKplusSoftInc/api-python-codebase/pull/5
- Head SHA: `21d75817d439c1128c7c95d7240e69c3eb344890`
- Tiêu chí (AC): Đăng xuất thu hồi session hiện tại và token đó không còn truy cập được API.

**Gợi ý của CodeTrust (đầu ra công cụ, có thể sai):**
- Vị trí ứng viên: `app.py:1`
- Vị trí ứng viên: `endpoints/logout.py:4`
- Vị trí ứng viên: `endpoints/logout.py:9`
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Trả về `{'status': 'ok'}`. — đây có phải hành vi dự kiến không?

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |
| CodeTrust giúp / không giúp / gây nhiễu | |
| Nhận xét về công cụ | |

## 6. P07 — Nhánh A

- Link: https://github.com/BKplusSoftInc/api-python-codebase/pull/7
- Head SHA: `adfe20b0caf4e5e70d7e53fa41ef869d751a592e`
- Tiêu chí (AC): Đổi mật khẩu hợp lệ thu hồi mọi session đang có của tài khoản.

*Nhánh A: review như bình thường, chỉ dùng diff và tiêu chí.*

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |

## 7. P08 — Nhánh A

- Link: https://github.com/BKplusSoftInc/api-python-codebase/pull/8
- Head SHA: `bdee4f1d67305c42e70c07c631ab2c87bd462fac`
- Tiêu chí (AC): CRUD user kiểm tra quyền theo hành động và bảo vệ tài khoản superuser khỏi cập nhật hoặc xóa qua endpoint.

*Nhánh A: review như bình thường, chỉ dùng diff và tiêu chí.*

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |

## 8. P12 — Nhánh B

- Link: https://github.com/BKplusSoftInc/api-python-codebase/pull/12
- Head SHA: `186a5132f93c1ce6bd2d6a81d0a9c2e1345f1e9e`
- Tiêu chí (AC): Danh mục permission hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa permission.

**Gợi ý của CodeTrust (đầu ra công cụ, có thể sai):**
- Vị trí ứng viên: `app.py:1`
- Vị trí ứng viên: `endpoints/permissions_crud.py:23`
- Vị trí ứng viên: `endpoints/permissions_crud.py:19`
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Trả về `{'status': 'ok'}`. — đây có phải hành vi dự kiến không?
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Nếu `not re.fullmatch('[a-z][a-z0-9_]{0,31}\\.[a-z][a-z0-9_]{0,31}', value)` thì thực hiện nhánh điều kiện. — đây có phải hành vi dự kiến không?
- Câu hỏi: Mệnh đề mã này chưa có yêu cầu truy vết: Trả về `value`. — đây có phải hành vi dự kiến không?

| Trường | Tech lead điền |
|---|---|
| Bắt đầu (DD/MM/YYYY HH:MM) | |
| Kết thúc (DD/MM/YYYY HH:MM) | |
| Kết luận: ĐẠT / KHÔNG ĐẠT / CHƯA ĐỦ BẰNG CHỨNG | |
| Vị trí bằng chứng (tệp:dòng) | |
| Bằng chứng (1–2 câu) | |
| Độ chắc chắn (1–5) | |
| CodeTrust giúp / không giúp / gây nhiễu | |
| Nhận xét về công cụ | |
