# CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
**Độc lập – Tự do – Hạnh phúc**

---

# GIẤY XÁC NHẬN VÀ ĐÁNH GIÁ TRIỂN KHAI THỰC TẾ
### Đề tài: CodeTrust – Rà soát Pull Request bằng tài liệu diễn giải, truy vết yêu cầu và kiểm chứng thuộc tính
**Học phần:** Nguyên lý và kỹ thuật phân tích chương trình (IT5440) – Đại học Bách khoa Hà Nội  
**Đơn vị phối hợp thực hiện:** Công ty Cổ phần Phần mềm BKplusSoft (BKplusSoft Inc.)  
**Bộ phận phối hợp:** Nhóm Phát triển Nền tảng (`REPO-CORE-01`)  
**Nhóm học viên thực hiện (Nhóm 03):**
- **Phạm Văn Chí (Trưởng nhóm)** – MSHV: 20252776M
- Trần Duy Mẫn – MSHV: 20252638M
- Nguyễn Minh Phương – MSHV: 20252637M
- Nguyễn Nhật Minh – MSHV: 20252093M
- Lê Tuấn Đạt – MSHV: 20252796M
- Bùi Tú Hoàng – MSHV: 20252084M
- Lê Xuân Lợi – MSHV: 20252781M

---

## I. XÁC NHẬN BỐI CẢNH VÀ QUY TRÌNH HIỆN TRẠNG (AS-IS)

BKplusSoft xác nhận nhóm học viên đã phối hợp với Đội ngũ Kỹ thuật và Nền tảng (Bộ phận REPO-CORE-01) để tiến hành khảo sát và thu thập dữ liệu hiện trạng quy trình rà soát mã nguồn (Pull Request Review) trong giai đoạn từ tháng 10/2026 đến tháng 12/2026:

1. **Khảo sát định lượng:**
   - Đã phát phiếu khảo sát (S01–S12) tới 12 nhân sự; thu về 10 phiếu hợp lệ (4 Lập trình viên, 3 Reviewer, 2 Tech lead, 1 BA).
   - Xác nhận thời gian thao tác rà soát chủ động trung vị là 22 phút/PR (cỡ 20–50 dòng); 90% PR có sự hỗ trợ của các công cụ AI; 90% tiêu chí chấp nhận (Acceptance Criteria - AC) được quản lý qua hệ thống Jira; 70% nhân sự chịu ràng buộc bởi chính sách bảo mật nội bộ cấm/hạn chế gửi mã nguồn ra ngoài các dịch vụ AI công cộng.
2. **Biên bản phỏng vấn kỹ thuật (PV-01):**
   - Đã thực hiện buổi phỏng vấn bán cấu trúc (I01–I07) vào ngày 24/11/2026 với sự tham gia của Tech lead R01 và Reviewer R02.
   - Xác nhận điểm nghẽn chính nằm ở khâu đối chiếu thủ công giữa tiêu chí trên Jira và mã nguồn thay đổi trên GitLab, gây độ trễ trung bình 2–4 giờ chờ phản hồi ngữ cảnh.
3. **Quy trình AS-IS 6 bước (Được phê duyệt ngày 26/11/2026):**
   - Xác nhận quy trình 6 bước gồm: B01 (Chốt AC Jira) $\to$ B02 (Mở PR GitLab) $\to$ B03 (CI/Diff đối chiếu) $\to$ B04 (Sửa mã / nhánh lặp) $\to$ B05 (Approve) $\to$ B06 (Squash & Merge Staging).
   - Xác nhận hai số liệu tổng hợp do bộ phận kỹ thuật cung cấp từ GitLab nội bộ (chưa kèm nhật ký sự kiện từng PR): Thời gian mở PR đến review đầu trung vị 4,2 giờ (trên 28 PR); thời gian mở PR đến approve trung vị 18,5 giờ (trên 27 PR).
   - Xác nhận tính hợp thức và cho phép sử dụng 07 mã minh chứng kỹ thuật đã ẩn danh (EV-01 đến EV-07).

---

## II. XÁC NHẬN THỬ NGHIỆM CÔNG CỤ CODETRUST TẠI DOANH NGHIỆP

BKplusSoft đã cấp quyền truy cập kỹ thuật trên môi trường thử nghiệm độc lập (hai kho lưu trữ `api-python-codebase` và `api-typescript-codebase`) để nhóm triển khai đánh giá khả thi công cụ CodeTrust:

1. **Thử nghiệm phân tích tự động:**
   - Hệ thống CodeTrust đã nhập và phân tích hoàn chỉnh 32 Pull Request mẫu (16 PR Python và 16 PR TypeScript) với thời gian trung vị 4,60 giây/PR.
   - Hoàn thành nộp 33 nhận xét rà soát (review COMMENT) tự động lên toàn bộ 32 PR vào ngày 08/12/2026, ghi nhận đầy đủ vị trí tệp, dòng mã và kết luận kiểm tra.
2. **Kiểm chứng hình thức (CrossHair SMT):**
   - Xác nhận công cụ đã phát hiện chính xác lỗ hổng logic phân quyền superuser trên các hàm quản lý vai trò và quyền hạn (P11, P12) với thời gian phản hồi dưới 0,35 giây, khớp với kết quả thẩm định kỹ thuật của doanh nghiệp.
3. **Mô hình triển khai đề xuất:**
   - BKplusSoft đồng thuận với mô hình triển khai đề xuất (TO-BE): đưa CodeTrust vào hỗ trợ lập trình viên và reviewer tại Bước B03 (trích xuất AST, trace liên kết tiêu chí và kiểm chứng tự động), hoạt động hoàn toàn ở chế độ nội bộ (local/on-premise), không gửi mã nguồn ra ngoài nhằm đảm bảo an toàn thông tin theo quy định của công ty.
   - Đã thống nhất khung ngưỡng đánh giá hiệu quả (Bảng giả thuyết RQ1–RQ3) để chuẩn bị cho giai đoạn pilot chính thức với reviewer con người.

---

## III. ĐÁNH GIÁ VÀ NHẬN XÉT CỦA DOANH NGHIỆP

1. **Về tính khoa học và phương pháp:**
   - Nhóm học viên đã tiếp cận bài toán nghiêm túc, bám sát phương pháp luận nghiên cứu thiết kế (Design Science Research) và chuyển giao phù hợp lý thuyết Verifiable Literate Programming vào rà soát Pull Request công nghiệp.
2. **Về tính ứng dụng thực tiễn:**
   - Kết quả phân tích hiện trạng và thử nghiệm kỹ thuật phản ánh đúng thực tế vận hành tại BKplusSoft. Hồ sơ minh chứng rõ ràng, dữ liệu trung thực, phân biệt minh bạch giữa kết quả máy học/công cụ và dữ liệu con người.
3. **Kết luận:**
   - Công ty BKplusSoft xác nhận và đánh giá cao kết quả nghiên cứu khả thi của đề tài TT6 CodeTrust, đáp ứng xuất sắc các yêu cầu của một đề tài ứng dụng thực tế tại doanh nghiệp.

*Hà Nội, ngày ...... tháng ...... năm 2026*

\begin{tabularx}{\textwidth}{@{}X p{7cm}@{}}
\textbf{ĐẠI DIỆN BỘ PHẬN KỸ THUẬT / TECH LEAD} & \textbf{ĐẠI DIỆN BAN GIÁM ĐỐC CÔNG TY} \\
\textit{(Ký, ghi rõ họ tên)} & \textit{(Ký tên, đóng dấu)} \\[2.5cm]
\textbf{Tech lead R01: ............................................} & \textbf{Giám đốc: ....................................................} \\
\end{tabularx}
