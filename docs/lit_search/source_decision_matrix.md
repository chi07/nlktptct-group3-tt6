# Ma trận nguồn → quyết định triển khai → chỉ số tại BKplusSoft

Mỗi hàng nối một nguồn ảnh hưởng thiết kế với quyết định đã áp dụng trong
CodeTrust và chỉ số doanh nghiệp dùng để đánh giá quyết định đó. Nguồn và vai
trò trong `included.csv`; mã và số liệu trong repo.

| Nguồn | Quyết định triển khai | Chỉ số đo tại BKplusSoft |
|---|---|---|
| VLP (arXiv:2607.02333) §IV-C | Neo tiêu chí chấp nhận vào mệnh đề hành vi gắn tệp/dòng/SHA (`server.py` `analyze`, `snapshot.py`) | Tỷ lệ mệnh đề định vị đúng theo head SHA: precision/recall trên PR100 (36,4%/50,0%) và trên 32 PR pilot |
| VLP §IV-D | Reviewer duyệt hợp đồng trước khi chạy CrossHair; trạng thái kiểm chứng tách lỗi môi trường/timeout (`verifier.py`, `run_checks`) | Tỷ lệ kiểm tra cho phản ví dụ/đã duyệt/lỗi môi trường; `acceptance-log-*` |
| VLP §V (vòng sửa) | Sửa qua phiên con gắn snapshot mới, kiểm tra lại trên cùng hợp đồng (`repair/propose`, `repair/apply`) | Tỷ lệ phiên con vượt kiểm tra lại sau sửa |
| Tool-Guided Repair (arXiv:2607.21641) | Tín hiệu công cụ (counterexample, lỗi API) là đầu vào đề xuất sửa thay vì để LLM tự sửa | Tỷ lệ đề xuất sửa được chấp nhận khi có counterexample |
| HyTri (3832783.3837467) | Định vị theo vùng thay đổi (diff) trước, lan sang ngữ cảnh sau — phù hợp review PR | Số liên kết ứng viên và precision trace trên vùng diff |
| SGCR (sgcr) | Nhận xét review phải neo vào đặc tả/tiêu chí, không nhận xét chung | Tỷ lệ review COMMENT trích tiêu chí + vị trí oracle (33 review trong `decision-log.csv`) |
| SpecPylot (specpylot) | Hợp đồng Python làm vật kiểm chứng trung gian | Độ phủ hợp đồng viết được trên tiêu chí pilot (4/16) |
| AgenticSymEx (agenticsymex) | Agent có thể tự viết hợp đồng CrossHair — bước tiếp theo của CodeTrust | Tỷ lệ hợp đồng sinh tự động hợp lệ khi triển khai |
| MUBench/MUDetect (mubench, mudetect) | Kiểm tra API theo phiên bản qua KB thay vì dấu hiệu tĩnh chung | Recall held-out API: 308/568, precision nhãn lỗi 100% |
| ClarifyGPT/clarifyseek | Tiêu chí mơ hồ cần làm rõ trước khi neo | Tỷ lệ tiêu chí cần phiên hỏi lại (ghi nhận trong pilot) |
| CodeAgent/linkshare | Review nhiều vai trò và nhu cầu thông tin của reviewer khác nhau | Thiết kế A/B/C* và panel R1–R4; đồng thuận cặp reviewer |
| DevExp (devexp) | Chỉ số trải nghiệm lập trình viên bên cạnh chỉ số kỹ thuật | Phiếu khảo sát S1–S12 trong `docs/asis_survey.md` (chờ dữ liệu) |

## Ghi chú phạm vi

- "Chỉ số đo" là chỉ số nhóm đặt trước để đánh giá quyết định; một số chỉ đo
  được trong phạm vi pilot (mẫu PR Codex), chưa phải quy trình thường kỳ.
- Hai nguồn ảnh hưởng trực tiếp nhất là VLP (khung ba bước) và SGCR
  (neo nhận xét vào đặc tả); phần còn lại chỉnh từng quyết định cụ thể.
