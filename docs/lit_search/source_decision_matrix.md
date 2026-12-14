# Ma trận nguồn → quyết định triển khai → chỉ số tại BKplusSoft

Bảng nối từng nguồn ảnh hưởng thiết kế với quyết định áp dụng trong CodeTrust,
chỉ số đánh giá, trạng thái thực hiện (đã đo hoặc dự kiến), mẫu số và điều kiện áp dụng.

| Nguồn | Quyết định triển khai | Chỉ số doanh nghiệp | Trạng thái | Mẫu số | Hạn chế chuyển giao và điều kiện áp dụng |
|---|---|---|---|---|---|
| **VLP** (§IV-C) | Neo tiêu chí chấp nhận vào mệnh đề AST gắn file/line/SHA (`server.py`, `snapshot.py`) | Precision & recall định vị mệnh đề theo head SHA | **Đã đo** (PR100 & Pilot) | PR100: 220 dự đoán / 160 chuẩn; Pilot: 28 tiêu chí chấm được | Chỉ đo được trên mã đơn lẻ và diff hẹp; chưa đo trên PR đa repo hoặc PR đổi kiến trúc lớn |
| **VLP** (§IV-D) | Reviewer duyệt hợp đồng trước khi chạy CrossHair; tách riêng lỗi môi trường/timeout (`verifier.py`) | Tỷ lệ kiểm tra cho phản ví dụ / đã duyệt / lỗi môi trường / timeout | **Đã đo** (PR100 & Pilot P11/P12) | PR100: 20 ca; Pilot: 4 ca Python hình thức hóa | Cần stub CSDL cho ứng dụng web; TypeScript chưa hỗ trợ trong CrossHair 0.0.113 |
| **VLP** (§V) | Sửa qua phiên con gắn snapshot SHA mới, kiểm tra lại trên cùng hợp đồng (`repair.py`, `server.py`) | Tỷ lệ phiên con vượt qua kiểm tra lại sau sửa | **Đã đo** (Mẫu `clamp.py`) | 1 luồng mẫu với đề xuất cố định. Bản sửa đạt hai hậu điều kiện khi hi ≥ 0. Bỏ điều kiện này tạo phản ví dụ hi = −1 | Phụ thuộc năng lực LLM sinh mã sửa; cần reviewer xác nhận lại mệnh đề ở phiên con |
| **Tool-Guided Repair** | Tín hiệu công cụ (counterexample, traceback) làm đầu vào sửa thay vì để LLM tự đoán | Tỷ lệ đề xuất sửa hợp lệ khi có phản ví dụ | **Dự kiến** (Pha pilot người) | Mẫu dự kiến: 48 phiên A/B | Cần môi trường thực thi an toàn (sandbox/container) để tránh rò rỉ mã và chạy mã độc hại |
| **HyTri** | Ưu tiên định vị trong vùng diff trước, chỉ mở rộng sang helper/ngữ cảnh khi thiếu | Tỷ lệ định vị đúng trong diff vs. số lần phải mở rộng ra helper ngoài diff | **Đã đo một phần** (Pilot B thêm P09/T09) | 32 PR pilot (15/28 A lên 17/28 B) | Khi tiêu chí phụ thuộc middleware/DB schema ngoài diff (như lỗi superuser P11), định vị trong diff bị mù |
| **SGCR** | Nhận xét review phải neo trực tiếp vào tiêu chí và vị trí bằng chứng | Tỷ lệ review trích dẫn tiêu chí + vị trí oracle | **Đã đo** (GitHub) | 33 review COMMENT trên 32 PR (decision-log.csv) | Tài khoản đo là tác giả PR nên GitHub hạn chế quyền APPROVE/REQUEST_CHANGES, phải nộp COMMENT |
| **SpecPylot** | Hợp đồng Python làm vật trung gian kiểm chứng | Độ phủ tiêu chí hình thức hóa được thành hợp đồng | **Đã đo** (Pilot Python) | 4 / 16 tiêu chí Python | 12 tiêu chí còn lại phụ thuộc CSDL/migration/session, cần kiểm thử tích hợp thay vì hợp đồng hàm |
| **AgenticSymEx** | Hướng nghiên cứu agent tự sinh hợp đồng và mô hình hóa ORM/DB | Tỷ lệ hợp đồng sinh tự động hợp lệ | **Dự kiến** (Hướng phát triển) | Mẫu dự kiến: 16 PR Python | Cần thư viện mô hình hóa ký hiệu cho ORM (SQLAlchemy/Tortoise) trong môi trường Python |
| **MUBench / MUDetect** | Kiểm tra cách dùng API theo phiên bản qua KB thay vì rule tĩnh chung | Recall held-out API và precision nhãn lỗi | **Đã đo** (Held-out API) | 740 cặp (185 đột biến × 4 phiên bản, 568 cặp lỗi) | KB hiện có 186 mục chuẩn hóa; chưa bao quát thư viện bên thứ ba (FastAPI, Pydantic) |
| **ClarifyGPT / clarifyseek** | Phát hiện tiêu chí mơ hồ cần làm rõ trước khi rà soát | Tỷ lệ tiêu chí cần phiên hỏi lại (S09 / pilot) | **Đã đo** (Khảo sát S09) | Khảo sát: n=10 (trung vị 4 lần/người/4 tuần) | Dữ liệu tự báo cáo; cần log sự kiện thời gian thực giữa Slack và GitLab để đo thời gian chờ thật |
| **CodeAgent / linkshare** | Rà soát đa vai trò và chia sẻ liên kết ngữ cảnh giữa các bên | Mức độ đồng thuận cặp reviewer (pair agreement) | **Đã đo** (Panel agent) | 48 phiên (R1–R2: 7/12; R3–R4: 12/12) | Panel agent dùng chung mô hình GLM 5.3 nên khác biệt phản ánh persona; cần đo lại với reviewer người |
| **DevExp** | Đánh giá trải nghiệm lập trình viên và chi phí thao tác của công cụ | Thời gian thao tác chủ động (S04) và thời gian sẵn sàng thêm (S12) | **Đã đo** (Khảo sát BKplusSoft) | Khảo sát: n=9 (S04 trung vị 22 phút; S12 trung vị 5 phút) | Thao tác thêm 5 phút là ngưỡng trên mà nhân sự kỹ thuật chấp nhận để đổi lấy bằng chứng tin cậy |

## Ghi chú đối soát

- Cột **Trạng thái**: phân biệt rõ ràng giữa chỉ số **Đã đo** trong các artifact hiện có (PR100, S06, Benchmark LLM, Pilot BKplusSoft, Khảo sát AS-IS) và chỉ số **Dự kiến** cho pha thử nghiệm mở rộng với người thật.
- Các điều kiện áp dụng và giới hạn chuyển giao được đối chiếu trực tiếp với phản hồi quy trình tại BKplusSoft (`02_Mau_quy_trinh_hien_tai_da_dien.docx`).
