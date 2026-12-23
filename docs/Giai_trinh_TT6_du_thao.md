# DỰ THẢO — Giải trình và đính chính việc sử dụng hồ sơ RV 48 phiên

**Bản để người phụ trách rà và hoàn thiện; chưa ký, chưa gửi.** Các ô `[ĐIỀN ...]` phải do người có thông tin trực tiếp hoàn thành. Không dùng bản nháp làm xác nhận của BKplusSoft hoặc bằng chứng có reviewer người tham gia.

**Nhóm:** 03 — TT6 CodeTrust, học phần IT5440.  
**Người lập:** [ĐIỀN họ tên, phần việc trực tiếp phụ trách].  
**Người rà nội dung:** [ĐIỀN họ tên, phạm vi đã đối chiếu].  
**Ngày lập và phiên bản:** [ĐIỀN ngày thực tế, mã phiên bản/commit].

Kính gửi Thầy phụ trách học phần IT5440,

Nhóm xin giải trình và đính chính việc sử dụng bộ hồ sơ `Codetrust_RQ3` (sau đây gọi là bộ RV). Bản trước đã dùng các số tính từ hồ sơ này để trình bày tác động lên người rà soát. Phần mô tả nguồn và việc đối chiếu với giao thức đã đăng ký chưa đầy đủ. Bộ hồ sơ dùng để lập bản nháp này chưa đủ bằng chứng để xác nhận các dòng CSV tương ứng với hoạt động của reviewer người trong quy trình thực tế.

Nhóm đã rút các ước lượng tác động lên thời gian, recall của người rà soát và thay đổi quyết định của người dùng dựa trên bộ RV khỏi phần kết quả và kết luận chính. Bộ RV được trình bày ở Phụ lục B.1 với phạm vi “dữ liệu kịch bản dùng để thử bộ chấm”. Chưa có dữ liệu xác thực để đo tác động của CodeTrust lên thời gian và quyết định của người rà soát.

## 1. Phạm vi bộ hồ sơ và nguồn chứng cứ

Bộ RV được kết quả đối chiếu lưu mô tả gồm 48 mã phiên trên 12 PR Python và 120 dòng tiêu chí. Bộ này khác với panel agent AI trong `Experiments/agent_panel/`, dù panel cũng có 48 phiên. Các số ở mục 2–5 dưới đây được dẫn từ bản góp ý, bản giải trình trước và `Experiments/scenario_audit.json`; chúng không phải một lần chấm mới của bản nháp này. Tại workspace dùng để lập bản nháp, CSV RV gốc chưa hiện diện nên chưa chạy lại được `Experiments/replay_scenario.py --check`.

Tình trạng chứng cứ kèm theo: [ĐIỀN danh sách đã trực tiếp kiểm tra, hoặc ghi “chưa có chứng cứ bổ sung”]. Mọi phản hồi thu được sau này sẽ được dẫn theo mã minh chứng, người xác nhận và ngày thực tế.

## 2. Mô tả “kịch bản giả định” và việc bàn giao

Bản góp ý và bản giải trình trước ghi rằng phần đầu `tinh_ket_qua.py` mô tả CSV là đầu vào của kịch bản giả định, còn tiêu đề trong `ReportCodeTrust.pdf` nhắc đến kịch bản thực nghiệm. Chỉ từ cách mô tả này chưa xác định được ai tạo dữ liệu, ngày tạo, người bàn giao hoặc dữ liệu có phát sinh từ hoạt động người dùng hay không.

Thông tin người phụ trách đã xác minh: [ĐIỀN người viết mô tả, người tạo dữ liệu, người gửi/nhận, ngày và kênh bàn giao; dẫn mã minh chứng. Nếu chưa có, ghi rõ từng trường chưa xác minh].

Với chứng cứ hiện có, nhóm không dùng bộ RV để xác nhận đã triển khai pilot có người thật. Việc lưu bộ RV như kịch bản thử bộ chấm là giới hạn sử dụng trong báo cáo hiện tại, không thay cho kết luận về nguồn gốc của dữ liệu.

## 3. Giờ bắt đầu và thời điểm khóa nhãn

Theo kết quả đối chiếu lưu, giờ bắt đầu của cả 48 mã phiên trùng giờ trong bảng phân công đến từng giây; trong 18 khoảng giữa các lần khóa nhãn liền nhau theo từng PR, 17 khoảng là 181 giây và một khoảng là 3.419 giây. Các trường thời gian trong CSV chưa đủ phân biệt giờ hẹn, giờ được điền theo lịch và thời điểm phát sinh thao tác thực tế.

Kết quả xác minh cơ chế ghi giờ: [ĐIỀN trường nào do ai/công cụ nào ghi, múi giờ, thời điểm xuất, mã log và người xác nhận; hoặc ghi “chưa xác minh được cơ chế ghi giờ”]. Nhóm chưa sử dụng các mốc này làm bằng chứng độc lập rằng 48 phiên người đã diễn ra.

## 4. Trình tự tổ chức ngày 15/12 và cách chọn PR

Bản giải trình trước dẫn mốc 09:03:02 ngày 15/12 trong lịch phiên đầu. Phiếu cùng ngày có nội dung đề nghị bố trí reviewer và PR. Ngày ký và giờ ghi trong lịch chưa đủ xác định thứ tự bố trí, ký phiếu và hoạt động thực tế.

Trình tự đã xác minh: [ĐIỀN từng sự kiện có chứng cứ: thời điểm và múi giờ, nội dung, người phụ trách, mã minh chứng. Nếu chưa có, ghi “chưa xác minh được trình tự”]. Đầu mối doanh nghiệp có thể xác nhận: [ĐIỀN người/chức vụ đã đồng ý làm đầu mối, hoặc “chưa xác nhận”].

Theo nội dung góp ý và giải trình trước, 12 PR đều có tiêu chí cùng họ tính số dư; ví dụ PR `!1847` có mã ticket `BKPLUS-OPS-318` trong PDF và `CTX-OPS-318` trong CSV. Chưa có hồ sơ đủ để kết luận đây là các PR được chọn từ quy trình thường kỳ theo giao thức.

Thông tin chọn mẫu và ánh xạ ticket: [ĐIỀN người chọn, nguồn chọn, thời điểm chọn, liên kết PR/ticket, base/head SHA, tiêu chí gốc, giải thích mã khác nhau và mã minh chứng; hoặc ghi các mục chưa xác minh]. Nhóm không coi sự giống nhau về tên mã hoặc nội dung là bằng chứng hai ticket là một.

## 5. Sai lệch giao thức và kết quả chấm lại được lưu

Bản trước dùng `tinh_ket_qua.py` đi kèm CSV. Giao thức ngày 14/12 đăng ký bộ chấm hiện nằm tại `Experiments/score_human_pilot.py`. Khác biệt quan trọng là script đi kèm chọn phiên B chính theo giờ bắt đầu, còn giao thức đăng ký chọn theo thứ tự phân công nhỏ nhất, hòa thì xét mã reviewer, và không thay phiên thiếu dữ liệu bằng phiên khác. Mã rà soát hiện tại nằm tại `Experiments/replay_scenario.py` và gọi trực tiếp bộ chấm đăng ký.

Người quyết định, thời điểm và lý do sử dụng script khác: [ĐIỀN theo chứng cứ; nếu chưa có, ghi “chưa xác định được từ hồ sơ hiện có”]. Hồ sơ phê duyệt thay đổi giao thức: [ĐIỀN mã hồ sơ/ngày, hoặc “chưa có trong hồ sơ rà soát”]. Nhóm ghi nhận việc chưa khai báo đầy đủ khác biệt này trong bản trước.

Kết quả đối chiếu lưu đã chuyển 11 giá trị `pending` ở riêng trường `verdict` thành `abstain` trong bộ nhớ để chấm theo bộ đăng ký, giữ nguyên oracle và các tệp gốc. Theo kết quả lưu, chỉ còn 5 tiêu chí đủ dữ liệu ở phiên B chính: 2 đổi đúng, 0 đổi sai và 3 giữ nguyên. Quy mô này dưới mức tối thiểu 10 của RQ3, nên chỉ được báo mô tả. Nhóm rút nhận định bộ RV đạt ngưỡng RQ3. Không dùng 5 tiêu chí để suy rộng hiệu quả lên người rà soát.

Kết quả đối chiếu lưu cũng ghi rằng, khi dùng `prs.csv` làm đầu vào bộ phân công và thử cả 24 thứ tự bí danh, lịch khớp nhất vẫn khác ít nhất 40/48 phiên so với CSV phân công. Đây là chênh lệch cần đối chiếu lịch đã duyệt và đầu vào lập lịch; chưa xác định được nguyên nhân từ bộ hồ sơ hiện có.

Nếu có CSV gốc được cấp quyền, người phụ trách có thể kiểm lại bằng `python3 Experiments/replay_scenario.py --check`, lưu đầu ra, mã thoát, phiên bản mã và ngày chạy. Lệnh khớp chỉ xác nhận tái hiện kết quả đối chiếu; nó không chứng thực nguồn dữ liệu, danh tính người tham gia hoặc lý do sai lệch giao thức.

## 6. Các phần đã đính chính và việc còn chờ

Nhóm đã bỏ các kết luận dựa trên bộ RV về giảm thời gian định vị 30,1% và đạt ngưỡng RQ3; câu trả lời RQ hiện dùng PR100, API held-out, S03x và CrossHair trong phạm vi kỹ thuật được mô tả. Bộ RV chỉ nằm ở phụ lục thử bộ chấm. Panel agent được ghi rõ là thí nghiệm AI riêng.

Phiên bản được người ký kiểm tra: [ĐIỀN commit/cây làm việc và mã phiên bản của báo cáo, bài báo, slide, README; ngày rà thực tế]. Danh mục vị trí sửa và hiện vật: [ĐIỀN mã bảng đối chiếu kèm theo].

Nhóm sẽ bổ sung chứng cứ nguồn nếu được cung cấp hợp lệ và ghi rõ thời điểm nhận bổ sung. Trong khi chưa xác minh, nhóm giữ nguyên việc loại bộ RV khỏi các kết luận về hiệu quả với người dùng.

**Người xác nhận thay mặt nhóm:** [ĐIỀN họ tên, vai trò, phạm vi nội dung đã trực tiếp kiểm tra].  
**Chữ ký và ngày ký thực tế:** [ĐIỀN sau khi rà nội dung].

## Danh mục kèm theo để hoàn thiện trước khi gửi

| Mã dự kiến | Nội dung | Trạng thái cần điền |
|---|---|---|
| MC-01 | Hồ sơ bàn giao, người viết mô tả và nguồn CSV | [Chưa nhận/đã nhận và tham chiếu cụ thể] |
| MC-02 | Log ghi thời gian đã ẩn danh và mô tả cơ chế ghi | [Chưa nhận/đã nhận và tham chiếu cụ thể] |
| MC-03 | Trình tự tổ chức và đầu mối xác nhận | [Chưa xác minh/đã xác minh và tham chiếu cụ thể] |
| MC-04 | Danh sách PR/ticket, SHA, nguồn chọn và ánh xạ mã | [Chưa đủ/đã đủ và tham chiếu cụ thể] |
| MC-05 | Kết quả bộ chấm, nhật ký và phiên bản mã | Có kết quả lưu; [điền tình trạng CSV gốc/lượt kiểm lại] |
| MC-06 | Bảng vị trí sửa trong gói nộp | [Điền hiện vật, phiên bản và trang PDF thực tế] |

Các mã trên là đề xuất đánh số, chưa xác nhận rằng minh chứng tương ứng đã tồn tại. Ngày gửi, người nhận và phản hồi thực tế được ghi sau khi gửi, không điền trước trong bản nháp.
