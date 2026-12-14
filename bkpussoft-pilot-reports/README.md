# Hồ sơ bàn giao pilot CodeTrust

Mở [báo cáo tích hợp mới nhất](bkplussoft_codetrust_pilot_report.md) để xem kết luận, rubric 9/10, kết quả A/B/C* và các giới hạn của đợt đo.

| Nội dung | Tệp |
|---|---|
| Bằng chứng CodeTrust cục bộ cho 32 PR | [Catalog và SHA](codetrust-pilot-evidence/catalog.json) |
| Đầu ra theo từng chế độ | [Tác giả PR (A)](codetrust-ai-comparison/review-A.json), [Reviewer (B)](codetrust-ai-comparison/review-B.json), [Tech Lead (C*)](codetrust-ai-comparison/review-C-star.json), [C nguyên bản](codetrust-ai-comparison/review-C.json) |
| Bảng đối chiếu theo PR | [Ma trận](codetrust-ai-comparison/comparison.md) |
| Oracle | [Nhãn độc lập 1](codetrust-ai-comparison/oracle-r1.json), [nhãn độc lập 2](codetrust-ai-comparison/oracle-r2.json), [phân xử](codetrust-ai-comparison/oracle-adjudication.json), [kết quả chấm](codetrust-ai-comparison/oracle-scores.json) |
| Theo dõi vận hành | [Đối chiếu sau sàng lọc](operation-evidence/followup-replay.json), [script đo lại](operation-evidence/measure_followup.py) |
| Nộp review sàng lọc (08/12) | [Kết quả 33 review COMMENT trên 32 PR](operation-evidence/review-submit.json), [script nộp](operation-evidence/submit_reviews.py) (rà soát tổng hợp 10/12) |
| Chuỗi quyết định từng PR | [decision-log.csv](operation-evidence/decision-log.csv) — head SHA, oracle, sàng lọc, ms xác minh, mã review |
| Log nghiệm thu qua API | [reports/acceptance/](../reports/acceptance/README.md) — luồng đầy đủ trên PR #11 và PR mẫu |
| Panel agent 48 phiên (08/12) | [Thiết kế và kết quả](../reports/agent_panel/README.md) (rà soát tổng hợp 10/12) |
| Giao thức đo | [Protocol](codetrust-ai-comparison/protocol.md) |
| Script | [Chấm oracle](codetrust-ai-comparison/score_oracle.py), [chạy CodeTrust](codetrust/run_bkplus_pilot.py), [chạy VLP](codetrust/run_ai_comparison_vlp.py), [tạo ca tổng hợp](codetrust/ai_pilot_controls.py) |

Thư mục chứa diff và mã nguồn từ hai repo private. Chia sẻ trong phạm vi được phép của dự án.

## Chấm lại đầu ra đã lưu

Đứng trong thư mục bàn giao. Biến môi trường chỉ tới thư mục chứa hai Git checkout gốc để script xác minh dòng bằng chứng theo đúng commit.

```sh
CODETRUST_REPO_ROOT=.. python3 codetrust-ai-comparison/score_oracle.py
```

Nếu di chuyển thư mục bàn giao, thay `..` bằng đường dẫn chứa hai checkout tương ứng. Kết quả chấm lại được ghi vào `codetrust-ai-comparison/oracle-scores.json`.

Script chạy lại CodeTrust và VLP cần môi trường CodeTrust của workspace gốc. Bản sao script ở đây dùng để đối chiếu mã thực thi, còn lệnh tái lập trong báo cáo chạy từ workspace gốc.
