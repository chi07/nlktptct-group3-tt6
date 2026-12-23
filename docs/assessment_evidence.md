# Bằng chứng nghiệm thu bốn tiêu chí CodeTrust

Phạm vi ngày 08/12/2026 gồm tài liệu, khảo sát hiện trạng từ dữ liệu lưu, thử công cụ và phương pháp đo. Baseline quan sát dưới đây dùng metadata PR đã lưu. Thực nghiệm đánh giá prototype dùng tập cục bộ.

## Hiện trạng quan sát được

Từ `Industrial_Evaluation/codetrust-pilot-evidence/catalog.json`, lấy toàn bộ 32 bản ghi, không loại dòng. Cửa sổ tạo PR là 09:41:56–09:48:35 ngày 08/12/2026 (UTC+7). Đây là một đợt tạo mẫu trên hai kho API. Trung vị kích thước là 23 dòng thêm cộng xóa và 2 tệp mỗi PR. Tại thời điểm thu thập, 32/32 PR mở, 0/32 có thời điểm merge trong catalog.

| Kho | Số PR | Trung vị dòng thay đổi | Trung vị số tệp |
|---|---:|---:|---:|
| Python | 16 | 27 | 2 |
| TypeScript | 16 | 23 | 2 |
| Gộp từng PR | 32 | 23 | 2 |

Metadata cho thấy các PR đã được tạo và có cặp base/head dùng để chuẩn bị đầu vào review. Điều kiện đủ để đọc lại đúng snapshot là lưu SHA, phạm vi diff và nguồn tiêu chí. Phần tiêu chí của các PR mẫu được tái dựng từ tên PR theo hồ sơ. Cần xác nhận nơi lưu tiêu chí trong luồng thực tế trước khi lấy tên PR làm đầu vào mặc định. Catalog thiếu lịch sử review, approve và trao đổi nên thời gian reviewer, số vòng, năng suất dài hạn và lỗi sau merge đều ghi NA.

Để xác nhận hiện trạng, điều phối viên gửi bốn câu hỏi ở [giao thức](bkplussoft_human_protocol.md) cho đại diện tác giả PR, reviewer và người phụ trách quy trình. Bằng chứng tối thiểu cho mỗi bước gồm một vai trò xác nhận và một chứng từ đã ẩn danh nếu được duyệt. Biên bản ghi `bước | vai trò | nguồn | khoảng thời gian | dữ kiện | người xác nhận | trạng thái`. Quy trình đích giữ quyền merge theo chính sách kho và đưa CodeTrust vào giữa bước định vị bằng chứng và quyết định review.

## Đối chiếu phương pháp và điều kiện bác bỏ

| RQ | Đơn vị và phép đo cục bộ | Căn cứ để bác bỏ hoặc giới hạn kết luận |
|---|---|---|
| RQ1 | Một liên kết là bộ tiêu chí, tệp, dòng bắt đầu. Chấm exact match trên PR100. | Báo số dự đoán, số chuẩn, precision/recall và sai lệch vị trí. Kết quả 140/220 dự đoán không khớp giới hạn cách dùng trace ở mức gợi ý. |
| RQ2 | Một phát hiện trên PR100 là cặp PR và loại. Gộp trùng loại trong PR. | Proxy chỉ ánh xạ thiếu bước và bước thừa. Báo riêng phạm vi hỗ trợ. Cả 20 dự đoán đều là nhãn bước thừa, trên nhóm PR hai tệp, và đều là FP. Có 70 FN, mỗi loại 10. Đây là bằng chứng phản bác khả năng dùng heuristic hiện tại như bộ phát hiện bảy loại. |
| RQ3 | Lỗi API tính trên cặp đột biến và phiên bản. CrossHair tính theo hợp đồng và snapshot. | Hai cấu hình KB đầy đủ và bỏ dữ kiện phiên bản đạt cùng 308/568 trên held-out. Thử loại bỏ dữ kiện phiên bản chỉ có phân biệt trên tập dev. Mọi kết luận CrossHair giới hạn theo kiểu, hợp đồng và cấu hình chạy. |

Tách phép đo cục bộ thực hiện lại khỏi giả thuyết thực địa. Với phép đo hiệu quả review sau này, khóa mẫu PR, ngưỡng hiệu quả, quy tắc chấm và phiên ngoại lệ trước khi chạy. Hai người chấm độc lập và giữ oracle ngoài đầu vào. Phép đo cục bộ sử dụng oracle sẵn có của nhóm, với nguồn nhãn được ghi riêng theo tập.

## Kết quả chạy lại

Môi trường macOS arm64, Python 3.14.7, Node 26.9.0, Git 2.50.1, CrossHair 0.0.113. Mã ứng dụng ở HEAD `eddd018`, cây làm việc có các thay đổi tài liệu. Có quyền bind loopback và chạy cơ chế cô lập của CrossHair.

| Phép kiểm | Kết quả |
|---|---|
| HTTP qua make run | HTTP 200 ở / và /api/sample. |
| make test với Python trong Code/.venv | 160 lượt, 159 đạt, 1 bỏ qua vì Python 3.14 ngoài dải phiên bản khảo sát API. |
| PR100 | RQ1 TP/FP/FN 80/140/80. RQ2 0/20/70. Khớp đầu ra gốc. |
| CrossHair | 10 counterexample, 10 confirmed_all_paths. Trung vị lượt chạy lại 0,1363 giây so với 0,14045 giây trong lượt gốc. |
| API held-out | KB 10 mục 44/0/524 và KB 186 mục 308/0/260 theo TP/FP/FN với oracle lưu sẵn. Khớp đầu ra gốc. |
| Độ phủ API trên mã nguồn | JSON lưu lịch sử 772/822. Quét lại cây mã hiện có theo cùng script được 920/979 (94,0%). Hai mẫu số thuộc hai lượt quét. Độ phủ nguồn và recall held-out có mẫu số khác nhau. |
| Cú pháp giao diện | node --check đạt. |

```sh
make test PYTHON="$PWD/.venv/bin/python"
node --check Code/static/app.js
PYTHONPATH=Code python3 -m benchmark.pr_run /tmp/codetrust-pr100
PYTHONPATH=Code .venv/bin/python -m benchmark.pr_contracts /tmp/codetrust-pr100
(cd Code && python3 -m benchmark.api_run --seed-set heldout --out /tmp/codetrust-api-recheck.json)
```

Bộ API dùng oracle đã lưu cho 4 phiên bản. Python 3.14 dùng để chạy bộ chấm hiện hành. HTTP và CrossHair có thể báo lỗi môi trường trong sandbox giới hạn loopback hoặc tiến trình cô lập.

## Kiểm tra bổ sung sau phản biện

Chạy `python3 Experiments/verify_submission_evidence.py` tại thư mục gốc. Script dùng artifact đã lưu và không gửi dữ liệu ra mạng.

- **Tiêu chí 1.** Đối chiếu trực tiếp Hình 5, trang 8 của VLP. Cột Low effort là VLP 2,4 và PInG 1,7. Điểm 4,2 của PInG thuộc cột Code understanding. Hình 4 đo pass@1 có người dùng mô phỏng và vòng xác nhận/sửa ở §IV-A. Tỷ lệ SGCR đã được bỏ khỏi bản nộp. Dữ liệu truy vấn gồm 2.140 lượt khớp, 354 mục lấy về, 305 tiêu đề khác nhau, 23 mục giữ từ cơ sở dữ liệu và 5 mục bổ sung qua trích dẫn ngược. Cần lưu quyết định nhận/loại của người sàng lọc thứ hai trước khi gọi quy trình này là đã kiểm tra độc lập.
- **Tiêu chí 2.** Có 16 PR mỗi ngôn ngữ và 14 tiêu chí mỗi ngôn ngữ chấm được theo oracle lưu. Để xác nhận từng bước AS-IS, dùng `asis_interviews.md` và ghi một dòng cho mỗi bước: `step,role,ticket_or_event_ref,window_start,window_end,anonymized_evidence,confirmed_at`. Giữ nguồn tiêu chí dựng từ tên PR riêng với tiêu chí do doanh nghiệp cung cấp. Dữ liệu khảo sát hiện còn trống.
- **Tiêu chí 3.** Đếm lại đúng bộ ba tiêu chí, đường dẫn, dòng trên từng PR. Trong 28 PR có oracle, B khớp cả 15 PR A đã khớp, thêm P09 và T09, còn 11 PR cả hai không khớp. Python từ 8/14 lên 9/14 và TypeScript từ 7/14 lên 8/14. C* khớp cùng 15 PR với A. Hai ca tăng thêm cùng tiêu chí quản lý trạng thái người dùng. Các số này đo khớp vị trí, chưa có số đo thời gian reviewer.
- **Tiêu chí 4.** PR100 gồm 10 bối cảnh nghiệp vụ, mỗi bối cảnh có cùng 8 TP, 14 FP và 8 FN ở RQ1. Loại lần lượt từng bối cảnh giữ nguyên precision 36,4% và recall 50,0%. Tính ổn định này phản ánh cấu trúc ca lặp. Đợt tiếp theo cần khóa trước giao thức, tránh đếm các bản chuyển ngôn ngữ của cùng một tiêu chí là những vấn đề độc lập, và báo riêng kết luận định vị với kết luận hành vi.


## Kiểm tra bản nộp sau góp ý ngày 21/12

Bản sao làm việc đặt trong thư mục mới, lấy toàn bộ tệp được Git theo dõi và thêm hai hiện vật đối chứng RQ1 của bản sửa. Tạo virtualenv Python 3.12.14 mới, cài CrossHair 0.0.113 và các phụ thuộc từ gói wheel trong cache bằng `pip --no-index`. Cài lại TypeScript theo lockfile bằng `(cd Code && npm ci --offline)` trên Node 26.9.0 / npm 11.19.1. Đây là phép kiểm bản sao nguồn cùng máy.

| Phép kiểm | Kết quả |
|---|---|
| `make test` | 191/191 đạt (23/12, thêm từ điển miền), Python 3.12.14, khoảng 8 giây trên máy này |
| `make run` và gọi `/`, `/api/health` từ loopback | HTTP 200 cả hai, health báo CrossHair khả dụng |
| `node --check Code/static/app.js` | Mã thoát 0 |
| `make reproduce` | Hình 3, S03x replay, baseline truy vết PR100, PR100, CrossHair và API held-out khớp. Độ phủ trên checkout hiện hành được ghi NOTE khi khác bản lưu |
| `Experiments/acceptance/run_acceptance.py` ở mặc định cục bộ | Nhập mẫu HTTP 200, phân tích 201, thêm hợp đồng 201, chạy kiểm tra 200 với `counterexample`, ghi `repair_skipped` |
| `Experiments/acceptance/check_clamp.py` | Tái thực thi hợp đồng và đối chiếu snapshot lưu |
| `Experiments/trace_language.py` | 1/20 đúng hạng 1 tiếng Việt, 20/20 tiếng Anh |
| `Experiments/replay_scenario.py --check` tại máy có hồ sơ RV | 5 tiêu chí RQ3 chấm được, dưới mẫu tối thiểu 10 |
| `make pdf` | Dựng lại báo cáo, bài báo và slide. Giải trình được biên dịch riêng bằng XeLaTeX |

Mốc này kiểm tra kỹ thuật và tái lập cục bộ. Bằng chứng cài đặt trên máy riêng của người ngoài nhóm và kết quả pilot người vẫn được theo dõi riêng.
