# Thực nghiệm của nhóm trên 100 ca PR

Nhóm chạy CodeTrust và CrossHair cục bộ và lưu số đo của từng lượt. Bộ PR Python do nhóm xây dựng, gồm 100 nhánh head cùng một base. Có 50 thay đổi một tệp, 50 thay đổi hai tệp, 70 ca dương (10 mỗi loại Bảng II) và 30 đối chứng sạch. Mỗi loại có cùng họ logic và có biến thể theo 10 bối cảnh nghiệp vụ. Bao phủ 7 loại ở mức thiết kế. Độ đa dạng tương đương 10 mẫu tác vụ, gồm cả đối chứng. Các biến thể có tương quan nên kết quả chỉ mô tả tập này. Ba loại đối chứng bao phủ chuẩn hóa, ngưỡng và thứ tự, chưa có đối chứng đối xứng cho cả bảy loại.

- `pr100.bundle` lưu các object/ref Git. `manifest.json` lưu SHA, nhánh và yêu cầu. Các PR ở dạng cặp base/head có diff Git cục bộ.
- `oracle.json` chứa nhãn và dòng chuẩn do tác giả quy định. Chỉ evaluator đọc sau khi CodeTrust trả kết quả. Bộ chuẩn chưa được hai người gán nhãn độc lập.
- `local.json` chứa kết quả từng PR qua `server.analyze_pr`. `crosshair.json` ghi hợp đồng, trạng thái, phản ví dụ và thời gian theo PR.
- Nguồn phương pháp là VLP §IV-B, §IV-C Bảng II, §IV-D. Phép đo này thực hiện sau khi đã có mã PR. Phép đo Pass@1 trong §V-A và Hình 4 của VLP đánh giá bài toán sinh mã trên benchmark khác.

## Tái lập

Từ thư mục gốc, dùng thư mục kết quả mới để thuận tiện đối soát. CrossHair cần môi trường chạy bộ cô lập hỗ trợ.

```sh
PYTHONPATH=Code python3 -m benchmark.pr_run /tmp/codetrust-pr100
PYTHONPATH=Code python3 -m benchmark.pr_contracts /tmp/codetrust-pr100
git clone Experiments/pr100/pr100.bundle /tmp/codetrust-pr-review
git -C /tmp/codetrust-pr-review diff main origin/pr-006
```

## Cách chấm và kết quả cục bộ

**RQ1.** Một liên kết đúng khi trùng bộ (chỉ số yêu cầu, tệp, dòng bắt đầu). Với 160 liên kết chuẩn và 220 dự đoán, TP=80, FP=140, FN=80. Precision **36,4%**, recall **50,0%**, F1 **42,1%**. Đây là độ đúng của ứng viên lexical trên tập đã gán, chưa có số đo định vị của reviewer.

**RQ2.** Tính micro theo (PR, loại) và gộp nhận xét trùng loại. Quy ước proxy ánh xạ `untraced_requirement` thành thiếu bước, `untraced_behavior` thành bước thừa như runner S03. Với proxy này, TP=0, FP=20, FN=70, P/R/F1 đều **0%**. Năm loại còn lại nằm ngoài phạm vi ánh xạ của heuristic. Các nghi vấn chưa truy vết cần reviewer đọc trước khi kết luận. Không dùng thời gian tính toán máy để suy ra thời gian reviewer.

**RQ3.** Chọn 20 PR có tiêu chí ngưỡng số nguyên, gồm 10 biến thể lệch một đơn vị và 10 đối chứng. Từ tiêu chí chấp nhận lấy cùng mẫu hợp đồng `__return__ == (quantity >= minimum)`, nhập trực tiếp qua hàm verifier. Thao tác này đo checker trên hợp đồng có sẵn. Khả năng sinh hoặc xác nhận hợp đồng qua giao diện và lợi ích tăng thêm so với reviewer là các câu hỏi khác. Xem kết quả từng ca trong `crosshair.json`. Kết quả API theo phiên bản đến từ bộ held-out độc lập [S06](../s06_results.md).

**Kết quả kiểm chứng.** CrossHair 0.0.113 tìm 10/10 phản ví dụ ở nhóm sai ngưỡng và trả `confirmed_all_paths` cho 10/10 đối chứng. Trung vị 0,14045 giây/lần trên máy đo. Ví dụ PR-006 cho `apply(1)` trả `False` trong khi yêu cầu chấp nhận từ 1. Kết luận áp dụng cho đầu vào được khai báo kiểu `int`, hợp đồng trong log và giới hạn 5 giây mỗi điều kiện, 60 giây thời gian tường. Máy ghi cô lập mạng và ghi file, chưa giới hạn bộ nhớ.

## Phân tích ghép riêng từng dòng

Chạy `python3 Experiments/pr100/matching.py` tại gốc để sinh `matching.json` từ local.json và oracle.json. Ghép tăng dần theo dòng trong cùng PR, yêu cầu và tệp. complete đếm PR phủ đủ chuẩn, exact_sets còn yêu cầu không có dự đoán thừa, none là không có cặp nào. Đây là phân tích bổ sung sau khi xem kết quả. Khớp chính xác vẫn là chỉ số chính.

## Đối chứng với tìm kiếm từ khóa trong diff

`python3 Experiments/pr100/trace_baselines.py --check` chạy lại trên bundle và đối chiếu từng dòng dự đoán với `trace_baselines.json`. Hai baseline dùng cùng tokenizer, Jaccard và tối đa ba dòng cho mỗi tiêu chí. Một baseline chỉ xét dòng thay đổi ở head, baseline còn lại xét mọi dòng trong các tệp thay đổi. Cả hai đạt 130/120/30 TP/FP/FN (precision 52,0%, recall 81,25%), so với 80/140/80 của CodeTrust. Đây là đối chứng hậu nghiệm trên PR100 với oracle của tác giả tập. Chỉ số khớp dòng không đo khả năng đọc hiểu hoặc thời gian của reviewer.
