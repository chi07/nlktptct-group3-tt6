# Phiếu thu thập và chấm pilot CodeTrust tại BKplusSoft

**BKPLUS-20261208-B · 08/12/2026 · Phân tích tĩnh cục bộ**

## Tóm tắt kết quả

CodeTrust phân tích thành công **32/32 pull request**, với thời gian nhập và phân tích trung vị **4,60 giây/PR**. Cả 32 lượt đều có bằng chứng gắn với commit trên GitHub.

| Kho | PR phân tích | Mệnh đề | Liên kết truy vết ứng viên | Câu hỏi cần review | Trung vị mỗi PR |
|---|---:|---:|---:|---:|---:|
| Python | 16/16 | 686 | 47 | 71 | 4,64 giây |
| TypeScript | 16/16 | 790 | 45 | 46 | 4,60 giây |
| **Tổng** | **32/32** | **1.476** | **92** | **117** | **4,60 giây** |

> **Hồ sơ pilot đạt 6/10 theo rubric tự chấm.** Hạng mục tái lập đạt 2/2 nhờ có SHA, cấu hình, trạng thái và tệp kết quả từng PR. Độ chính xác của 92 liên kết và 117 câu hỏi vẫn cần reviewer đối chiếu với bộ đáp án chuẩn (oracle).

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

Giữ thiết kế phân công R01–R06 và X/Y/Z của [mẫu pilot](bkplussoft_pilot_template.md) cho phiên đo với người tham gia. Đợt kỹ thuật này chạy B trên toàn bộ 32 PR. Bộ X/Y/Z, reviewer, thứ tự lượt và đo giới hạn 15 phút: NA — chưa phân công hoặc chạy phiên review.

## Biểu mẫu dữ liệu

**Danh mục PR**

| PR ID | Bộ | Base SHA | Head SHA | Ngôn ngữ | Số file/dòng | Nguồn tiêu chí | Phạm vi AI và nguồn xác nhận | Trạng thái cấp quyền |
|---|---|---|---|---|---|---|---|---|
| [P01](https://github.com/BKplusSoftInc/api-python-codebase/pull/1) | NA | `ddc0ff440f28f6a9b66bfb2abe07cf12d668c355` | `5b52721a9103369c33a28aa156d8ec4db0ae0b5c` | Python | 4 / 29 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [P02](https://github.com/BKplusSoftInc/api-python-codebase/pull/2) | NA | `5b52721a9103369c33a28aa156d8ec4db0ae0b5c` | `6ca93b0be99f38078d9192947b76069ff8cc4bad` | Python | 2 / 169 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [P03](https://github.com/BKplusSoftInc/api-python-codebase/pull/3) | NA | `6ca93b0be99f38078d9192947b76069ff8cc4bad` | `c61e6676a35cca8f924368f391a2fa69bafca571` | Python | 2 / 13 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P04](https://github.com/BKplusSoftInc/api-python-codebase/pull/4) | NA | `c61e6676a35cca8f924368f391a2fa69bafca571` | `7ff8ed0b63861dc8866085ec7f861472e596806c` | Python | 2 / 26 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P05](https://github.com/BKplusSoftInc/api-python-codebase/pull/5) | NA | `7ff8ed0b63861dc8866085ec7f861472e596806c` | `21d75817d439c1128c7c95d7240e69c3eb344890` | Python | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P06](https://github.com/BKplusSoftInc/api-python-codebase/pull/6) | NA | `21d75817d439c1128c7c95d7240e69c3eb344890` | `c4f6480d2924b9b17c3fe365d11b36897dac5281` | Python | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P07](https://github.com/BKplusSoftInc/api-python-codebase/pull/7) | NA | `c4f6480d2924b9b17c3fe365d11b36897dac5281` | `adfe20b0caf4e5e70d7e53fa41ef869d751a592e` | Python | 2 / 20 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P08](https://github.com/BKplusSoftInc/api-python-codebase/pull/8) | NA | `adfe20b0caf4e5e70d7e53fa41ef869d751a592e` | `bdee4f1d67305c42e70c07c631ab2c87bd462fac` | Python | 2 / 41 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P09](https://github.com/BKplusSoftInc/api-python-codebase/pull/9) | NA | `bdee4f1d67305c42e70c07c631ab2c87bd462fac` | `2f710d4b0f0bc92e1fe2e90eaf5e955df2fbf6e0` | Python | 2 / 19 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P10](https://github.com/BKplusSoftInc/api-python-codebase/pull/10) | NA | `2f710d4b0f0bc92e1fe2e90eaf5e955df2fbf6e0` | `d6c23435f5cd9ffdbd621691b89b9e4dc10d46b6` | Python | 2 / 19 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P11](https://github.com/BKplusSoftInc/api-python-codebase/pull/11) | NA | `d6c23435f5cd9ffdbd621691b89b9e4dc10d46b6` | `feb862be4500e3f427eb00c5394deaf33cae630d` | Python | 2 / 42 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P12](https://github.com/BKplusSoftInc/api-python-codebase/pull/12) | NA | `feb862be4500e3f427eb00c5394deaf33cae630d` | `186a5132f93c1ce6bd2d6a81d0a9c2e1345f1e9e` | Python | 2 / 42 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P13](https://github.com/BKplusSoftInc/api-python-codebase/pull/13) | NA | `186a5132f93c1ce6bd2d6a81d0a9c2e1345f1e9e` | `351aa4848b82e962b71e9a61504d09d063f0be1a` | Python | 2 / 28 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P14](https://github.com/BKplusSoftInc/api-python-codebase/pull/14) | NA | `351aa4848b82e962b71e9a61504d09d063f0be1a` | `06b0891b9f8bb905609dc4f90b450445cfa12e1b` | Python | 2 / 28 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P15](https://github.com/BKplusSoftInc/api-python-codebase/pull/15) | NA | `06b0891b9f8bb905609dc4f90b450445cfa12e1b` | `0c88b774f36da39367617ad141efbb92b9c37bf7` | Python | 2 / 13 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [P16](https://github.com/BKplusSoftInc/api-python-codebase/pull/16) | NA | `0c88b774f36da39367617ad141efbb92b9c37bf7` | `2fde71d749332236c419882088e8c47170f13e4a` | Python | 3 / 89 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T01](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/1) | NA | `ddc0ff440f28f6a9b66bfb2abe07cf12d668c355` | `b0797715b370c81e276d37c460acab4398367c97` | TypeScript | 6 / 1191 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T02](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/2) | NA | `b0797715b370c81e276d37c460acab4398367c97` | `250be5b6c3052d6fb14d16137b488cfe69ab11e3` | TypeScript | 2 / 179 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |
| [T03](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/3) | NA | `250be5b6c3052d6fb14d16137b488cfe69ab11e3` | `e616d5afd8633477fc21c5ac60d9a4792f4e1487` | TypeScript | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T04](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/4) | NA | `e616d5afd8633477fc21c5ac60d9a4792f4e1487` | `3c53ba8aae3e908c82beaa1dd721091ba3076205` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T05](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/5) | NA | `3c53ba8aae3e908c82beaa1dd721091ba3076205` | `9bc0e9950b0634b065375628422d284e884ea30a` | TypeScript | 2 / 11 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T06](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/6) | NA | `9bc0e9950b0634b065375628422d284e884ea30a` | `bafc644891e030a8aefe6cf03052d0f56849497d` | TypeScript | 2 / 9 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T07](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/7) | NA | `bafc644891e030a8aefe6cf03052d0f56849497d` | `5f265d2ed497038d38b2c08e77192b6500226cea` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T08](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/8) | NA | `5f265d2ed497038d38b2c08e77192b6500226cea` | `a63937dd53b6ed64609c039cdf3c70d3b40f60ae` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T09](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/9) | NA | `a63937dd53b6ed64609c039cdf3c70d3b40f60ae` | `2be3b2d5d6651da7a61d0542c65d97a0f7f5123f` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T10](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/10) | NA | `2be3b2d5d6651da7a61d0542c65d97a0f7f5123f` | `b22c7f9e66b077a1b387641d0656269b18ffbcf9` | TypeScript | 2 / 18 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T11](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/11) | NA | `b22c7f9e66b077a1b387641d0656269b18ffbcf9` | `ed0a982bec74309b1fadcf3de402686812f75d24` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T12](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/12) | NA | `ed0a982bec74309b1fadcf3de402686812f75d24` | `d40e62ef76639feb027d9df92df3e382d0282c64` | TypeScript | 2 / 30 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T13](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/13) | NA | `d40e62ef76639feb027d9df92df3e382d0282c64` | `39072dcadbfe110909d56f3b98ffcc829e70686d` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T14](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/14) | NA | `39072dcadbfe110909d56f3b98ffcc829e70686d` | `09de823c7666e26de0cfbede54c785953070e954` | TypeScript | 2 / 23 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T15](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/15) | NA | `09de823c7666e26de0cfbede54c785953070e954` | `96f14fa5b3e8deec70bb85173b2056e22a541d76` | TypeScript | 2 / 12 | Tên PR, tiêu chí tái dựng | 2 tệp Codex tạo | Đọc được qua GitHub API |
| [T16](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/16) | NA | `96f14fa5b3e8deec70bb85173b2056e22a541d76` | `797f40dc9748443c1a9c7386fbc80b09446b8c29` | TypeScript | 3 / 88 | Tên PR, tiêu chí tái dựng | 1 tệp Codex tạo | Đọc được qua GitHub API |

**Oracle riêng**  
NA — chưa gán nhãn độc lập và chưa có phán quyết sạch/lỗi.

**Phiên review**  
NA — không có phiên reviewer × PR. Cột giây của bảng dưới đo thời gian nhập snapshot và chạy công cụ, gồm thời gian gọi GitHub và thử lại nếu có.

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

| Chỉ số | A | B | C | Chênh lệch và nguồn |
|---|---|---|---|---|
| RQ1 — đúng/tổng tiêu chí, giây định vị, P/R trace | NA | 92 trace ứng viên trên 32 PR. Độ đúng và thời gian định vị: NA. | NA | NA — chưa có vùng dòng chuẩn và phiên reviewer. |
| RQ2 — TP, FP, FN, P/R/F1 và thời gian review | NA | 117 câu hỏi cần reviewer xác nhận, từ 1476 mệnh đề. TP/FP/FN và thời gian review: NA. | NA | NA — chưa có oracle và phiên đối chứng. |
| RQ3 — lỗi thêm, FP, thời gian verifier và tỷ lệ timeout/unsupported | NA | 0/32 PR ngoài định dạng đầu vào. 0/32 lỗi vận hành. CrossHair: 0 lượt. Lỗi thêm và FP: NA. | NA | NA — chưa duyệt hợp đồng kiểm chứng. |
| Trải nghiệm | NA | NA | NA | 0 người trả lời. |

Thời gian nhập và phân tích trung vị là 4.60 giây/PR trong 32 PR phân tích được. Phạm vi phân tích của CodeTrust là các tệp Python và TypeScript trong diff. Số file/dòng ở danh mục PR tính cả SQL và cấu hình. API KB cho Python báo 15 lời gọi được kiểm tra, 0 vi phạm do quy tắc báo, 0 cảnh báo và 5 lời gọi thiếu phủ KB. Tên PR làm nguồn tiêu chí tái dựng và các tệp hỗ trợ trong diff làm phạm vi phân tích. Con số trace và câu hỏi phản ánh đầu ra heuristic, với trạng thái chờ xác nhận trong JSON.

## Rubric kiểm tra chất lượng bằng chứng

| Mục | Điểm /2 | Bằng chứng |
|---|---:|---|
| Quyền, phạm vi và hiện trạng | 1 | Có phạm vi theo yêu cầu và danh mục GitHub. Chưa có baseline dài hạn, đồng ý tham gia hoặc AS-IS đã xác nhận. |
| Thiết kế và oracle | 1 | Có thiết kế phân công trong mẫu. Chưa khóa mẫu X/Y/Z hoặc tạo oracle. |
| Thực hiện và tái lập | 2 | Có SHA từng PR, hash công cụ, trạng thái và JSON từng phiên phân tích. |
| Đo và báo cáo theo RQ | 1 | Có mẫu số và bằng chứng kỹ thuật. Chưa đo chênh lệch A/B/C. |
| Diễn giải và TO-BE | 1 | Có giới hạn và quy trình đề xuất. Chưa có quyết định áp dụng hoặc xác nhận từ điều phối viên. |
| **Tổng tự chấm** | **6/10** | Chấm độ đầy đủ của hồ sơ pilot theo mẫu. |

### Bằng chứng cần bổ sung để đạt trọn điểm rubric

| Hạng mục | Phần chứng cứ còn thiếu |
|---|---|
| Quyền, phạm vi và hiện trạng | Xác nhận quy trình AS-IS, thu baseline có nguồn và ghi nhận đồng ý tham gia. |
| Thiết kế và oracle | Khóa mẫu X/Y/Z và lập bộ đáp án với hai lượt gán nhãn độc lập trước khi phân xử. |
| Đo và báo cáo theo RQ | Chạy phiên A/B/C, ghi thời gian review và đối chiếu đầu ra với oracle để tính TP, FP, FN. |
| Diễn giải và TO-BE | Ghi quyết định về phạm vi áp dụng, điều kiện và người xác nhận. |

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
