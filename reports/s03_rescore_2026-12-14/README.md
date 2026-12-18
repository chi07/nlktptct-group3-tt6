# Chấm lại FP S03 từ đầu ra đã lưu — 14/12/2026

Đã sửa cả `benchmark/run.py` và `run_resumable.py` để dùng chung `score_case`, phiên bản **s03-predicted-kind-fp-v2**. Một cảnh báo sai được cộng FP vào **nhãn dự đoán**. Ca dương dự đoán sai loại vẫn có FN ở nhãn oracle. Với ca sạch, mọi cảnh báo đều là FP của nhãn dự đoán.

Nguồn taxonomy: VLP §IV-C, Bảng II, tr. 7; cách tính số đếm là quy ước benchmark CodeTrust. TP/FN giữ đơn vị ca dương; FP giữ đơn vị từng phát hiện như runner cũ, kể cả phát hiện sai lặp. Vì đơn vị khác nhau, precision micro hiện tại là chỉ số vận hành của harness này, không được diễn giải thành xác suất một PR có lỗi. Việc đổi sang chấm mỗi cặp ca–loại chỉ một lần sẽ là thay đổi giao thức riêng.

Không gọi mô hình hoặc gửi dữ liệu ra mạng. Ba JSON tại `reports/` đã được cập nhật `per_kind`, `scoring_version` và provenance `rescoring`; phần `cases`, metadata lượt sinh, TP/FN và số định vị đúng giữ nguyên. Bản trước sửa nằm trong `originals/`; `summary.json` chứa hash và các bảng trước/sau. Hai báo cáo local chỉ lưu nhãn dự đoán, thiếu dòng từng phát hiện nên `localized` được giữ từ thống kê gốc, **không phải tái kiểm chứng vị trí**. Báo cáo Groq có `findings[].line`, được tính lại vị trí từ dữ liệu đó.

## Tổng hợp sau sửa

| Lượt sinh đã lưu | Ca | TP | FP | FN | Precision micro | Recall micro |
|---|---:|---:|---:|---:|---:|---:|
| llama3 local | 21 | 7 | 86 | 7 | 7,5% | 50,0% |
| qwen3.6 local | 21 | 6 | 7 | 8 | 46,2% | 42,9% |
| Qwen3.8-27B/Groq + add-on | 21 | 7 | 6 | 7 | 53,8% | 50,0% |

Các số gộp không đổi. Biểu đồ micro và khoảng Wilson đã công bố không đổi; chạy lại `reports/stats/intervals.py` không làm thay đổi `intervals.json`. Cỡ corpus và chất lượng mô hình chưa được cải thiện bởi việc sửa bộ chấm.

## Precision theo loại trước → sau

NA là không có dự đoán thuộc loại đó; không thay bằng 0%.

| Loại | llama3 local | qwen3.6 local | Qwen3.8/Groq |
|---|---:|---:|---:|
| `missing_steps` | 9,5% → **16,7%** | 100% → **16,7%** | 50,0% → 50,0% |
| `redundant_steps` | 0% → 0% | 33,3% → **100%** | 100% → **66,7%** |
| `underspecification` | 0% → **NA** | 0% → **NA** | NA → **0%** |
| `lacking_domain_knowledge` | 0% → 0% | 33,3% → **100%** | 0% → **NA** |
| `wrong_action_operation` | 14,3% → **5,3%** | 100% → 100% | 33,3% → **100%** |
| `wrong_operand_value` | 20,0% → **8,3%** | 50,0% → 50,0% | 100% → **40,0%** |
| `wrong_execution_flow` | 4,3% → **6,7%** | 100% → **50,0%** | 33,3% → **100%** |

Mỗi loại chỉ có hai ca dương và một đối chứng. Tỷ lệ 100% trên một vài dự đoán chưa đủ để kết luận hiệu năng tốt.

## Tái lập cục bộ

Từ gốc repo, chọn thư mục đầu ra khác với đầu vào; công cụ không ghi đè nguồn:

```sh
PYTHONPATH=codetrust .venv/bin/python -m benchmark.rescore \
  --out-dir /tmp/codetrust-s03-rescored \
  reports/s03_rescore_2026-12-14/originals/*.json
```

So sánh ba JSON sinh ra với các tệp cùng tên hiện hành tại `reports/`. `rescoring.source_sha256` dẫn về đúng bản gốc; các hash scorer/rescorer/corpus/oracle dẫn về mã chấm. `run.code_sha256` cũ tiếp tục chỉ lượt sinh gốc, không bị thay thành hash mã mới và không hàm ý đã chạy lại mô hình sau merge.

Kiểm thử hồi quy bao gồm ca dương sai loại, ca sạch có nhiều nhãn/lặp, đồng thời dự đoán đúng và sai, chấm cache không gọi detector, bảo toàn provenance/localization và từ chối dữ liệu lưu mâu thuẫn. Lỗi provider tiếp tục theo quy tắc riêng của từng runner; thay đổi này chỉ sửa phân bổ FP.
