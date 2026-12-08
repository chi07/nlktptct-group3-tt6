# Giao thức pilot reviewer người tại BKplusSoft

**Trạng thái:** Dự thảo để BKplusSoft xác nhận trước khi thu dữ liệu. Chưa có kết quả reviewer người. Điều phối: Phạm Văn Chí. Người giữ oracle: Nguyễn Minh Phương hoặc người được phân công khi khóa giao thức.

## Cổng 1 — Xác nhận và khảo sát hiện trạng

Ghi ngày, vai trò, bí danh kho, cửa sổ quan sát, phạm vi mã được dùng, quyền truy cập, thời hạn lưu, cách xin đồng ý và đầu mối rút lui trong [phiếu pilot](bkplussoft_pilot_template.md). Xin giảng viên hoặc lớp bản hướng dẫn học phần chính thức. Lưu dấu xác nhận doanh nghiệp cùng hồ sơ nội bộ.

Phỏng vấn đại diện tác giả PR, reviewer và người phụ trách quy trình. Ghi câu trả lời theo vai trò, dẫn một bằng chứng đã được duyệt và gửi người cung cấp xác nhận phần tóm tắt.

| Câu hỏi | Đối chiếu với |
|---|---|
| Tiêu chí chấp nhận đến từ đâu và được chốt khi nào? | Ticket, mô tả PR, checklist hoặc ví dụ đã ẩn danh |
| Reviewer dùng công cụ nào, kiểm phần nào, ai quyết định merge? | Luồng review, log CI và quy tắc phê duyệt |
| Khi diff chưa đủ bằng chứng, reviewer tìm ở đâu hoặc hỏi ai? | Một lượt review thành công và một lượt phải bổ sung ngữ cảnh |
| Điểm nào lặp lại, mất thời gian hoặc để lọt thiếu sót? | Sự kiện review, số vòng hoặc case được người phụ trách xác nhận |

Vẽ luồng thực tế và đánh dấu nơi dự kiến dùng CodeTrust. Ghi mẫu số, cửa sổ và nguồn cho số PR, quy mô diff, số vòng và thời gian từ mở đến approve nếu có. Dùng đồng hồ trong phiên để đo thời gian review chủ động. Đánh dấu NA cùng lý do khi thiếu dữ liệu.

## Cổng 2 — Khóa thiết kế trước lượt chính thức

- A dùng công cụ và thông tin review hiện hành. B dùng cùng dữ liệu, quyền tra cứu và công cụ, có thêm CodeTrust cục bộ. C là phép thăm dò riêng nếu chưa đạt ngưỡng ổn định do nhóm chốt trước. Ghi phiên bản công cụ và thời lượng tối đa.
- Bắt đầu bằng lượt diễn tập trên PR ngoài mẫu chính. Chốt số reviewer, số PR, mẫu số tối thiểu, quy tắc dừng và thứ tự phân công theo lịch được duyệt. Cân bằng A/B theo reviewer, ngôn ngữ và độ khó. Mỗi người xem mỗi PR một lần. Nếu có đủ reviewer, mỗi PR xuất hiện ở cả A và B với người khác nhau.
- Chọn PR theo tiêu chí có thể tái lập, ưu tiên tiêu chí có nguồn gốc từ ticket. Ghi SHA, phạm vi, nguồn tiêu chí, mức độ khó và nhóm nghiệp vụ. Nếu dùng ca tổng hợp để bổ sung thiếu lỗi, báo phân tầng riêng.
- Hai người chấm độc lập trên mã tại head, với ca thử khi có thể. Lưu đồng thuận trước phân xử. Người phân xử ghi nguồn cho từng nhãn khóa. Chỉ bộ chấm đọc oracle sau khi đã khóa kết quả phiên. Reviewer, công cụ và mô hình không nhận oracle.
- Ghi riêng tiêu chí đạt, không đạt, thiếu bằng chứng và phiên không khả dụng. Chốt trước ngưỡng ý nghĩa thực tế với doanh nghiệp và cách tính các phiên hết giờ, lỗi hoặc rút lui. Mọi thay đổi sau khi khóa phải có ngày và được báo là sai lệch giao thức.

| RQ | Giả thuyết và phép đo |
|---|---|
| RQ1 | B giảm thời gian tới bằng chứng đúng và duy trì tỷ lệ định vị đúng. Bắt đầu khi reviewer mở nhiệm vụ, kết thúc khi nộp vị trí đầu tiên khớp oracle. Báo tỷ lệ định vị đúng trên mọi phiên đủ điều kiện, thời gian trên các lượt định vị đúng và số lượt không định vị được. |
| RQ2 | B tăng khả năng phát hiện tiêu chí không đạt với mức báo nhầm chấp nhận được. Tính TP/FP/FN theo tiêu chí, kèm số abstain và phiên không khả dụng. Báo riêng xác nhận tiêu chí đạt. Ghi thời gian đến lúc nộp quyết định cuối và các lần xin thêm ngữ cảnh. |
| RQ3 | Với tiêu chí có hợp đồng đã duyệt, verifier thêm được bằng chứng so với quyết định trước khi chạy. Ghi cặp quyết định trước/sau, TP/FP tăng thêm, số hợp đồng duyệt được trên tổng tiêu chí, thời gian, timeout, unsupported và lỗi. Tách thời gian máy khỏi thời gian người. |

## Cổng 3 — Bàn giao và phân tích

Sao chép các dòng tiêu đề sau vào khu vực lưu dữ liệu đã được duyệt. Dữ liệu danh tính và oracle lưu riêng, giới hạn quyền truy cập. Mỗi tiêu chí trong một phiên có một dòng. Thời gian review của cả phiên chỉ tính một lần theo session_id.

```csv
session_id,pr_id,head_sha,criterion_id,reviewer_id,mode,order,session_status,locate_seconds,review_seconds,verdict,evidence_path,evidence_line,context_requests,verifier_status,verifier_seconds,decision_before_check,decision_after_check,notes
```

```csv
pr_id,base_sha,head_sha,criterion_id,requirement_source,language,difficulty,assignment_group
```

```csv
pr_id,head_sha,criterion_id,labeler_1,labeler_2,adjudicated_label,evidence_path,evidence_lines,verification_basis,locked_at
```

Công bố sơ đồ số phiên phân công, bắt đầu, hoàn tất và chấm được. Báo số lượng, mẫu số, trung vị và độ phân tán. So sánh theo reviewer và PR. Chỉ báo khoảng tin cậy khi số cụm đủ để diễn giải, nếu ít cụm thì trình bày độ nhạy khi bỏ từng cụm và coi kết quả là thăm dò. Ghi các trường NA và lý do. Soạn bản thảo theo thứ tự Bối cảnh, Giao thức, Kết quả RQ1–RQ3, Giới hạn, Phụ lục tái lập.
