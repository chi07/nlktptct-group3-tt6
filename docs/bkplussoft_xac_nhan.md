# Đề nghị xác nhận dữ liệu và phạm vi sử dụng – BKplusSoft

**Gửi:** Anh/chị Tech lead R01 (đầu mối quy trình REPO-CORE-01), BKplusSoft
**Từ:** Nhóm 03, học phần IT5440, đề tài TT6 CodeTrust (đầu mối: Phạm Văn Chí)
**Thời gian cần:** khoảng 30 phút
**Đề nghị phản hồi trước:** 18/12/2026

## Vì sao cần anh/chị xác nhận

Báo cáo tiểu luận của nhóm dùng dữ liệu hiện trạng do BKplusSoft cung cấp: kết quả khảo sát, biên bản phỏng vấn, quy trình review 6 bước và số liệu thời gian review trên GitLab. Hội đồng chấm không có cách nào biết những dữ liệu này đến từ doanh nghiệp, trừ khi có xác nhận của doanh nghiệp. Hiện hồ sơ chỉ ghi "đã xác nhận" bằng chữ, chưa có xác nhận gửi từ địa chỉ công ty.

Nhóm cần anh/chị làm ba việc:

1. Cho biết dữ liệu được tạo và gửi cho nhóm như thế nào (Phần A).
2. Kiểm tra các con số nhóm đang dùng, và chọn giá trị đúng ở những chỗ đang lệch nhau (Phần B, C).
3. Đồng ý hoặc không đồng ý với từng phạm vi sử dụng (Phần D).

Phần E là tùy chọn. Nhóm sẽ dùng email trả lời của anh/chị làm căn cứ và lưu kèm hồ sơ. Không cần ký tay.

## Cách trả lời

- Trả lời bằng **email từ địa chỉ công ty**, dùng mẫu ở Phần F.
- Với mỗi dòng, ghi **Đúng**, **Sửa thành: …** hoặc **Không công bố**.
- Nếu không chắc một con số, ghi "Không xác nhận được". Nhóm sẽ ghi rõ trong báo cáo là số chưa được xác nhận, không tự sửa.
- Không cần gửi kèm mã nguồn hay dữ liệu khách hàng.

## Phần A – Nguồn gốc dữ liệu

Nhóm nhận các tệp dưới đây. Xin anh/chị điền các cột còn trống.

| Tệp nhóm đã nhận | Ai tạo (vai trò) | Tạo bằng công cụ gì | Gửi cho nhóm qua kênh nào | Ngày gửi |
|---|---|---|---|---|
| `Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx` (khảo sát, phỏng vấn, quy trình, sự kiện PR) | | | | |
| `02_Mau_quy_trinh_hien_tai_da_dien.docx` (phiếu quy trình AS-IS) | | | | |
| Số liệu baseline 28 PR GitLab (4,2 giờ; 18,5 giờ) | | | | |

Mốc thời gian nhóm đang ghi trong báo cáo. Xin xác nhận hoặc sửa:

| Mốc | Nhóm đang ghi | Xác nhận |
|---|---|---|
| Phát và thu phiếu khảo sát | 18/11 – 24/11/2026, 10/12 phiếu hợp lệ | |
| Buổi phỏng vấn PV-01 | 24/11/2026, hai người: R01 (Tech lead), R02 (Reviewer) | |
| Người thực hiện phỏng vấn và ghi biên bản | Phạm Văn Chí (Nhóm 3) | |
| R01 xác nhận phiếu quy trình AS-IS | 25/11/2026 hoặc 26/11/2026 (xem Phần C) | |
| Cửa sổ lấy số liệu baseline GitLab | 01/10 – 15/11/2026 | |
| Cửa sổ quan sát minh chứng EV-01 – EV-07 | 10/11 – 04/12/2026 | |
| Doanh nghiệp gửi các tệp trên cho nhóm | 08/12/2026 | |

## Phần B – Số liệu nhóm đang dùng

### B.1 Khảo sát (10 phiếu hợp lệ trên 12 lời mời)

| Mã | Nội dung | Nhóm đang ghi | Xác nhận |
|---|---|---|---|
| S1 | Người trả lời | 2 Tech lead, 3 Reviewer, 4 Tác giả PR, 1 BA | |
| S4 | Phút thao tác chủ động mỗi PR | Trung vị 22 phút (n = 9, BA không đọc diff) | |
| S5 | Tỷ lệ mã do AI sinh trong PR | 6 phiếu mức 26–50%, 2 phiếu 51–75%, 1 phiếu trên 75%, 1 không rõ | |
| S6 | Nguồn tiêu chí chấp nhận | 9/10 dựa vào ticket Jira | |
| S7 | Dễ tìm dòng mã ứng với tiêu chí (1–5) | Trung vị 2; 6/10 chọn mức 2 | |
| S8 | Tin test bắt được lỗi biên của mã AI (1–5) | Trung vị 2; 6/9 chọn mức 2 | |
| S9 | Số lần phải hỏi lại vì thiếu ngữ cảnh, 4 tuần | Tổng 40, trung vị 4 | |
| S10 | Có lỗi lọt sau merge | 4 phiếu "Có": 3 lỗi kỹ thuật, 1 lỗi nghiệp vụ | |
| S11 | Chính sách dùng AI bên ngoài | 4 cấm, 3 có điều kiện, 3 không rõ | |
| S12 | Sẵn sàng thao tác thêm nếu công cụ chỉ đúng dòng | Trung vị 5 phút (n = 9) | |

### B.2 Quy trình review AS-IS (6 bước)

| Bước | Nội dung nhóm đang ghi | Xác nhận |
|---|---|---|
| B01 | BA chốt User Story và tiêu chí chấp nhận trên Jira; Tech lead rà kỹ thuật trước sprint | |
| B02 | Tác giả mở PR trên GitLab theo template (link Jira, tóm tắt, checklist); chưa bắt buộc khai báo phần mã do AI sinh | |
| B03 | CI chạy lint và pytest/jest; reviewer mở song song Jira và diff để dò dòng mã theo tiêu chí. Điểm nghẽn: chờ 2–4 giờ khi tiêu chí không đồng bộ hoặc có mã AI | |
| B04 | Reviewer comment trên dòng mã hoặc hỏi qua Slack; tác giả sửa và push commit mới | |
| B05 | Reviewer xem lại diff mới rồi approve. Cần 1 approve, 2 approve với module core hoặc phân quyền | |
| B06 | Tech lead squash và merge vào develop/staging; QA kiểm thử hồi quy trên staging | |
| Ngoại lệ | Hotfix được merge trước, bổ sung test trong 24 giờ | |

### B.3 Biên bản phỏng vấn PV-01 (7 mục, I01–I07)

| Mục | Ý chính nhóm đang ghi | Xác nhận |
|---|---|---|
| I01 | Tiêu chí chốt trên Jira; khi đổi giữa sprint, tác giả thường quên cập nhật mô tả PR | |
| I02 | Template PR chưa có mục khai báo mức dùng AI | |
| I03 | Reviewer đọc tiêu chí trên Jira rồi tự đoán tệp, hàm trong diff; ít khi chạy thêm kịch bản ngoài unit test | |
| I04 | Điều kiện biên không rõ thường được hỏi qua Slack, làm mất ngữ cảnh trên PR | |
| I05 | Sau khi tác giả cập nhật, reviewer chỉ xem diff mới và CI rồi approve | |
| I06 | Ví dụ lỗi sau merge: PR #418 (ẩn danh PR-102) dùng AI sinh hàm kiểm tra quyền, bỏ sót vai trò Viewer ở API xuất tệp | |
| I07 | Công cụ hỗ trợ review chỉ được đọc repository ở chế độ cục bộ; không gửi mã nguồn hay dữ liệu khách hàng ra API mô hình bên ngoài | |

### B.4 Baseline GitLab (quy trình thường kỳ, 01/10 – 15/11/2026)

| Chỉ số | Nhóm đang ghi | Xác nhận |
|---|---|---|
| Mở PR → review đầu tiên | Trung vị 4,2 giờ [2,5; 7,8], n = 28 | |
| Mở PR → approve | Trung vị 18,5 giờ [9,0; 26,4], n = 27 (loại 2 hotfix, 2 chưa review, 1 chờ sửa) | |
| Cách tính | Doanh nghiệp tổng hợp từ log GitLab; nhóm chỉ có 4 PR mẫu (PR-101 – PR-104) để kiểm tra mốc thời gian | |

### B.5 Minh chứng EV-01 – EV-07

| Mã | Loại | Xác nhận được dùng (ẩn danh) |
|---|---|---|
| EV-01 | Ticket yêu cầu trên Jira | |
| EV-02 | PR mẫu trên GitLab | |
| EV-03 | Kết quả CI và giao diện đối chiếu | |
| EV-04 | Luồng thảo luận trên PR và Slack | |
| EV-05 | Bản ghi approve | |
| EV-06 | Bản ghi merge, QA staging, log Sentry | |
| EV-07 | Chính sách an toàn dữ liệu: cấm đưa mã nội bộ lên AI bên ngoài | |

## Phần C – Những chỗ đang lệch nhau, cần anh/chị chọn giá trị đúng

| # | Chỗ lệch | Phương án | Anh/chị chọn |
|---|---|---|---|
| C1 | S6 (dựa vào ticket Jira): phiếu từng người cho 9/10; sheet "Tong hop" và ghi chú của mục I01 ghi 8/10 | 9/10 / 8/10 / khác | |
| C2 | S5 (mức 26–50%): phiếu từng người cho 6/10; sheet "Tong hop" ghi 7/10 | 6/10 / 7/10 / khác | |
| C3 | Ngày R01 xác nhận quy trình: `process_steps` ghi 25/11, phiếu quy trình và danh mục EV ghi 26/11 | 25/11 / 26/11 | |
| C4 | Người phỏng vấn: hồ sơ ghi Phạm Văn Chí (Nhóm 3). Nếu doanh nghiệp tự phỏng vấn và ghi biên bản, xin ghi đúng vai trò | Nhóm 3 / BKplusSoft (vai trò: …) | |
| C5 | Ngày nhóm nhận dữ liệu: ghi chú nội bộ của nhóm ghi 10/12, tệp có trong kho của nhóm từ 08/12 | 08/12 / 10/12 / khác | |
| C7 | Ngày phỏng vấn PV-01: sheet "Phong van" ghi 24/11; phiếu quy trình nhắc "biên bản phỏng vấn ngày 25–26/11" | 24/11 / 25/11 / 26/11 | |
| C6 | Phỏng vấn mới có 2 vai trò (Tech lead, Reviewer); kế hoạch phỏng vấn yêu cầu thêm Tác giả PR | Bổ sung (xem E.3) / giữ 2 vai trò | |

Nhóm sẽ sửa tất cả tài liệu theo lựa chọn của anh/chị và ghi lại thay đổi.

## Phần D – Đồng ý phạm vi sử dụng

| # | Nội dung | Đồng ý / Không đồng ý / Điều kiện |
|---|---|---|
| D1 | Công bố các số liệu ở Phần B dưới dạng ẩn danh (R01, R02, mã PR ẩn danh) trong báo cáo, slide và bài báo ngắn của học phần | |
| D2 | Ghi tên "BKplusSoft" trong báo cáo và bài báo | |
| D3 | Nhóm đã dùng agent AI để rà soát 32 PR thử nghiệm (#1–#16 của `api-python-codebase` và `api-typescript-codebase`) và đã nộp 33 review dạng COMMENT lên GitHub ngày 08/12/2026. Không review nào approve, không PR nào được merge | |
| D4 | **Ngoại lệ với EV-07.** 32 PR trên do Codex sinh theo yêu cầu, không phải mã sản phẩm. Nhóm đã gửi diff của 12 PR trong số đó tới mô hình GLM 5.3 qua dịch vụ GreenNode (bên ngoài công ty) để chạy 48 phiên review bằng agent. Xin xác nhận việc này được phép với kho thử nghiệm | |
| D5 | Mã nguồn sản phẩm và dữ liệu khách hàng **không** được gửi ra ngoài. Mọi lần chạy trên mã thật sau này chỉ dùng chế độ cục bộ, trừ khi công ty cho phép bằng văn bản | |

## Phần E – Tùy chọn (giúp kết quả của nhóm thuyết phục hơn)

| # | Việc | Anh/chị có thể hỗ trợ? |
|---|---|---|
| E1 | Gửi tệp trích ẩn danh của 28 PR baseline: chỉ cần mã PR ẩn danh, thời điểm mở PR, review đầu tiên, approve và merge. Không cần mã nguồn | Có / Không |
| E2 | Gửi ảnh chụp hoặc bản trích ẩn danh cho EV-01 – EV-07 | Có / Không |
| E3 | Phỏng vấn thêm 1 tác giả PR trong khoảng 20 phút | Có / Không |
| E4 | Xem và góp ý ngưỡng đánh giá: (a) thời gian tìm tới dòng mã đúng giảm ít nhất 20%; (b) tỷ lệ phát hiện tiêu chí không đạt tăng ít nhất 0,15, độ chính xác không dưới 0,7; (c) tỷ lệ báo nhầm không quá 30% | Đồng ý / Đề xuất khác |
| E5 | Xem phân vai đề xuất: BA chốt tiêu chí và trả lời câu hỏi nghiệp vụ; tác giả PR khai báo phần mã AI và sửa; reviewer xác nhận và duyệt kiểm chứng; Tech lead quyết định merge; CodeTrust chỉ gợi ý, không tự chặn merge | Đồng ý / Đề xuất khác |
| E6 | Pilot với reviewer là người: 2–4 reviewer, 6–12 PR thật, mỗi PR review một lần không dùng CodeTrust và một lần có CodeTrust, ghi thời gian và kết luận. Chạy hoàn toàn cục bộ, mã không rời máy công ty. Mỗi reviewer khoảng 2–3 giờ | Có / Không / Cần trao đổi |

## Phần F – Mẫu email trả lời

> **Tiêu đề:** [BKplusSoft] Xác nhận dữ liệu tiểu luận IT5440 – Nhóm 03 TT6 CodeTrust
>
> Gửi Nhóm 03,
>
> Tôi là [vai trò] tại BKplusSoft, đầu mối quy trình REPO-CORE-01 (bí danh R01 trong hồ sơ).
>
> **A. Nguồn gốc dữ liệu:** [điền bảng hoặc trả lời theo từng dòng]
>
> **B. Số liệu:** Tôi xác nhận các mục ở Phần B là đúng, trừ các mục sau: [mã mục – sửa thành …].
>
> **C. Chỗ lệch:** C1: …; C2: …; C3: …; C4: …; C5: …; C6: …; C7: …
>
> **D. Phạm vi sử dụng:** D1: …; D2: …; D3: …; D4: …; D5: …
>
> **E. Tùy chọn:** [các mục có thể hỗ trợ, nếu có]
>
> Trân trọng,
> [Họ tên hoặc bí danh R01], [chức vụ], BKplusSoft

Nếu tiện, anh/chị có thể trả lời ngay trong tệp này: điền các cột "Xác nhận" rồi gửi lại kèm email.

## Sau khi nhận phản hồi, nhóm sẽ

1. Lưu email (đã che thông tin cá nhân nếu anh/chị yêu cầu) và ghi nguồn gốc dữ liệu vào `docs/asis_data/provenance.md`.
2. Sửa các số và ngày theo Phần B, C trong báo cáo, slide, bài báo ngắn và các tệp CSV, rồi gửi lại anh/chị bản đã sửa để kiểm tra.
3. Bỏ hoặc ghi "chưa được xác nhận" cho mọi mục anh/chị không xác nhận hoặc không đồng ý công bố.
4. Nếu anh/chị đồng ý E6, gửi giao thức pilot người (`docs/bkplussoft_human_protocol.md`) để anh/chị duyệt trước khi bắt đầu.
