# S06 — Kết quả đánh giá API knowledge base và API verifier

Người thực hiện: Nguyễn Nhật Minh · Nhánh `feat/s06` · Đối chiếu bài VLP §IV-C (truy hồi docstring + 3 API tương tự), §IV-D (API verifier), §V-F (ablation API knowledge base).

## Tóm tắt

- KB tăng từ 10 lên **186 mục** (144 hàm, 27 lớp, 13 module, 2 thuộc tính). Mỗi mục được **khảo sát thật trên CPython 3.9, 3.10, 3.11, 3.12, 3.13**; 186/186 mục khớp với cả năm trình thông dịch.
- Verifier kiểm tra **từng phiên bản đích** (mặc định 3.10–3.13, theo README): API bị xóa/chưa có, tham số bị xóa/mới thêm, gán đối số theo đúng chữ ký của phiên bản đó, quy tắc giá trị trong tài liệu; cảnh báo deprecated, tài nguyên không đóng, kết quả bị bỏ qua.
- Trên bộ kiểm chứng **giữ riêng (held-out)**, chưa dùng khi tinh chỉnh: **precision 100%, recall 54,2% trên toàn bộ lỗi và 73,3% trên lỗi thuộc API có trong KB**, 0 báo nhầm trên mã đúng. Toàn bộ lỗi bị sót còn lại thuộc API ngoài KB hoặc là lỗi kiểu dữ liệu (xem Giới hạn).
- Thông tin phiên bản là phần đóng góp riêng của S06: trên nhóm thay đổi API giữa 3.10 và 3.13, KB đầy đủ phát hiện **19/19 lỗi và 4/4 cảnh báo**; cùng KB nhưng bỏ thông tin phiên bản chỉ phát hiện **9/19 và 1/4**.
- Độ phủ trên mã nguồn thật của CodeTrust: **93,9%** lời gọi thư viện chuẩn có mục KB (trước S06: 4,0%).

## 1. Đối chiếu KB theo phiên bản Python

Lệnh: `cd Code && python3 apikb_versions.py --python 3.9=… --python 3.10=… --python 3.11=… --python 3.12=… --python 3.13=… --write --report`

Mỗi trình thông dịch chạy với `-I -S` (không site-packages, để shim như distutils của setuptools không che việc bị xóa). Bộ khảo sát kiểm tra API có tồn tại không, lấy chữ ký bằng `inspect`, bắt `DeprecationWarning` khi import module, và chạy các đoạn probe cho những dữ kiện chỉ thấy khi gọi (ví dụ `datetime.utcnow()` cảnh báo từ 3.12, `re.sub(..., 1)` cảnh báo từ 3.13, `math.factorial(5.0)` lỗi từ 3.10).

| Chỉ số | Giá trị |
|---|---|
| Mục KB | 186 |
| Mục có dữ kiện phiên bản (added/deprecated/removed, tham số) | 49 |
| Đoạn probe chạy thật | 12 |
| Mục cần chữ ký riêng từng phiên bản (`shapes`) | 5 (hashlib.sha256, hashlib.md5, shutil.rmtree, glob.glob, enum.StrEnum) |
| Mục khớp với cả 5 phiên bản | 186/186 |
| Dữ kiện chưa khảo sát được, chỉ dựa vào tài liệu | 28 chữ ký nhập tay (builtin không có chữ ký introspect); `deprecated_in` của unittest.makeSuite/findTestCases; `onerror` của shutil.rmtree; `autocommit` (3.12) của sqlite3.connect |

Kết quả chi tiết: `Experiments/apikb_version_diff.csv` (mỗi mục một dòng), dữ liệu thô `Experiments/apikb_version_probe.json`.

Bộ khảo sát đã bác bỏ 6 dữ kiện soạn từ trí nhớ/tài liệu, đã sửa theo thực tế:

| Dữ kiện ban đầu | Thực tế đo được |
|---|---|
| `logging.warn` bị xóa ở 3.13 | Vẫn còn ở 3.13 (việc xóa đã bị hoãn); chỉ cảnh báo khi gọi |
| `locale.getdefaultlocale` cảnh báo từ 3.11 | Cảnh báo ở 3.11–3.12, 3.13 không còn cảnh báo khi chạy |
| `shutil.rmtree(onerror=…)` cảnh báo khi chạy từ 3.12 | Chỉ deprecated trong tài liệu, không phát cảnh báo khi chạy |
| `asyncore`, `asynchat`, `smtpd` cảnh báo khi import từ 3.6 | Tài liệu deprecated từ 3.6 nhưng chỉ cảnh báo khi import từ 3.10 |

Sau lượt đo, bộ đo chạy thật còn phát hiện thêm 2 dữ kiện thiếu (`random.shuffle(x, random)` và `inspect.getargspec` đều cảnh báo trên 3.10 trước khi bị xóa ở 3.11); đã bổ sung kèm probe.

Một lỗi mô hình dữ liệu cũng lộ ra: Python 3.13 đổi tham số đầu của `hashlib.sha256` từ `string` sang `data` và chuyển `string` thành keyword-only. Gộp tham số theo tên đã khiến `hashlib.sha256(b'x')` bị báo sai trên 3.10–3.12. Sửa bằng cách lưu nguyên chữ ký từng phiên bản (`shapes`) khi phép gộp không tái tạo đúng; có test hồi quy.

## 2. Thiết kế bộ đo

`python3 -m benchmark.api_run [--seed-set dev|heldout] [--python VER=EXE …] [--rebuild-oracle]`

- **Nhãn lấy từ việc chạy thật, không từ KB.** Mỗi chương trình mẫu đúng (24 mẫu dev, 12 mẫu held-out) phải chạy sạch trên 3.10–3.13. Mã lỗi sinh tự động từ mẫu, rồi chạy trên từng phiên bản: `error` nếu ném ngoại lệ tại đúng dòng bị sửa, `warning` nếu chỉ phát DeprecationWarning/ResourceWarning, `clean` nếu như mẫu gốc, `other` nếu hỏng ở chỗ khác (loại khỏi chỉ số).
- **Toán tử sinh lỗi chung, không nhắm vào luật:** thêm keyword lạ, thêm/bớt đối số vị trí, thay hằng số bằng -1/0, thay chuỗi bằng ""/chuỗi rác, bỏ `with`. Áp dụng cho **mọi** lời gọi thư viện chuẩn trong mẫu, kể cả API không có trong KB (textwrap, heapq, bisect, decimal, secrets…), nên recall phản ánh cả độ phủ.
- **Nhóm thay đổi phiên bản:** 11 phép thay API đang chạy bằng API thay đổi giữa 3.10 và 3.13 (ví dụ `collections.abc.Mapping` → `collections.Mapping`, `math.pow` → `math.cbrt`, `onexc=` của rmtree).
- Verifier chỉ thấy mã và phiên bản đích; phát hiện tính khi có vi phạm/cảnh báo đúng dòng bị sửa và đúng phiên bản.
- Bộ dev: 416 mã lỗi × 4 phiên bản. Bộ held-out: 185 × 4, viết sau khi đóng băng KB và verifier (commit `fb687cc`), chạy một lần, không tinh chỉnh theo kết quả.

## 3. Kết quả

### 3.1 Held-out (số dùng để đánh giá)

| Cấu hình | Lỗi: precision | Lỗi: recall (tất cả) | Lỗi: recall (API trong KB) | Cảnh báo: P / R | Báo nhầm trên mẫu đúng |
|---|---|---|---|---|---|
| KB gốc trên `main` (10 mục) | 100% | 7,8% (44/568) | 55,0% (44/80) | – / 0% (0/22) | 0 |
| KB mới, bỏ thông tin phiên bản | 100% | 54,2% (308/568) | 73,3% (308/420) | 83,3% / 90,9% | 0 |
| **KB mới đầy đủ (S06)** | **100%** | **54,2% (308/568)** | **73,3% (308/420)** | **83,3% / 90,9% (20/22)** | **0** |

Bộ held-out không chứa mẫu nào khớp phép thay phiên bản, nên hai cấu hình KB mới cho cùng kết quả. Tác dụng của thông tin phiên bản đo ở mục 3.2.

### 3.2 Bộ dev (dùng để tinh chỉnh, số lạc quan)

| Cấu hình | Lỗi: P / R | Lỗi trong KB: R | Nhóm phiên bản: lỗi | Nhóm phiên bản: cảnh báo | Cảnh báo: P / R |
|---|---|---|---|---|---|
| KB gốc trên `main` | 100% / 11,1% | 59,7% | 0/19 | 0/4 | – / 0% |
| KB mới, bỏ thông tin phiên bản | 99,8% / 74,6% | 84,6% | 9/19 (1 báo nhầm) | 1/4 | 82,2% / 88,1% |
| **KB mới đầy đủ** | **100% / 75,5%** | **85,5%** | **19/19** | **4/4** | **83,3% / 95,2%** |

Kết quả trước tinh chỉnh (vòng 1) lưu ở `Experiments/s06_api_benchmark_round1.json`: KB đầy đủ đạt precision 100%, recall 65,0% (79,6% trên API trong KB). Các thay đổi sau vòng 1 gồm: tập keyword cố định sau `**kwargs` (json, csv, subprocess, sqlite3), ràng buộc giá trị có trong tài liệu (`mode` của ZipFile, `newline` của open, `base` của math.log), mở rộng KB theo tần suất trong mã nguồn CodeTrust, 2 dữ kiện deprecated. Recall trên từng phiên bản 3.10–3.13 gần như bằng nhau (75,4–75,5%).

### 3.3 Độ phủ KB

| Tập mã | KB gốc | KB mới |
|---|---|---|
| Mã nguồn CodeTrust (không gồm tests) | 4,0% | **93,9%** (772/822 lời gọi trong JSON dev và held-out hiện lưu) |
| Mẫu dev | 11,5% | 81,7% |
| Mẫu held-out | 11,8% | 75,0% |

Lời gọi chưa phủ nhiều nhất trong mã nguồn: `ast.Constant`, `argparse.ArgumentParser`, `importlib.import_module`, `resource.setrlimit`, `warnings.catch_warnings`. Verifier trả danh sách này trong `api_checks.kb_misses` để mở rộng tiếp theo đợt.

## 4. Giới hạn

1. **Lỗi kiểu dữ liệu không được kiểm.** KB không lưu kiểu tham số; phần lớn lỗi sót trên API có trong KB là truyền giá trị sai kiểu (ví dụ `open(path, 'w', None)` làm `buffering=None`). Hướng tiếp theo: lấy kiểu từ stub typeshed.
2. **Lỗi hành vi không phải lỗi dùng API** (bỏ `'w'` khiến mở file để đọc rồi `FileNotFoundError`, định dạng strptime không khớp dữ liệu) nằm ngoài phạm vi kiểm tra tĩnh.
3. **Cảnh báo tài nguyên:** 4/4 báo nhầm held-out và 8/8 dev là `ZipFile`/`TarFile` không đóng. CPython tự đóng khi giải phóng đối tượng nên không phát ResourceWarning, nhưng đó vẫn là rò tài nguyên về mặt khái niệm, nhất là trên PyPy.
4. **Mẫu do một người viết.** Toán tử sinh lỗi là cơ học và nhãn đến từ việc chạy thật, nhưng phân bố API trong mẫu do người viết chọn. Bộ này không thay thế được đánh giá trên mã LLM sinh thật (BigCodeBench); việc đó chờ S05 có API LLM.
5. **Chưa đo tác động tới pass@1** như ablation §V-F của bài báo: cần pipeline LLM (S05, đang chờ hết lỗi 429).
6. Chỉ hỗ trợ thư viện chuẩn; numpy/pandas chưa có.

## 5. Tái lập

```sh
cd Code
python3 -m unittest discover -s tests            # 116 test; đã chạy đạt trên 3.10, 3.11, 3.12, 3.13
python3 apikb_versions.py --python 3.10=$(which python3.10) --python 3.13=$(which python3.13) --report
python3 -m benchmark.api_run                      # chấm lại từ oracle đã lưu
python3 -m benchmark.api_run --seed-set heldout
python3 -m benchmark.api_run --rebuild-oracle --python 3.10=… --python 3.11=… --python 3.12=… --python 3.13=…
```
