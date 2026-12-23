# Phân luồng rà soát tại B03 trên hồ sơ BKplusSoft đã lưu

Phân tích hậu nghiệm trên kho thử nghiệm để quyết định công cụ có thể hỗ trợ phần nào của quy trình B03–B05. Chạy từ thư mục gốc bằng dữ liệu lưu.

~~~sh
python3 Experiments/industrial_replay/analyze.py --check
~~~

Script ghép theo mã PR và head SHA, lấy kết luận của agent để phân luồng, sau đó đối chiếu oracle đã khóa. Mỗi PR đại diện cho một tiêu chí. Nhánh **kiểm ngay dòng gợi ý** yêu cầu reviewer đối chiếu ticket và diff. Nhánh **xem đầy đủ** giữ quy trình review thông thường và yêu cầu bổ sung bằng chứng khi thiếu. Kết quả là phân luồng giả định. Nhật ký quyết định và 33 COMMENT thuộc đợt bàn giao lịch sử, chưa có phép đo hai nhánh với reviewer người.

| Nguồn và quy tắc | Kiểm ngay dòng gợi ý | Xem đầy đủ | Oracle đạt / không đạt / còn mở trong nhánh gợi ý |
|---|---:|---:|---:|
| 32 PR · Xem đầy đủ tất cả | 0 | 32 | 0 / 0 / 0 |
| 32 PR · Agent-A báo đạt | 5 | 27 | 3 / 0 / 2 |
| 32 PR · Agent-B báo đạt | 3 | 29 | 3 / 0 / 0 |
| 32 PR · Agent-C* báo đạt | 7 | 25 | 7 / 0 / 0 |
| 32 PR · Cả A/B/C* báo đạt | 3 | 29 | 3 / 0 / 0 |
| Panel AI 12 PR · Cả bốn phiên báo đạt | 4 | 8 | 2 / 2 / 0 |

B và đồng thuận A/B/C* đưa cùng P04, P07, T07 vào nhánh gợi ý. Bản replay cho thấy việc thêm hai cấu hình vào B đã tạo cùng đầu ra phân luồng trên 32 PR này. Panel AI chọn 12 PR từ chính mẫu 32, gồm cả bốn ca không đạt thuộc cùng họ. Kiểm tra độ nhạy bằng quy tắc đồng thuận trên đầu ra panel giữ hai ca không đạt ở nhánh xem đầy đủ và đưa hai ca khác vào nhánh gợi ý. Tỷ lệ **2/4** mô tả mẫu đã chọn và oracle của pilot. Tính nhất trí của agent vì vậy chưa đủ làm điều kiện bỏ kiểm tra hoặc phê duyệt.

## Điều kiện về chi phí

Đặt F là thời gian thao tác xem đầy đủ một tiêu chí, S là thời gian kiểm nhanh dòng gợi ý và O là phần việc thêm trên mỗi tiêu chí, quy đổi cùng đơn vị. Giả sử chi phí đồng đều trong từng nhánh và toàn bộ N tiêu chí đều phải qua bước hỗ trợ. Với K tiêu chí sang nhánh gợi ý, chi phí baseline là NF. Chi phí có hỗ trợ là NO + (N − K)F + KS. Hòa vốn khi O = (K/N)(F − S).

Với đồng thuận A/B/C* có K/N = 3/32. Ngay cả giả sử S bằng 0, phần việc thêm chỉ được tối đa 9,375% của F để hòa vốn. Nếu S bằng nửa F, ngưỡng còn 4,6875% của F. Đây là phân tích độ nhạy với giả định chi phí, chưa phải số đo tiết kiệm. Trung vị 4,60 giây phân tích và 50,8 ms đối chiếu vị trí là thời gian máy. Hai trung vị QA GitLab có cả thời gian chờ. Các số này không ước lượng được F, S hoặc O.

## Cách áp dụng trong giới hạn hồ sơ

- **B03.** Chạy AST và kiểm tra tại chỗ trên SHA được duyệt. Reviewer giữ tìm kiếm diff và dùng mệnh đề như gợi ý. Người duyệt đối chiếu tiêu chí gốc và dòng mã trước khi ghi đủ bằng chứng. Trường thiếu bằng chứng, timeout, lỗi môi trường hoặc ngôn ngữ chưa hỗ trợ chuyển sang xem thủ công.
- **B04.** Khi head đổi, gắn trạng thái cũ với SHA trước và đối chiếu lại trên SHA mới. Nếu dùng hợp đồng, ghi phạm vi và trạng thái bộ kiểm chứng cùng kết luận.
- **B05.** Reviewer giữ quyết định phê duyệt theo quy trình GitLab. Các kết luận agent lưu trong phép phân tích này dùng để đánh giá phương án phân luồng trên kho thử.

Nếu áp dụng lại trong môi trường được duyệt, bản ghi tối thiểu gồm mã tiêu chí ẩn danh, head SHA, nhánh xem, thời lượng thao tác, thời lượng chờ, trạng thái kiểm chứng và quyết định reviewer. Trong bản nộp hiện tại, hiệu quả đo bằng người và chi phí thực tế giữ NA. Kết quả khả thi dựa trên ca dùng thử có hỗ trợ, khả năng tái lập bằng chứng và giới hạn của từng quy tắc đã kiểm tra.

Nguồn chính gồm [đầu ra A/B/C* và oracle](../../Industrial_Evaluation/codetrust-ai-comparison/), [panel 48 phiên](../agent_panel/), [log bàn giao](../../Industrial_Evaluation/operation-evidence/) và [biên bản 23/12](../../Industrial_Evaluation/Confirmation/BienBan.pdf), tr. 1–2.
