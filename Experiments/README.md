# Thực nghiệm và tái lập

- [Panel agent trên PR100 và PR-hard](raw_results/agents-review/README.md)

- [Quy trình chạy lại và đối chiếu bảng](../REPRODUCE.md)
- [PR100, manifest, dữ liệu, oracle và baseline](pr100/README.md)
- [S03x, phản hồi lưu và cấu hình](s03x/README.md)
- [API dev và held-out](s06_results.md)
- [Giao thức, đối chứng và ngưỡng pilot người](../docs/preregistration_2026-12-14.md)
- [Script thống kê](stats/)
- [Bảng và hình cho các bản PDF](../Paper/LaTeX/)
- [Log nghiệm thu công cụ](acceptance/README.md)

## Rà soát độc lập

Từ thư mục gốc chạy `python3 Experiments/independent_labels.py prepare /tmp/phieu-moi` với thư mục đích chưa tồn tại. Lệnh chỉ đọc bundle, yêu cầu và metadata đầu vào. Không đọc oracle hoặc gọi mô hình. Điều phối viên cấp từng phần cho hai người riêng biệt. Không phát thư mục báo cáo, nhãn cũ hoặc kết quả của người kia. Chỉ cho người có quyền xem nội dung BKplusSoft. Không nhận mã nội bộ qua email.

- **titles.csv** gồm 30 tiêu đề. Ghi include hoặc exclude theo tiêu chí ở Reference/Literature_Review/README.md (mục tiêu chí giữ và lý do loại). Ghi lý do. Khóa phiếu trước khi đối chiếu các lượt agent.
- **trace.csv** gồm 30 cặp yêu cầu–dòng, ba PR cho mỗi vị trí tác vụ. Mở tệp txt cùng mã và đọc toàn bộ ngữ cảnh. Chọn yes khi chính dòng này thực hiện hoặc trực tiếp vi phạm hành vi yêu cầu, no khi chỉ là dòng lân cận, khai báo hoặc bước không liên quan. Không dùng mẫu này để ước lượng recall toàn tập.
- **bk.csv** gồm 32 tiêu chí và SHA. Đọc mã tại đúng head trong môi trường được phép. Ghi met, unmet hoặc pending nếu thiếu căn cứ. Ghi đường dẫn, dòng và lý do. Không suy ra nhãn từ tên PR. Nếu viết hợp đồng mù, cấp riêng các tiêu chí Python và mã tại SHA cho người chưa xem oracle hoặc báo cáo. Lưu mã băm hợp đồng và thời điểm trước khi mở nhãn.
- Điền reviewer bằng một bí danh riêng, decision bằng nhãn trên, reason và date. Giữ nguyên cột gốc. Chấm trước khi thảo luận bằng `python3 Experiments/independent_labels.py trace A/trace.csv B/trace.csv`. Thay trace bằng titles hoặc bk cho hai bộ còn lại. Thứ tự dòng có thể khác. Kết quả gồm tỷ lệ đếm đồng thuận, phân bố nhãn, Cohen’s κ chưa phân xử và mã bất đồng. pending là một nhãn riêng. κ null khi kỳ vọng đồng thuận bằng 1. Bí danh không chứng thực danh tính, cần đối chiếu với nhật ký nội bộ.

## Phạm vi sử dụng số liệu kịch bản

Các tệp `human_pilot.py`, `human_pilot.json` và `pr_sensitivity.py` phân tích kịch bản RV chưa xác thực. JSON lịch sử dùng cách chọn phiên theo giờ của script đi kèm. Không dùng các tệp này làm bằng chứng về người hoặc về việc đạt ngưỡng RQ3.

Xem [giải trình, tr.2](../docs/Giai_trinh_TT6.pdf) và [kết quả đối chiếu](scenario_audit.json). Trên máy có quyền đọc CSV, chạy `python3 Experiments/replay_scenario.py --check` từ gốc. Panel AI được lưu riêng trong [agent_panel](agent_panel/).
