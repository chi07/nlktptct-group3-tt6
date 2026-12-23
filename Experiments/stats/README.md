# Phạm vi sử dụng số liệu

Các tệp `human_pilot.py`, `human_pilot.json` và `pr_sensitivity.py` phân tích kịch bản RV chưa xác thực. JSON lịch sử dùng cách chọn phiên theo giờ của script đi kèm. Không dùng các tệp này làm bằng chứng về người hoặc về việc đạt ngưỡng RQ3.

Xem [giải trình, tr.2](../../docs/Giai_trinh_TT6.pdf) và [kết quả đối chiếu](../scenario_audit.json). Trên máy có quyền đọc CSV, chạy `python3 Experiments/replay_scenario.py --check` từ gốc. Panel AI được lưu riêng trong [agent_panel](../agent_panel/).
