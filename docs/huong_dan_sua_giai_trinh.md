# Hướng dẫn hoàn thiện giải trình RV 48 phiên

Nguồn đối chiếu: bản góp ý `GopY_Nhom3_TT6_CodeTrust.docx` §2, §3.1 và §7; [bản giải trình hiện có](Giai_trinh_TT6.pdf); [ma trận góp ý](feedback_crosscheck_2026-12-23.md). Đây là hướng dẫn điền thông tin theo chứng cứ, không phải xác nhận các phiên đã diễn ra.

## 1. Bắt đầu từ bản nháp đã soạn

Mở [bản nháp giải trình](Giai_trinh_TT6_du_thao.md). Bản nháp giữ các kết luận thận trọng của hồ sơ hiện tại, bổ sung nguồn dẫn và các trường cần người phụ trách điền. Bản PDF/LaTeX hiện có chưa được thay thế. Không có công cụ XeLaTeX/latexmk trên máy rà soát nên chưa dựng PDF mới.

Nội dung cần hoàn thiện phải trả lời được: hồ sơ nào đang được giải trình, điều gì có bằng chứng, điều gì chưa xác minh, ai biết trực tiếp, dữ liệu đã được dùng vào đâu và kết luận nào được rút lại.

## 2. Sửa cách khẳng định trong bản cũ

| Cách viết hiện tại | Vấn đề | Cách sửa đề xuất |
|---|---|---|
| “Đối chiếu ... cho thấy” rồi nêu các số chi tiết | Người đọc có thể hiểu bản sửa vừa chấm lại CSV gốc. Workspace này thiếu CSV. | Dẫn “Theo kết quả đối chiếu lưu tại ...” và ghi lần chạy, dữ liệu đã trực tiếp kiểm được. Chỉ ghi “đã chạy lại” khi thực sự có đầu vào và log mới. |
| “Lịch ghi phiên đầu lúc 09:03:02” | Cần giữ rõ đây là giờ trong lịch; chưa phải thời điểm hoạt động thực tế. | Viết “Theo lịch trong hồ sơ ...; chưa có chứng cứ độc lập về thời điểm phiên thực tế”. |
| “Nhóm đã chuẩn bị phiếu đối chiếu riêng gửi BKplusSoft” | Chưa có phiếu tại checkout; câu này cũng dễ bị hiểu thành đã gửi. | Chỉ nêu trạng thái có thể dẫn chứng: dự kiến hỏi, đã soạn nhưng chưa gửi, hoặc đã gửi ngày nào kèm tham chiếu. |
| “Chạy lại ... chỉ còn 5 tiêu chí” | Cần phân biệt kết quả lưu với lần chạy mới và việc chấm với việc xác thực nguồn. | Nêu bộ chấm, quy tắc chuẩn hóa, nguồn JSON lưu, tình trạng CSV gốc; kết luận chỉ mô tả, không xác nhận người tham gia. |
| “Chưa xác minh” ở mọi mục, không có người và bước xử lý | Đúng về giới hạn nhưng chưa trả lời yêu cầu cung cấp chứng cứ. | Mỗi mục thêm người nắm thông tin, mã chứng cứ và tình trạng thực tế. Chưa có thì ghi rõ trường thiếu, không tự suy đoán nguyên nhân. |

## 3. Hoàn thiện từng vấn đề bằng cùng một cấu trúc

Với mỗi vấn đề, điền bốn phần: **ghi nhận → điều đã xác minh → điều còn thiếu → kết luận hiện tại**. Phân biệt lời một người nhớ lại với tài liệu/log có thể đối chiếu. Nếu có lời giải thích, ghi người cung cấp, ngày và giới hạn xác nhận.

| Vấn đề | Thông tin cần lấy | Chứng cứ phù hợp |
|---|---|---|
| Mô tả “kịch bản giả định”, nguồn bộ CSV | Ai tạo dữ liệu, ai viết mô tả, ai chuyển cho ai, vào ngày nào, dùng cho mục đích gì | Email hoặc biên bản bàn giao có thời điểm, người gửi/nhận và danh mục tệp; bản gốc script/PDF. Metadata tệp chỉ là thông tin bổ trợ. |
| Giờ bắt đầu trùng lịch và khóa nhãn cách 181 giây | Ý nghĩa từng trường giờ, cách ghi, múi giờ, thao tác nào phát sinh dấu thời gian | Log CodeTrust/GitLab hoặc hệ thống thu thập đã ẩn danh, có mã sự kiện để nối với mã phiên/PR và người giải thích cơ chế ghi. |
| Phiên đầu và phiếu cùng ngày 15/12 | Khi nào bố trí người, duyệt lịch, ký phiếu, bắt đầu thao tác; ai phụ trách | Bảng thời gian sự kiện kèm email/lịch/log/biên bản và đầu mối doanh nghiệp. Không dựng trình tự chỉ từ ngày ký. |
| 12 PR cùng họ số dư, khác mã ticket | Ai chọn, từ kho nào, tiêu chí gốc ở đâu, thời điểm chọn, quan hệ mã ticket | Danh mục PR/ticket theo base/head SHA, nguồn tiêu chí, lý do chọn và ánh xạ mã có căn cứ. Không mặc định khác tiền tố là lỗi gõ. |
| Đổi bộ chấm và lịch | Ai chọn script, khi nào, lý do và có phê duyệt không | Bản script đã dùng, commit/log chạy, trao đổi quyết định, lịch và đầu vào lúc lập lịch. Nếu không có thì thừa nhận chưa rõ. |

Nếu nguồn xác nhận đây là diễn tập hoặc dữ liệu sinh, dẫn nguồn đó và mô tả đúng. Nếu nguồn xác nhận là phiên người, cần đối chiếu sự kiện và giao thức tương ứng. Khi vẫn thiếu căn cứ, tiếp tục ghi “chưa xác minh” và giữ bộ RV ngoài kết luận về người. Không tự đổi thành khẳng định dữ liệu thật hoặc khẳng định dữ liệu giả.

## 4. Viết mục sai lệch giao thức chính xác

Mục này cần giữ đủ các ý sau, kể cả khi sau này xác minh được người tham gia:

- Bộ chấm đã đăng ký: `Experiments/score_human_pilot.py`; script đi kèm đã dùng trước đó: `tinh_ket_qua.py`.
- Khác biệt chọn phiên B chính: theo thứ tự phân công nhỏ nhất/hòa theo reviewer ở bản đăng ký, khác chọn theo giờ bắt đầu trong script đi kèm.
- Người quyết định, ngày và lý do đổi: chỉ ghi khi có thông tin; hiện chưa xác minh được.
- Chuẩn hóa 11 giá trị `pending` chỉ ở trường `verdict` thành `abstain` trong bộ nhớ để chấm, giữ nguyên oracle và đầu vào gốc.
- Kết quả lưu: 5 tiêu chí, 2 đổi đúng, 0 đổi sai, 3 giữ nguyên; dưới tối thiểu 10 nên chỉ báo mô tả, rút kết luận đạt ngưỡng.
- Đối chiếu lịch còn ít nhất 40/48 khác biệt khi dùng `prs.csv` với bộ sinh đã đăng ký và thử 24 thứ tự bí danh. Không suy diễn nguyên nhân.

Khi nhận được CSV gốc có quyền sử dụng, đặt đúng đường dẫn mà `replay_scenario.py` đọc rồi chạy từ gốc:

```sh
sha256sum -c docs/preregistration_2026-12-14.sha256
python3 Experiments/replay_scenario.py --check
```

Lưu ngày, phiên bản mã, cấu hình và đầu ra. Mã 0 chỉ cho biết khớp mốc lưu; không xác thực nguồn. Hiện tại lệnh thứ hai dừng do thiếu CSV, nên không ghi bản nháp này đã chấm lại thành công. Nếu kết quả mới khác mốc, giữ cả hai và điều tra đầu vào/cách tính trước khi sửa mốc. Giữ nguyên các tệp giao thức đã khóa; ghi sai lệch ở văn bản bổ sung.

## 5. Kèm bảng thay đổi để thầy kiểm tra nhanh

| Hiện vật hiện có | Nội dung đã đổi theo kiểm tra trước | Người ký cần rà lại trên bản cuối |
|---|---|---|
| Báo cáo, PDF tr. 3 | Bỏ kết luận từ RV, ghi tác động với người chưa đo | Commit/phiên bản và câu chữ chính xác |
| Báo cáo, PDF tr. 37 và tr. 39 | RQ và kết luận dùng các tập kỹ thuật, không dùng RV chứng minh hiệu quả người | Phạm vi từng RQ và kết luận |
| Báo cáo, PDF tr. 42 | Bộ RV chuyển sang phụ lục thử bộ chấm, có “Sai lệch giao thức” | Kết quả 5 tiêu chí và nguồn dẫn |
| Bài báo, tr. 1; slide 11; README | Giới hạn tác động lên người; panel AI được phân biệt | Vị trí trên bản PDF dựng cuối |

Số trang có thể đổi khi biên tập, vì vậy kèm tiêu đề mục và mã phiên bản. Không dùng kết quả panel AI để bù bằng chứng còn thiếu của bộ RV. Việc có 48 mã phiên trong CSV không tự xác nhận 48 lượt thao tác người.

## 6. Rà, ký và ghi việc gửi

1. Người lập rà toàn bộ bản nháp, điền những điều biết trực tiếp và dẫn chứng; trường chưa có ghi rõ tình trạng. Giữ danh tính/liên hệ có quyền hạn chế trong hồ sơ riêng nếu cần.
2. Người giữ dữ liệu và người phụ trách bộ chấm rà phần thuộc phạm vi mình. Người xác nhận thay mặt nhóm ghi phạm vi đã kiểm tra và ngày ký thực tế. Chữ ký ghi nhận trách nhiệm đối với văn bản, không thay cho chứng cứ nguồn CSV.
3. Hoàn thiện danh mục MC-01 đến MC-06: chỉ đánh dấu “có” khi có hiện vật tương ứng. Không ghi trước “đã gửi”, “công ty xác nhận” hoặc “đã có log”.
4. Sau khi chốt nội dung, chuyển vào nguồn `docs/Giai_trinh_TT6.tex`, dựng và đọc PDF để bảo đảm nguồn/PDF khớp. Lệnh `make pdf` hiện chỉ dựng bài báo, báo cáo và slide; không dựng bản giải trình này. Trên máy có XeLaTeX và phông phù hợp có thể dựng riêng bằng `xelatex -interaction=nonstopmode -halt-on-error -output-directory=docs docs/Giai_trinh_TT6.tex` từ gốc, rồi kiểm tra trang và bố cục.
5. Người phụ trách gửi qua kênh đã thống nhất. Sau khi gửi mới cập nhật `docs/submission_it5440.md` bằng ngày thực tế, người nhận, phiên bản/tệp kèm và tham chiếu biên nhận.

Một bản giải trình có thể ghi còn thiếu chứng cứ. Điều kiện quan trọng là trả lời đủ từng vấn đề trong giới hạn đã biết, rút kết luận không còn căn cứ, dẫn được những sửa đổi đã làm và có người chịu trách nhiệm cho phần nội dung đã xác nhận.
