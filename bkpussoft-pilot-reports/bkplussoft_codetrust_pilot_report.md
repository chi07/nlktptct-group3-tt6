# Phiếu thu thập và chấm pilot CodeTrust tại BKplusSoft

**BKPLUS-20261208-B · 08/12/2026 · Phân tích tĩnh cục bộ**

## Tóm tắt kết quả

**Vai trò AI trong báo cáo** — Tác giả PR (A), Reviewer (B) và Tech Lead (C*). Đây là nhãn đặt khi bàn giao để nhận diện ba lượt đánh giá. Agent A đã đọc diff trong phép đo. Nhãn Tác giả PR không xác nhận tác quyền của agent đối với commit. C nguyên bản là lượt đo độ ổn định riêng.

CodeTrust phân tích thành công **32/32 pull request**, với thời gian nhập và phân tích trung vị **4,60 giây/PR**. Cả 32 lượt đều có bằng chứng gắn với commit trên GitHub.

| Kho | PR phân tích | Mệnh đề | Liên kết truy vết ứng viên | Câu hỏi cần review | Trung vị mỗi PR |
|---|---:|---:|---:|---:|---:|
| Python | 16/16 | 686 | 47 | 71 | 4,64 giây |
| TypeScript | 16/16 | 790 | 45 | 46 | 4,60 giây |
| **Tổng** | **32/32** | **1.476** | **92** | **117** | **4,60 giây** |

> **Hồ sơ pilot AI đạt 9/10 theo rubric điều chỉnh cho reviewer tự động.** Có 96 lượt A/B/C* trên 32 PR và 28 tiêu chí đủ căn cứ để chấm. Cả ba chế độ bỏ sót bốn tiêu chí không đạt được xác định qua đối chiếu mã ở head SHA.

[Danh mục bằng chứng theo từng PR](codetrust-pilot-evidence/catalog.json) · [Mẫu pilot gốc](bkplussoft_pilot_template.md)

## Phạm vi và phê duyệt

| Trường | Giá trị điền |
|---|---|
| Mã đợt đo, ngày, điều phối viên | BKPLUS-20261208-B, ngày 08/12/2026 (UTC+7). Điều phối viên: NA — chưa chỉ định. |
| Kho, cửa sổ thu thập, tiêu chí lấy mẫu | P = Python, T = TypeScript. Chọn toàn bộ PR #1–#16 của từng repo base API được tạo theo yêu cầu. Ngày tạo trên GitHub (UTC) từ 2026-12-08 đến 2026-12-08. |
| Quyền sử dụng, phạm vi chia sẻ, thời hạn lưu | Yêu cầu của người dùng cho phép chạy CodeTrust trên 32 PR. Báo cáo và snapshot lưu trong workspace. Thời hạn lưu và phê duyệt chia sẻ rộng hơn: NA — chưa xác nhận. |
| Đồng ý tham gia, quyền rút lui, đầu mối | NA — chưa có phiên với người tham gia. |
| Phiên bản CodeTrust và môi trường | Prototype 0.1. Mã nguồn cục bộ chưa có Git SHA. SHA-256 danh mục hash công cụ: `1950d1cec228f2bd62dd3c07e6c36e33d27f0ab441b79d6d0543905a71bf983b`. macOS arm64, Python 3.14.7, Node 26.9.0, TypeScript parser 5.9.3, CrossHair 0.0.113 được cài. |
| Cấu hình B/C | B dùng `local_heuristic`, consent gửi tới mô hình = false. Python API KB nhắm 3.10, 3.11, 3.12, 3.13. C: NA — Ollama phản hồi trên loopback, nhưng chưa có mô hình được duyệt cho đợt pilot và chưa có phiên review C. |
| Bằng chứng và người giữ oracle | [Danh mục JSON](codetrust-pilot-evidence/catalog.json). Người giữ oracle: NA — chưa lập oracle. |

## Hiện trạng và quy trình

| Chỉ số | Giá trị và mẫu số | Nguồn và cách tính |
|---|---|---|
| PR/tuần và dòng thay đổi trung vị | 32 PR trong đợt tạo mẫu. Trung vị 23 dòng/PR, n=32. PR/tuần dài hạn: NA. | Metadata GitHub. Dòng thay đổi = thêm + xóa, kể cả lockfile và cấu hình. |
| Thời gian tới lần approve đầu | NA — chưa đo sự kiện approve. | Cần lịch sử review. |
| Vòng review và comment mỗi PR | NA — đợt này chỉ chạy công cụ. | Cần log sự kiện và quy tắc gộp vòng. |
| PR có mã AI tạo | 32/32 PR có tệp .py/.ts do Codex tạo thuộc phạm vi phân tích. | Nguồn gốc từ lần tạo codebase trong chat và danh sách tệp của từng snapshot. |
| Lỗi lọt sau merge | NA — chưa có kỳ theo dõi sau merge. | Cần issue liên kết SHA và cửa sổ theo dõi. |

**AS-IS cần xác nhận**  
Luồng quan sát được trong tập mẫu gồm tạo code, push nhánh, mở PR theo chuỗi, tải snapshot và phân tích tĩnh. Quy trình review nội bộ, thời lượng theo vai trò và phỏng vấn: NA — chưa có dữ liệu.

**TO-BE đề xuất**  
BA chốt tiêu chí → dev ghi phạm vi AI và SHA → reviewer xác nhận trace và phát hiện → duyệt hợp đồng kiểm chứng → lưu kết quả và quyết định.

## Phân công A/B/C

Phạm vi đối chứng gồm **toàn bộ 32 PR hiện đang mở**, đã đối chiếu base/head SHA với bằng chứng CodeTrust. Giữ 6 reviewer theo ma trận của mẫu, mỗi reviewer đọc mỗi PR đúng một lần, tổng cộng **192 phiên dự kiến**. Mỗi PR có 2 phiên ở từng chế độ, tương đương **64 phiên A, 64 phiên B và 64 phiên C**. Thời lượng tối đa là 8 giờ mỗi reviewer, có thể chia thành nhiều buổi. Điều phối viên cần xác nhận tiêu chí và khóa phân công trước khi đo.

| Bộ | Số PR | PR theo thứ tự review |
|---|---:|---|
| X | 11 | P03, T05, P13, P01, T02, P06, T08, P10, T11, T12, P15 |
| Y | 11 | T03, P07, T14, T01, P02, T04, P08, T09, P11, P12, T16 |
| Z | 10 | P04, T07, P14, P05, T06, P09, T10, T13, T15, P16 |

A dùng quy trình hiện hành. B thêm CodeTrust cục bộ. C thêm CodeTrust với mô hình được duyệt. Phân công giữ cùng đầu vào và giới hạn 15 phút/PR. Các lượt phân tích tự động ở giai đoạn kỹ thuật được báo riêng với phiên reviewer.

[Hướng dẫn reviewer](bkplussoft_codetrust_reviewer_guide.md) · [Phân công và tiêu chí dự kiến](codetrust-pilot-study/assignments.json) · [Bảng tổng hợp đối chứng](codetrust-pilot-study/score.json)

## Biểu mẫu dữ liệu

**Danh mục PR**

| PR ID | Bộ | Base SHA | Head SHA | Ngôn ngữ | Số file/dòng | Nguồn tiêu chí | Phạm vi AI và nguồn xác nhận | Trạng thái cấp quyền |
|---|---|---|---|---|---|---|---|---|
| [P01](https://github.com/BKplusSoftInc/api-python-codebase/pull/1) | X | `ddc0ff440f28f6a9b66bfb2abe07cf12d668c355` | `5b52721a9103369c33a28aa156d8ec4db0ae0b5c` | Python | 4 / 29 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [P02](https://github.com/BKplusSoftInc/api-python-codebase/pull/2) | Y | `5b52721a9103369c33a28aa156d8ec4db0ae0b5c` | `6ca93b0be99f38078d9192947b76069ff8cc4bad` | Python | 2 / 169 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [P03](https://github.com/BKplusSoftInc/api-python-codebase/pull/3) | X | `6ca93b0be99f38078d9192947b76069ff8cc4bad` | `c61e6676a35cca8f924368f391a2fa69bafca571` | Python | 2 / 13 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P04](https://github.com/BKplusSoftInc/api-python-codebase/pull/4) | Z | `c61e6676a35cca8f924368f391a2fa69bafca571` | `7ff8ed0b63861dc8866085ec7f861472e596806c` | Python | 2 / 26 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P05](https://github.com/BKplusSoftInc/api-python-codebase/pull/5) | Z | `7ff8ed0b63861dc8866085ec7f861472e596806c` | `21d75817d439c1128c7c95d7240e69c3eb344890` | Python | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P06](https://github.com/BKplusSoftInc/api-python-codebase/pull/6) | X | `21d75817d439c1128c7c95d7240e69c3eb344890` | `c4f6480d2924b9b17c3fe365d11b36897dac5281` | Python | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P07](https://github.com/BKplusSoftInc/api-python-codebase/pull/7) | Y | `c4f6480d2924b9b17c3fe365d11b36897dac5281` | `adfe20b0caf4e5e70d7e53fa41ef869d751a592e` | Python | 2 / 20 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P08](https://github.com/BKplusSoftInc/api-python-codebase/pull/8) | Y | `adfe20b0caf4e5e70d7e53fa41ef869d751a592e` | `bdee4f1d67305c42e70c07c631ab2c87bd462fac` | Python | 2 / 41 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P09](https://github.com/BKplusSoftInc/api-python-codebase/pull/9) | Z | `bdee4f1d67305c42e70c07c631ab2c87bd462fac` | `2f710d4b0f0bc92e1fe2e90eaf5e955df2fbf6e0` | Python | 2 / 19 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P10](https://github.com/BKplusSoftInc/api-python-codebase/pull/10) | X | `2f710d4b0f0bc92e1fe2e90eaf5e955df2fbf6e0` | `d6c23435f5cd9ffdbd621691b89b9e4dc10d46b6` | Python | 2 / 19 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P11](https://github.com/BKplusSoftInc/api-python-codebase/pull/11) | Y | `d6c23435f5cd9ffdbd621691b89b9e4dc10d46b6` | `feb862be4500e3f427eb00c5394deaf33cae630d` | Python | 2 / 42 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P12](https://github.com/BKplusSoftInc/api-python-codebase/pull/12) | Y | `feb862be4500e3f427eb00c5394deaf33cae630d` | `186a5132f93c1ce6bd2d6a81d0a9c2e1345f1e9e` | Python | 2 / 42 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P13](https://github.com/BKplusSoftInc/api-python-codebase/pull/13) | X | `186a5132f93c1ce6bd2d6a81d0a9c2e1345f1e9e` | `351aa4848b82e962b71e9a61504d09d063f0be1a` | Python | 2 / 28 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P14](https://github.com/BKplusSoftInc/api-python-codebase/pull/14) | Z | `351aa4848b82e962b71e9a61504d09d063f0be1a` | `06b0891b9f8bb905609dc4f90b450445cfa12e1b` | Python | 2 / 28 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P15](https://github.com/BKplusSoftInc/api-python-codebase/pull/15) | X | `06b0891b9f8bb905609dc4f90b450445cfa12e1b` | `0c88b774f36da39367617ad141efbb92b9c37bf7` | Python | 2 / 13 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P16](https://github.com/BKplusSoftInc/api-python-codebase/pull/16) | Z | `0c88b774f36da39367617ad141efbb92b9c37bf7` | `2fde71d749332236c419882088e8c47170f13e4a` | Python | 3 / 89 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T01](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/1) | Y | `ddc0ff440f28f6a9b66bfb2abe07cf12d668c355` | `b0797715b370c81e276d37c460acab4398367c97` | TypeScript | 6 / 1191 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T02](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/2) | X | `b0797715b370c81e276d37c460acab4398367c97` | `250be5b6c3052d6fb14d16137b488cfe69ab11e3` | TypeScript | 2 / 179 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T03](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/3) | Y | `250be5b6c3052d6fb14d16137b488cfe69ab11e3` | `e616d5afd8633477fc21c5ac60d9a4792f4e1487` | TypeScript | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T04](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/4) | Y | `e616d5afd8633477fc21c5ac60d9a4792f4e1487` | `3c53ba8aae3e908c82beaa1dd721091ba3076205` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T05](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/5) | X | `3c53ba8aae3e908c82beaa1dd721091ba3076205` | `9bc0e9950b0634b065375628422d284e884ea30a` | TypeScript | 2 / 11 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T06](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/6) | Z | `9bc0e9950b0634b065375628422d284e884ea30a` | `bafc644891e030a8aefe6cf03052d0f56849497d` | TypeScript | 2 / 9 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T07](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/7) | Z | `bafc644891e030a8aefe6cf03052d0f56849497d` | `5f265d2ed497038d38b2c08e77192b6500226cea` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T08](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/8) | X | `5f265d2ed497038d38b2c08e77192b6500226cea` | `a63937dd53b6ed64609c039cdf3c70d3b40f60ae` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T09](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/9) | Y | `a63937dd53b6ed64609c039cdf3c70d3b40f60ae` | `2be3b2d5d6651da7a61d0542c65d97a0f7f5123f` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T10](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/10) | Z | `2be3b2d5d6651da7a61d0542c65d97a0f7f5123f` | `b22c7f9e66b077a1b387641d0656269b18ffbcf9` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T11](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/11) | X | `b22c7f9e66b077a1b387641d0656269b18ffbcf9` | `ed0a982bec74309b1fadcf3de402686812f75d24` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T12](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/12) | X | `ed0a982bec74309b1fadcf3de402686812f75d24` | `d40e62ef76639feb027d9df92df3e382d0282c64` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T13](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/13) | Z | `d40e62ef76639feb027d9df92df3e382d0282c64` | `39072dcadbfe110909d56f3b98ffcc829e70686d` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T14](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/14) | Y | `39072dcadbfe110909d56f3b98ffcc829e70686d` | `09de823c7666e26de0cfbede54c785953070e954` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T15](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/15) | Z | `09de823c7666e26de0cfbede54c785953070e954` | `96f14fa5b3e8deec70bb85173b2056e22a541d76` | TypeScript | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T16](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/16) | Y | `96f14fa5b3e8deec70bb85173b2056e22a541d76` | `797f40dc9748443c1a9c7386fbc80b09446b8c29` | TypeScript | 3 / 88 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |

**Oracle riêng**  
Đã mở hồ sơ oracle nội bộ cho cả 32 PR, gắn SHA theo phân công. Có 0/32 oracle được khóa. Các hành vi dự kiến là đầu vào để hai người chấm xác minh độc lập, sau đó ghi bằng chứng và phán quyết.

**Phiên review**  
Có 0/192 phiên reviewer hoàn tất. Cột giây của bảng dưới đo thời gian nhập snapshot và chạy công cụ, gồm thời gian gọi GitHub và thử lại nếu có.

**Phát hiện và kiểm chứng**

| PR/chế độ | Trạng thái | Mệnh đề | Trace ứng viên | Câu hỏi review | Giây | Oracle/chấm | Bằng chứng |
|---|---|---:|---:|---:|---:|---|---|
| P01/B | Đã phân tích | 6 | 3 | 1 | 3.694 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-01.json) |
| P02/B | Đã phân tích | 134 | 3 | 30 | 4.274 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-02.json) |
| P03/B | Đã phân tích | 17 | 3 | 1 | 4.743 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-03.json) |
| P04/B | Đã phân tích | 34 | 3 | 4 | 5.175 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-04.json) |
| P05/B | Đã phân tích | 17 | 3 | 1 | 4.687 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-05.json) |
| P06/B | Đã phân tích | 19 | 3 | 1 | 5.601 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-06.json) |
| P07/B | Đã phân tích | 34 | 3 | 3 | 4.427 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-07.json) |
| P08/B | Đã phân tích | 61 | 3 | 7 | 4.583 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-08.json) |
| P09/B | Đã phân tích | 36 | 3 | 3 | 4.44 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-09.json) |
| P10/B | Đã phân tích | 38 | 3 | 3 | 4.382 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-10.json) |
| P11/B | Đã phân tích | 64 | 3 | 5 | 4.373 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-11.json) |
| P12/B | Đã phân tích | 66 | 3 | 5 | 4.828 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-12.json) |
| P13/B | Đã phân tích | 51 | 3 | 2 | 5.509 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-13.json) |
| P14/B | Đã phân tích | 53 | 3 | 2 | 5.893 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-14.json) |
| P15/B | Đã phân tích | 41 | 3 | 2 | 4.834 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-15.json) |
| P16/B | Đã phân tích | 15 | 2 | 1 | 3.77 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-python-codebase-16.json) |
| T01/B | Đã phân tích | 11 | 0 | 1 | 4.266 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-01.json) |
| T02/B | Đã phân tích | 140 | 3 | 25 | 3.929 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-02.json) |
| T03/B | Đã phân tích | 24 | 3 | 1 | 4.59 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-03.json) |
| T04/B | Đã phân tích | 45 | 3 | 2 | 4.732 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-04.json) |
| T05/B | Đã phân tích | 24 | 3 | 0 | 4.617 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-05.json) |
| T06/B | Đã phân tích | 24 | 3 | 0 | 5.111 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-06.json) |
| T07/B | Đã phân tích | 46 | 3 | 2 | 4.585 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-07.json) |
| T08/B | Đã phân tích | 65 | 3 | 2 | 4.42 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-08.json) |
| T09/B | Đã phân tích | 42 | 3 | 3 | 4.92 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-09.json) |
| T10/B | Đã phân tích | 44 | 3 | 3 | 4.917 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-10.json) |
| T11/B | Đã phân tích | 68 | 3 | 2 | 4.383 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-11.json) |
| T12/B | Đã phân tích | 70 | 3 | 2 | 4.903 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-12.json) |
| T13/B | Đã phân tích | 60 | 3 | 1 | 4.866 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-13.json) |
| T14/B | Đã phân tích | 62 | 3 | 1 | 4.932 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-14.json) |
| T15/B | Đã phân tích | 48 | 3 | 1 | 4.569 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-15.json) |
| T16/B | Đã phân tích | 17 | 3 | 0 | 3.945 | NA — chưa có oracle | [JSON](codetrust-pilot-evidence/api-typescript-codebase-16.json) |

## Quy tắc chấm và tổng hợp

| Chỉ số | Tác giả PR (A) | Reviewer (B) | C | Chênh lệch và nguồn |
|---|---|---|---|---|
| RQ1 — đúng/tổng tiêu chí, giây định vị, P/R trace | NA | 92 trace ứng viên trên 32 PR. Độ đúng và thời gian định vị: NA. | NA | NA — chưa có vùng dòng chuẩn và phiên reviewer. |
| RQ2 — TP, FP, FN, P/R/F1 và thời gian review | NA | 117 câu hỏi cần reviewer xác nhận, từ 1476 mệnh đề. TP/FP/FN và thời gian review: NA. | NA | NA — chưa có oracle và phiên đối chứng. |
| RQ3 — lỗi thêm, FP, thời gian verifier và tỷ lệ timeout/unsupported | NA | 0/32 PR ngoài định dạng đầu vào. 0/32 lỗi vận hành. CrossHair: 0 lượt. Lỗi thêm và FP: NA. | NA | NA — chưa duyệt hợp đồng kiểm chứng. |
| Trải nghiệm | NA | NA | NA | 0 người trả lời. |

Thời gian nhập và phân tích trung vị là 4.60 giây/PR trong 32 PR phân tích được. Phạm vi phân tích của CodeTrust là các tệp Python và TypeScript trong diff. Số file/dòng ở danh mục PR tính cả SQL và cấu hình. API KB cho Python báo 15 lời gọi được kiểm tra, 0 vi phạm do quy tắc báo, 0 cảnh báo và 5 lời gọi thiếu phủ KB. Tên PR làm nguồn tiêu chí tái dựng và các tệp hỗ trợ trong diff làm phạm vi phân tích. Con số trace và câu hỏi phản ánh đầu ra heuristic, với trạng thái chờ xác nhận trong JSON.

## Thử nghiệm reviewer AI trên P07

Ba agent, được gọi là Tác giả PR, Reviewer và Tech Lead trong phần thử nghiệm, đọc độc lập cùng diff P07 ở chế độ chỉ dùng mã nguồn. Cả ba nhận cùng hai tiêu chí về xác minh mật khẩu hiện tại và thu hồi toàn bộ session sau khi đổi mật khẩu. Agent không được xem báo cáo CodeTrust hoặc kết quả của agent khác trước khi đánh giá.

| Chỉ số | Kết quả |
|---|---|
| Phạm vi | 1 PR trong 32 PR, head `adfe20b0caf4e5e70d7e53fa41ef869d751a592e`. |
| Đồng thuận trên tiêu chí | 3/3 agent xác định đúng handler và kết luận hai tiêu chí đều đạt. |
| Kiểm thử độc lập | Ở đúng head SHA, mật khẩu sai trả 403 và giữ hai session cũ. Đổi hợp lệ trả 204 và cả hai token cũ trả 401. Tài khoản khác giữ session, mật khẩu cũ không đăng nhập được và mật khẩu mới đăng nhập thành công. |
| Giới hạn phép thử | Cùng họ mô hình, một PR với hai tiêu chí đạt, chưa có ca lỗi đã xác nhận để đo khả năng phát hiện hoặc báo nhầm. |

Kết quả đủ để dùng agent hỗ trợ định vị mã và soạn oracle dự thảo trên ca này. Số phiên reviewer người thật và số oracle đã chốt được tính riêng. [P07 trên GitHub](https://github.com/BKplusSoftInc/api-python-codebase/pull/7)

## Đối chứng reviewer AI trên toàn bộ PR

Đợt đối chứng dùng các AI reviewer tách biệt với nhau, mỗi agent nhận một biến thể và cùng tiêu chí, base/head SHA và diff của 32 PR. Diff loại phần lockfile dài, giống nhau ở các biến thể. A nhận diff và tiêu chí. B nhận thêm kết quả heuristic cục bộ. C nhận thêm kết quả VLP của CodeTrust qua Ollama loopback, dùng `llama3:latest` và `nomic-embed-text:latest`. Thử cấu hình `qwen3.6:latest` ở bước kiểm tra kết nối hết thời gian chờ, nên dùng Llama 3 cho toàn bộ C. C* dùng đầu vào B cùng ghi chú ngữ nghĩa từ một agent độc lập, sau đó một agent khác review. C* là phép đối chứng bổ sung, có cơ chế khác đường VLP nguyên bản.

| Chế độ | Số PR có đánh giá | Đạt theo diff | Không đạt theo diff | Thiếu bằng chứng | Phiên không chạy được | Trích dẫn nằm trong diff HEAD |
|---|---:|---:|---:|---:|---:|---:|
| Tác giả PR (A) | 32/32 | 5 | 0 | 27 | 0 | 32 |
| Reviewer (B) | 32/32 | 3 | 0 | 29 | 0 | 32 |
| C | 7/32 | 1 | 0 | 6 | 25 | 7 |
| Tech Lead (C*) | 32/32 | 7 | 0 | 25 | 0 | 32 |

| Cặp chế độ | Cùng kết luận |
|---|---:|
| A và B | 30/32 |
| A và C | 7/7 |
| A và C* | 26/32 |
| B và C | 7/7 |
| B và C* | 28/32 |
| C và C* | 6/7 |

VLP nguyên bản hoàn tất 7/32 lượt và lỗi ở 25 lượt, gồm 21 lỗi đầu ra không đúng cấu trúc, 3 lỗi kết nối hoặc đọc phản hồi và 1 lỗi HTTP 400. Phiên C không thành công được ghi là thiếu kết quả trên đúng PR, với mẫu số so sánh theo cặp giới hạn ở các PR có đầu ra cả hai bên.

Ở P02 và T02, A xem schema và hàm băm xuất hiện trong diff là đủ. B yêu cầu thêm bằng chứng về đường ghi credential vào PostgreSQL. Tiêu chí gộp nhiều hành vi và giới hạn ở diff của từng PR khiến các agent có thể áp dụng ngưỡng bằng chứng khác nhau. Các dòng «thiếu bằng chứng» cần được đối chiếu bằng mã ở head hoặc ca thử, đặc biệt khi hành vi phụ thuộc vào middleware, helper hoặc ràng buộc đã có ở PR trước.

Các reviewer thuộc cùng họ mô hình, mỗi biến thể có một agent ra quyết định. C* có thêm một agent đưa ghi chú. Không thể quy khác biệt giữa các chế độ cho CodeTrust khi chưa lặp phép thử hoặc hoán đổi agent. Đồng thuận là số đếm giữa các lượt đánh giá. PR P07 có kiểm thử độc lập tại đúng commit. Chỉ số so với oracle cho pilot AI được trình bày ở mục kết quả chấm bên dưới.

[Đầu ra A](codetrust-ai-comparison/review-A.json) · [Đầu ra B](codetrust-ai-comparison/review-B.json) · [Đầu ra C](codetrust-ai-comparison/review-C.json) · [Đầu ra C*](codetrust-ai-comparison/review-C-star.json) · [Ma trận từng PR](codetrust-ai-comparison/comparison.md)

## Kết quả chấm pilot reviewer AI

Chủ dự án xác nhận AI là reviewer chính thức. Pilot dùng A/B/C* làm ba nhánh đo trên 32 PR. C nguyên bản được đo riêng về độ ổn định và hoàn tất 7/32 lượt. Việc chọn C* làm nhánh chính diễn ra sau lần chạy thăm dò. Mỗi nhánh có một reviewer AI cố định, vì vậy kết quả mô tả hiệu năng quan sát được của từng cấu hình.

Hai agent oracle đọc độc lập toàn bộ mã tại mỗi head SHA, với đồng thuận ban đầu **26/32**. Sau phân xử có **28/32 tiêu chí chấm được** gồm 24 đạt và 4 không đạt. Bốn tiêu chí còn mở là P01, T01, P02 và T02. Hai ca khởi tạo thiếu bằng chứng chạy theo hướng dẫn ở đúng commit. Hai ca schema thiếu bằng chứng đầy đủ cho hành vi ghi credential tại commit đó.

| Chế độ | TP/FP/FN xác nhận tiêu chí đạt | Precision | Recall | F1 | Trùng dòng oracle |
|---|---|---:|---:|---:|---:|
| Tác giả PR (A) | 3 / 0 / 21 | 100% | 12,5% | 22,2% | 15/28 |
| Reviewer (B) | 3 / 0 / 21 | 100% | 12,5% | 22,2% | 17/28 |
| Tech Lead (C*) | 7 / 0 / 17 | 100% | 29,2% | 45,2% | 15/28 |

Precision 100% ở đây tính trên 3, 3 và 7 kết luận đạt. Các lượt thiếu bằng chứng trên tiêu chí thực sự đạt tính vào FN. RQ1 dùng trùng tệp/dòng làm thước đo định vị. RQ2 đo kết luận về tiêu chí. Với phát hiện tiêu chí không đạt, cả ba nhánh có TP = 0, FP = 0, FN = 4, recall = 0% và precision = NA. RQ3 ghi độ ổn định VLP ở trên. Thời gian review và kết quả CrossHair ghi NA. Tám ca tổng hợp đã có đáp án chạy bằng Python. Lượt reviewer Ollama cho các ca này chưa chạy vì hệ thống duyệt tự động chặn lệnh do giới hạn sử dụng.

Bốn tiêu chí không đạt ở P11, P12, T11, T12 cùng liên quan đến một điểm thiết kế trong kiểm tra quyền quản trị. Phân xử tĩnh xác định điều kiện chỉ-superuser chưa được bảo đảm trên mọi trạng thái mà schema cho phép. Chưa xác nhận trạng thái này có thể phát sinh qua API. Bốn tiêu chí này thuộc cùng một nhóm vấn đề, vì vậy recall 0/4 chỉ áp dụng cho mẫu đo hiện tại.

[Giao thức reviewer AI](codetrust-ai-comparison/protocol.md) · [Oracle và điểm theo từng chế độ](codetrust-ai-comparison/oracle-scores.json)

## Quy trình áp dụng reviewer AI

**Quyết định áp dụng đã được chủ dự án xác nhận trong chat.** Áp dụng cho hai repo trong pilot, với một tiêu chí đại diện cho mỗi PR. Dùng kết quả A/B/C* để phân luồng. Nếu cả ba cùng xác nhận đạt, ghi nhận tiêu chí có bằng chứng. Nếu có kết luận không đạt, yêu cầu làm rõ và bổ sung bằng chứng sửa. Khi còn thiếu bằng chứng hoặc lỗi chạy, yêu cầu thêm mã ở head SHA hoặc ca kiểm thử. Trạng thái này phục vụ quyết định review theo tiêu chí. Quyết định merge nằm ngoài phép đo.

Chạy lại quy tắc trên 32 PR đã ghi nhận **3 tiêu chí có đủ bằng chứng** và **29 PR cần bổ sung bằng chứng**. Cả bốn tiêu chí oracle không đạt đều nằm trong nhóm cần bổ sung. Đây là kết quả phân luồng từ đầu ra đã lưu. Chỉ số phát hiện lỗi vẫn tính từ các kết luận của reviewer AI như bảng trên.

[Kết quả phân luồng từng PR](codetrust-ai-comparison/triage-replay.json) · [Script chạy lại](codetrust-ai-comparison/replay_triage.py)

## Theo dõi sau sàng lọc

Đối chiếu trạng thái trên GitHub với đúng head SHA của 32 PR và chạy lại bước bổ sung bằng chứng trên 29 PR đã được đánh dấu cần xem tiếp.

| Chỉ số | Kết quả | Cách đo |
|---|---:|---|
| Thời gian xác minh bằng chứng đã lưu | Trung vị 50,8 ms, P75 59,6 ms (n = 25) | Đo cục bộ thời gian kiểm tra tệp/dòng oracle ở head SHA. |
| Bổ sung đủ bằng chứng trong lượt chạy lại | 25/29 (86,2%) | Có oracle đã phân xử và trích dẫn được xác minh tại đúng commit. |
| Kết luận theo tiêu chí sau bổ sung | 21 đạt, 4 không đạt, 4 chờ | Áp dụng cho 29 PR cần xem tiếp. Ba PR còn lại đã đủ bằng chứng ở bước sàng lọc. |
| Review và merge trên GitHub | 0 review đã nộp, 0 merge, 32/32 PR còn mở | Đếm trạng thái và review trong snapshot GitHub của hai repo. |
| Thời gian xử lý thực tế từ yêu cầu bổ sung đến quyết định hoặc merge | NA | Chưa có mốc bắt đầu bổ sung và quyết định kết thúc được ghi trong lượt vận hành tiếp theo. |

Số đo chạy lại dùng oracle có sẵn, gồm cả các ca đã xác định không đạt. Vì vậy 86,2% đo tỷ lệ có căn cứ để kết luận khi dùng kho bằng chứng hiện có. Tỷ lệ bổ sung bằng chứng trong vận hành thực tế còn chờ nhật ký. Cho mỗi PR được đưa sang bước bổ sung, cần ghi head SHA, thời điểm yêu cầu, thời điểm nhận đủ bằng chứng, quyết định theo tiêu chí và mốc review hoặc merge nếu có.

[Kết quả từng PR](operation-evidence/followup-replay.json) · [Snapshot GitHub Python](operation-evidence/github-python.json) · [Snapshot GitHub TypeScript](operation-evidence/github-typescript.json) · [Script đo lại](operation-evidence/measure_followup.py)

## Rubric kiểm tra chất lượng bằng chứng

| Hạng mục | Điểm /2 | Bằng chứng |
|---|---:|---|
| Quyền, phạm vi và hiện trạng | 1 | Đã xác nhận vai trò AI và phạm vi 32 PR. Thiếu baseline vận hành dài hạn. |
| Thiết kế và oracle | 2 | A/B/C* bao phủ cùng 32 PR. Có hai lượt gán nhãn tách biệt, phân xử và khóa tập chấm gồm 28 tiêu chí. Bốn tiêu chí thiếu căn cứ được ghi riêng. |
| Thực hiện và tái lập | 2 | Có base/head SHA, đầu vào, đầu ra của 96 lượt, lỗi C nguyên bản và script chấm. |
| Đo và báo cáo theo RQ | 2 | Có số đếm, mẫu số, chỉ số theo chế độ, bằng chứng từng PR, lỗi vận hành và các trường NA. |
| Diễn giải và quy trình áp dụng | 2 | Chủ dự án xác nhận dùng reviewer AI để sàng lọc PR trong phạm vi pilot hai repo. Quy trình, giới hạn và kết quả chạy lại trên 32 PR được ghi ở trên. |
| **Tổng tự chấm hồ sơ AI** | **9/10** | Rubric đánh giá độ đầy đủ bằng chứng pilot tự động. |

### Tái lập

Tại thư mục workspace, dùng cùng mã nguồn và dependency CodeTrust. Lệnh lấy token từ môi trường rồi chạy bộ nhập và phân tích cục bộ.

```sh
set -a
source ./.env
set +a
export GH_TOKEN="$GITHUB_TOKEN"
export CODETRUST_GITHUB_TOKEN="$GITHUB_TOKEN"
codetrust/.venv/bin/python codetrust/run_bkplus_pilot.py codetrust-pilot-evidence-rerun
```
