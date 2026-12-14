# Giao thức pilot reviewer người tại BKplusSoft

**Trạng thái:** Nhóm khóa ngày 14/12/2026 trong [`preregistration_2026-12-14.md`](preregistration_2026-12-14.md); chờ BKplusSoft xác nhận trước khi thu dữ liệu. Chưa có kết quả reviewer người. Điều phối: Phạm Văn Chí. Người giữ oracle: Nguyễn Minh Phương hoặc người được phân công khi khóa giao thức.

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

## Chấm ngoại tuyến sau khi khóa dữ liệu

Dùng [các mẫu CSV trống](pilot_templates/) trong vùng lưu trữ nội bộ được duyệt. Lưu oracle riêng với quyền đọc dành cho người chấm. Không ghi dữ liệu doanh nghiệp vào kho mã. Từ thư mục gốc, thay tên tệp bên dưới bằng đường dẫn nội bộ tương ứng.

```bash
python3 reports/prepare_human_pilot.py prs.csv R01 R02 R03 R04 > schedule.csv
shasum -a 256 docs/analysis_plan.md docs/bkplussoft_human_protocol.md prs.csv criteria.csv schedule.csv oracle.csv > lock.sha256
# Sau khi hoàn tất và khóa riêng sessions.csv
shasum -a 256 -c lock.sha256 && python3 reports/score_human_pilot.py schedule.csv sessions.csv oracle.csv criteria.csv > results.json
```

- Điều phối viên điền `prs.csv` cho 12 PR. Lưu danh sách tiêu chí ở `criteria.csv`, ghi nguồn ticket vào requirement_source và nhóm nghiệp vụ hoặc họ lỗi vào assignment_group trước khi chạy. Trước khi khóa, đối chiếu thủ công toàn bộ bộ ba PR, head SHA, tiêu chí với oracle. Ghi người duyệt, ngày giờ và phiên bản phần mềm cùng bản khóa. Mã băm kiểm tra thay đổi tệp, không chứng thực người phê duyệt.
- Mỗi phiên có một dòng trong `sessions.csv` cho từng tiêu chí. Sao chép mã phiên, PR, SHA, reviewer, chế độ và thứ tự từ lịch. Dùng `complete`, `timeout`, `tool_error` hoặc `absent` nhất quán cho cả phiên. Khi vắng vẫn giữ các dòng và ghi nguyên nhân ở notes.
- RQ1 dùng vị trí gửi đầu tiên, kể cả khi sai. Ghi đường dẫn tương đối, dòng bắt đầu từ 1 và số giây từ lúc mở diff (0–900). Oracle ghi một đường dẫn và danh sách dòng, ví dụ trường CSV `"12,14,15"`. Để cả đường dẫn và dòng của reviewer trống nếu không định vị được. Mỗi tỷ lệ tính theo cặp phiên–tiêu chí. Thời gian giảm 0,20 tương ứng giảm 20%. Bản phân tích nhạy cảm gán 900 giây cho ca sai, hết giờ hoặc lỗi công cụ.
- RQ2 dùng nhãn oracle `met`, `unmet`, `pending`. Loại pending khỏi phép chấm. Quyết định cuối là `met`, `unmet` hoặc `abstain`. Hết giờ tính abstain, bỏ sót ca unmet tính FN. Lỗi công cụ loại khỏi kết quả chính. JSON null nghĩa là không tính được.
- RQ3 chỉ dùng hợp đồng đã duyệt. Ghi trạng thái thực của verifier và hai quyết định. Để trống hai quyết định ở A. Chỉ tính cặp có quyết định xác định trước và sau ở B khi trạng thái là `counterexample`, `confirmed_all_paths` hoặc `no_counterexample_found`. Quyết định sau phải trùng verdict. Với từng tiêu chí, cố định phiên B đầu tiên theo order rồi reviewer_id từ lịch. Nếu phiên này thiếu dữ liệu, không thay bằng phiên sau. Báo riêng mọi lượt và kết quả đã loại trùng. Đạt cỡ mẫu 10 chưa đồng nghĩa đạt giả thuyết.
- Script báo trung vị mức giảm thời gian khi bỏ từng reviewer và recall gộp từng nhánh khi bỏ từng nhóm. Người chấm bổ sung phân tích bỏ từng PR và kiểm tra phê duyệt. Chỉ chia sẻ số liệu tổng hợp được duyệt.
