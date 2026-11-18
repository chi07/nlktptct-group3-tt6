# Checklist nghiệm thu đến 100%

Mở rộng TypeScript (.ts) theo hướng chuyển đổi dựa trên AST ở §IV-B. Tái dùng snapshot, truy vết và xác nhận. CrossHair, phân giải lời gọi liên tệp và kiểm tra API của Python chưa được mở rộng sang TypeScript. Kiểm chứng: 80 test đạt, gồm hai test TypeScript.

Mốc FR-02/FR-03 (2026-11-18): nhập PR GitHub chỉ đọc theo URL hoặc số PR, ghi base/head và chạy phân tích cục bộ. Đây là phần tích hợp đầu vào cho luồng §IV-A, Hình 3 của bài báo. Giả định GitHub.com, chỉ tệp Python thay đổi. Ba test giả lập GitHub và toàn bộ 78 test đạt.

Mốc 2026-11-18 (S08/S09, bài báo §IV-A và §IV-D): chặn áp dụng trùng bản sửa, đặt lại kết quả CrossHair khi xác nhận hoặc hợp đồng đổi, tổng hợp kết quả theo tập kiểm tra hiện hành. Kiểm thử cục bộ: 75/75 đạt, cú pháp JavaScript đạt.

100% được xác định khi tất cả bước dưới đây có bằng chứng chạy thành công. Ước lượng 30% trước đây là nhận định sơ bộ, chưa có phép đo trọng số. Theo dõi tiến độ bằng checklist này.

- [x] S01 Đối chiếu mục III–V, Bảng I–II và Hình 3 với kiến trúc hiện tại.
- [x] S02 Tái tạo Hình 3, kiểm thử trùng tên và không trùng tên, ghi giả định quy tắc đặt tên sau làm rõ.
- [ ] S03 Bổ sung ca kiểm chứng cho đủ bảy nhóm mismatch, giữ oracle ngoài dữ liệu gửi detector. (Đã xong: corpus 21 ca = 7 nhóm x 2 dương + 1 âm, oracle tách riêng, harness tính precision/recall/định vị, test chống rò oracle. Còn mở: chạy detector LLM thật, cần --allow-external-ai và API khả dụng; chưa có số liệu detector.)
- [ ] S04 Hoàn thiện tài liệu phân cấp, grammar và kiểm tra giới hạn cú pháp Python. (Đã xong một phần: thêm with, augassign, walrus, del, import, global/nonlocal, break/continue, await, yield, lambda, ifexp, comprehension, match, try-else/TryStar; parent_id phân cấp; review.grammar_coverage liệt kê câu lệnh chưa hỗ trợ như TypeAlias; 5 test. Còn mở: chưa có đánh giá chất lượng bản dịch với người dùng, câu lệnh type/def generic, decorator và f-string chưa mô tả riêng, giao diện chưa hiển thị cây phân cấp và grammar_coverage, chưa kiểm tra trên mã thực tế.)
- [ ] S05 Kiểm chứng prompt hierarchy, embedding top-3, judge, lưu ứng viên bị bác bỏ, xử lý unit không có liên kết.
- [ ] S06 Xây API knowledge base có nguồn và phiên bản, truy hồi ba lựa chọn, verifier sử dụng API. (Đã xong một phần: codetrust/apikb.py + apikb/python_stdlib.json, 10 mục có URL nguồn, truy hồi top-3 từ vựng, verifier tĩnh phân giải qua import, kết quả ở review.api_checks, 8 test. Còn mở: KB nhỏ, soạn tay chưa kiểm chứng từng mục theo phiên bản Python đích; bước LLM chọn trong ba ứng viên chưa làm; chưa có giao diện hiển thị.)
- [x] S07 Worker CrossHair chạy thực, thuộc tính được xác nhận, counterexample, timeout và trạng thái unknown. (Đã xong: codetrust/verifier.py + POST /api/reviews/<id>/checks/run, chạy thật CrossHair 0.0.113 trong codetrust/.venv trên Windows/Unix, chỉ assert đã xác nhận và được phê duyệt; tách trạng thái counterexample/confirmed_all_paths/no_counterexample_found/timeout/unsupported/error; hợp đồng pre/post/raises do reviewer nhập qua POST /checks/contract; bổ sung gợi ý hợp đồng cục bộ từ AST qua POST /checks/suggest_local_contract + nút UI Bước 4; hỗ trợ hàm cấp module và phương thức trong class cấp module (instance, @staticmethod, @classmethod); 14/14 test trong tests/test_verifier.py đạt. Lưu ý: sandbox cô lập OS chỉ áp dụng trên macOS/Linux.)
- [ ] S08 Vòng đề xuất sửa, diff, snapshot mới, xác nhận lại và kiểm tra lại.
- [ ] S09 Hoàn thiện nâng cấp lịch sử, báo cáo, điều hướng bằng chứng và kiểm tra giao diện end-to-end. (Đã xong một phần: giao diện có phê duyệt và chạy CrossHair, nhập hợp đồng pre/post, hiển thị api_checks, grammar_coverage, thụt lề theo parent_id; API end-to-end đã chạy bằng HTTP thật. Chưa kiểm tra bằng trình duyệt tự động; còn mở: nâng cấp lịch sử/báo cáo, điều hướng từ finding tới mã, kiểm thử giao diện trong trình duyệt.)
- [ ] S10 Thực nghiệm baseline và nâng cấp, ablation, precision, pass@1, token, thời gian, lưu cấu hình và kết quả thô.
- [ ] S11 Đồng bộ SRS, README, implementation notes, báo cáo kết quả và giới hạn đã kiểm chứng. (Đã xong một phần: docs/traceability.md với ma trận bài báo, requirements, FR; README và SRS trỏ tới ma trận, sửa chỗ lệch về CrossHair. Còn mở: báo cáo kết quả, đồng bộ lại sau S03/S05/S08/S10, quyết định FR-10 (nâng mã hay sửa SRS).)

Thực hiện tuần tự S02–S11, chạy kiểm thử liên quan ở mỗi bước. Chỉ đánh dấu hoàn tất khi tiêu chí của bước đã được kiểm chứng. Thiếu dịch vụ hoặc dữ liệu thực nghiệm phải ghi rõ trạng thái và tiếp tục phần độc lập có thể thực hiện.

# Kế hoạch tái tạo VLP và nâng cấp CodeTrust

## Phạm vi nghiên cứu cập nhật ngày 16/11/2026

Nguồn chuẩn là papers/2607.02333v1.pdf, Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming. Mục III cung cấp nghiên cứu lỗi, mục IV và Hình 3 cung cấp phương pháp, Bảng II quy định phát hiện mismatch, mục V quy định đánh giá. Các số liệu trong bài báo chỉ dùng làm kết quả tham chiếu của tác giả.

## Ma trận tái tạo

| Thành phần | Căn cứ | Hiện trạng | Điều kiện hoàn thành |
|---|---|---|---|
| Chuyển Python thành tài liệu | IV-B, Bảng I | AST và mô tả tiếng Việt một phần | Kiểm tra điều kiện, thứ tự, biểu thức, phạm vi hàm và nguồn |
| Ngôn ngữ literate | IV-B | Chưa có grammar LALR(1) | Grammar, parser và kiểm tra cấu trúc tương ứng Python |
| Prompt phân cấp | IV-C | Có LLM trích nguyên văn | Kiểm tra span và parent, loại nội dung không liên quan triển khai |
| Truy vết | IV-C | Embedding top-3 và LLM judge | Lưu cả ứng viên và quyết định, kiểm tra ngữ cảnh |
| Câu hỏi mismatch | Bảng II | Có bảy loại | Đánh giá trên nhãn độc lập và dẫn chiếu unit hợp lệ |
| API knowledge base | IV-C, IV-D | Chưa có | Docstring, nguồn, phiên bản, ba API tương tự và kiểm tra sử dụng |
| Xác nhận thuộc tính | IV-D | Assertion được xác nhận | Lưu liên hệ thuộc tính với phiên bản mã |
| CrossHair và sửa mã | IV-D | Chưa có worker | Counterexample, timeout, vòng sửa và xác nhận lại |

## Các giai đoạn và tiêu chí bàn giao

1. Chốt protocol và dữ liệu. Tạo ma trận bài báo–yêu cầu–kiểm thử. Dựng ví dụ Hình 3 với trường hợp trùng tên và không trùng tên. Lưu prompt thiếu quy tắc đặt tên, câu hỏi làm rõ, câu trả lời và oracle độc lập.
2. Hoàn thiện baseline. Giữ nguyên quy trình AST, prompt phân cấp, embedding top-3, judge và bảy loại mismatch. Ghi rõ giới hạn hỗ trợ Python. Mỗi câu hỏi phải truy về yêu cầu hoặc dòng tài liệu.
3. Hoàn thiện verifier. Xây API knowledge base có phiên bản, xác nhận thuộc tính trước khi kiểm tra. Worker CrossHair có timeout và môi trường tách biệt. Lưu counterexample và phân biệt lỗi, hết thời gian, chưa chạy và kết quả trong giới hạn tìm kiếm.
4. Vòng sửa. Đưa phản hồi người dùng và counterexample vào đề xuất sửa. Hiển thị diff, phân tích lại snapshot và yêu cầu xác nhận lại những mệnh đề thay đổi.
5. Nâng cấp truy vết bằng chứng. Lưu snapshot hash, lịch sử quyết định, xuất báo cáo JSON. Đánh dấu phạm vi tài liệu bị cắt để người dùng biết độ bao phủ thực tế.
6. Đánh giá. Chạy cùng tập tác vụ cho baseline và bản nâng cấp, cùng model và ngân sách. Báo pass@1 bằng kiểm thử oracle, precision mismatch bằng nhãn độc lập, thời gian review, token và chi phí. Chạy ablation bỏ TLR và bỏ API knowledge base. Lưu thất bại cùng thành công.

## Protocol thực nghiệm

Tập minh họa ban đầu gồm lỗi thao tác đổi tên ở Hình 3, thiếu bước, bước thừa, sai toán hạng biên, sai thứ tự thực thi, thiếu tri thức miền và prompt chưa đủ đặc tả. Mỗi ca có mã lỗi, yêu cầu, nhãn, câu hỏi mong đợi, mã sau làm rõ và kiểm thử. Ca do nhóm xây dựng phải ghi nguồn cảm hứng và giả định bổ sung. Oracle chỉ được evaluator hoặc người mô phỏng sử dụng. Precision có mẫu số bằng số finding được gán nhãn, mẫu số bằng không trả về null. Pass@1 tính trên một kết quả cuối cho mỗi tác vụ. Thử nghiệm local nhỏ chỉ chứng minh pipeline hoạt động trong phạm vi đó.

## Kế hoạch cũ để đối chiếu

Các mục dưới đây được giữ để bảo toàn nội dung ban đầu. Thứ tự ưu tiên và trạng thái hiện hành được quy định bởi phần cập nhật phía trên.

# CodeTrust: Kế hoạch xây dựng phần mềm

## 1. Thông tin đề tài

**Tên đề tài:** Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft.

**Định hướng:** Xây dựng một ứng dụng web nội bộ, triển khai trên cloud để nhân viên BKplusSoft có thể truy cập từ nhiều địa điểm. Phiên bản đầu hỗ trợ rà soát thay đổi trong **một pull request (PR) hoặc một commit/thay đổi cụ thể**, truy vết xuyên nhiều file trong repository Python. Python được chọn làm ngôn ngữ mã mục tiêu để bám sát nguyên mẫu VLP và dùng CrossHair như bài báo. React là lựa chọn giao diện CodeTrust; backend dịch vụ có thể dùng Node.js/TypeScript nhưng không phải mã mục tiêu phân tích. Các ngôn ngữ mã mục tiêu khác để giai đoạn sau.

**Bằng chứng về Python và CrossHair trong bài báo:** Phần mô tả VLP nêu rõ hệ thống xử lý các chi tiết đặc thù Python; Hình 1 minh họa “Python API-usage checks” và “Validated and verified Python program” (bài báo, tr. 1–2). Phần IV-D “Automated Verification After User Validation” mô tả các thuộc tính đã được người dùng xác nhận được kiểm tra bằng bounded model checking; tác giả ghi cụ thể: “we use CrossHair” để khám phá ký hiệu các đường chạy và tìm đầu vào vi phạm assertion (bài báo, tr. 7). Vì vậy, chọn Python và CrossHair cho mã mục tiêu là quyết định có căn cứ trực tiếp từ bài báo.

**Nền tảng nghiên cứu:** Bài *Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming*. VLP đặt tài liệu ngôn ngữ tự nhiên có cấu trúc rõ ràng làm lớp trung gian giữa prompt và mã. Tài liệu được tạo theo quy tắc cú pháp nhằm làm rõ ngữ nghĩa chương trình; liên kết truy vết từ prompt tới các dòng tài liệu giúp LLM tập trung phát hiện sai khác và nêu các dòng đáng ngờ cho người dùng rà soát. Sau khi người dùng xác nhận/chỉnh sửa tài liệu, hệ thống suy ra kiểm tra sử dụng API và thuộc tính hình thức, rồi kiểm tra mã Python bằng bounded model checking với CrossHair. CodeTrust sẽ hiện thực các nguyên lý này trong phạm vi một PR/commit Python xuyên nhiều file; mọi phần giản lược so với VLP gốc phải được nêu rõ trong báo cáo.

### Ánh xạ các thành phần VLP sang CodeTrust

| Thành phần trong bài báo | Cách áp dụng/điều chỉnh trong CodeTrust |
|---|---|
| Ngôn ngữ literate không mơ hồ; dịch mã sang tài liệu theo cú pháp, phần lớn xác định | Xây bộ quy tắc Python dựa trên AST; giữ cấu trúc điều khiển, tham số, biểu thức, lời gọi và trả về. Với lời gọi API hoặc biểu thức khó diễn giải theo luật tĩnh, đánh dấu riêng phần cần LLM giải thích và đưa docstring/tài liệu API làm căn cứ. |
| Trace links từ đơn vị hành vi trong prompt sang câu/mệnh đề tài liệu | Chia prompt/yêu cầu thành các ràng buộc thực thi được; chia tài liệu thành đơn vị hành vi nhỏ; khôi phục liên kết dựa trên ngữ nghĩa và ngữ cảnh mã, rồi dùng LLM judge xác nhận liên kết ứng viên. Giữ liên kết phân cấp để không làm mất điều kiện/phạm vi trong yêu cầu dài. |
| Phát hiện sai lệch tinh vi và câu hỏi xác thực tập trung | Kiểm tra cặp đơn vị đã liên kết và các đơn vị chưa liên kết; phân loại mismatch theo taxonomy rút ra từ bài báo; hiện đoạn nghi vấn, lý do, mã nguồn và câu hỏi cho người dùng phản hồi. Không biến phán đoán LLM thành kết luận đúng/sai cuối cùng. |
| Tài liệu được người dùng xác nhận làm giao diện cho kiểm tra | Cho phép xác nhận/chỉnh sửa/bác bỏ mệnh đề, tiền điều kiện, hậu điều kiện và bất biến. Chỉ các nội dung đã xác nhận mới được đưa sang bước tạo API checks/property checks. |
| API checks và bounded model checking | Dùng Python API/docstring checks và CrossHair để tìm phản ví dụ cho assertion đã xác nhận, theo cách tiếp cận của bài báo. Khóa phiên bản và giới hạn tài nguyên CrossHair; công cụ không hỗ trợ/không kết luận phải trả trạng thái unknown, không gộp với pass. Unit tests động là phần bổ trợ, không thay thế model checking. |

**Giới hạn chuyển giao:** Dùng cùng ngôn ngữ và verifier với nguyên mẫu làm giảm khác biệt công nghệ, nhưng CodeTrust vẫn cần tự đánh giá chất lượng bộ dịch literate, trace links và quy trình con người trong bối cảnh PR thực tế tại BKplusSoft. Kết quả pass@1 của bài báo không được xem là kết quả dự kiến/đảm bảo của CodeTrust.

## 2. Bối cảnh và vấn đề

Lập trình viên có thể dùng trợ lý AI để sinh hoặc sửa endpoint và hàm backend. Đoạn mã có thể biên dịch hoặc vượt qua một số kiểm thử nhưng vẫn không đúng đầy đủ yêu cầu, chẳng hạn thiếu điều kiện biên, kiểm tra quyền truy cập hoặc xử lý lỗi. Đọc mã thủ công tốn thời gian, còn để chính AI tự đánh giá mã không tạo được cơ sở xác nhận độc lập.

CodeTrust hướng tới một quy trình có con người tham gia: AI hỗ trợ chuyển mã thành mô tả hành vi dễ đọc; công cụ liên kết mô tả với mã và yêu cầu; lập trình viên xem xét, chỉnh sửa, xác nhận các ý nghĩa; công cụ tạo gợi ý kiểm thử và chạy kiểm thử trong môi trường giới hạn. Kết quả là hỗ trợ rà soát, không phải chứng nhận mã an toàn hay đúng tuyệt đối.

## 3. Mục tiêu

1. Xây dựng ứng dụng web cloud dùng được bởi nhân viên BKplusSoft ở nhiều địa điểm.
2. Hỗ trợ nhập yêu cầu và chọn một PR hoặc commit/thay đổi cụ thể trong repository Python.
3. Phân tích diff cùng các phụ thuộc liên quan xuyên nhiều file, trong giới hạn cấu hình được xác định cho MVP.
4. Tạo mô tả hành vi cho luồng thay đổi, kèm tham chiếu tới file, dòng và quan hệ giữa các đơn vị mã liên quan.
5. Làm nổi bật điểm mơ hồ, thiếu yêu cầu, điều kiện biên hoặc khả năng sai khác để người dùng ưu tiên rà soát.
6. Cho người dùng sửa và xác nhận mô tả; lưu dấu vết quyết định và phiên bản.
7. Từ tài liệu đã xác nhận, suy ra kiểm tra API và thuộc tính hình thức; kiểm tra chúng trên mã Python bằng CrossHair bounded model checking. Kiểm thử thực thi bổ sung, không thay thế bước kiểm chứng hình thức.
8. Đánh giá tính khả dụng và mức hỗ trợ phát hiện sai khác trên một tập tác vụ thử nghiệm được công ty cho phép sử dụng.

## 4. Câu hỏi nghiên cứu và tiêu chí đánh giá

**Các câu hỏi nghiên cứu (RQs) dự kiến cho hướng đánh giá triển khai thực tế tại BKplusSoft:**

- **RQ1:** Tài liệu hành vi có cấu trúc, được truy vết từ yêu cầu tới mã qua nhiều file, giúp lập trình viên hiểu và xác nhận thay đổi do AI tạo ra như thế nào?
- **RQ2:** Cơ chế phát hiện sai khác và câu hỏi rà soát tập trung của CodeTrust ảnh hưởng ra sao tới khả năng phát hiện lỗi/lệch yêu cầu trong một PR hoặc commit Python?
- **RQ3:** Các kiểm tra API/thuộc tính được suy ra từ tài liệu đã xác nhận có tính khả thi và hữu ích đến mức nào khi áp dụng cho PR/commit thử nghiệm tại BKplusSoft?

Các câu hỏi này là dự thảo, cần hiệu chỉnh sau khảo sát quy trình và xác nhận của công ty. Chúng đáp ứng yêu cầu tối thiểu ba RQs cho hướng đánh giá triển khai thực tế; nếu nhóm đổi sang hướng nghiên cứu khoa học thì cần bổ sung/điều chỉnh theo yêu cầu tương ứng trong hướng dẫn môn học.

Đánh giá ở quy mô nghiên cứu thử nghiệm, không khẳng định hiệu quả cho toàn công ty nếu cỡ mẫu nhỏ:

- Tỷ lệ sai khác/lỗi cài cắm được phát hiện (recall), và tỷ lệ cảnh báo đúng (precision).
- Precision/recall của trace links, độ chính xác của mismatch finding và tỷ lệ câu hỏi xác thực được người dùng đánh giá là có ích.
- Thời gian hoàn thành tác vụ rà soát.
- Số ca kiểm thử hữu ích được xác nhận hoặc bổ sung.
- Mức độ hiểu được mô tả hành vi và mức hữu ích theo khảo sát ngắn/thang Likert.
- Ghi nhận định tính về cảnh báo sai, nội dung khó hiểu và điểm vướng trong quy trình.

So sánh có thể dùng thiết kế trong cùng người tham gia: một nhóm tác vụ làm theo cách hiện tại và một nhóm tương đương làm với CodeTrust; cân bằng thứ tự và độ khó để giảm ảnh hưởng học tập. Chỉ thu thập dữ liệu có chấp thuận của công ty và người tham gia; dùng dữ liệu mẫu/tổng hợp nếu không được phép dùng mã nội bộ.

## 5. Đối tượng sử dụng và phạm vi

### Người dùng

- **Lập trình viên:** tạo phiên rà soát, kiểm tra/sửa mô tả, xác nhận hành vi, xem và chạy kiểm thử.
- **Quản trị viên thử nghiệm:** quản lý người dùng/nhóm, chính sách lưu trữ và cấu hình tích hợp.
- **Người đánh giá nghiên cứu:** xem số liệu tổng hợp đã khử định danh, nếu được ủy quyền.

### Trong phạm vi MVP

- Ứng dụng web nội bộ, truy cập qua HTTPS.
- Tạo phiên rà soát từ một PR/commit/thay đổi cụ thể; nhập prompt/yêu cầu ban đầu, xác định phần mã AI tạo (nếu thay đổi có cả mã viết tay) và tiêu chí chấp nhận, rồi cung cấp snapshot repository hoặc kết nối chỉ đọc tới repository thử nghiệm. Nếu prompt gốc không còn, người dùng phải ghi rõ yêu cầu tái dựng/tiêu chí; hệ thống không được giả vờ có prompt nguồn để tạo trace link.
- Python, phân tích diff và các file phụ thuộc liên quan trong repository; giới hạn dung lượng, số file, độ sâu truy vết và thời gian xử lý.
- Truy vết thay đổi từ diff sang các hàm/module liên quan, lời gọi giữa chúng và kiểm thử liên quan trong phạm vi giới hạn; cho phép người dùng xem, xác nhận hoặc bổ sung file liên quan.
- Chuyển cấu trúc chương trình thành các câu mô tả theo bộ cú pháp/từ vựng có kiểm soát (ví dụ điều kiện, vòng lặp, lời gọi, trả về, ngoại lệ); lưu liên kết hai chiều giữa từng câu, vị trí mã và phần yêu cầu/prompt liên quan.
- Dùng trace links và taxonomy sai lệch để nêu câu hỏi xác thực cụ thể về dòng/mệnh đề đáng ngờ; người dùng có thể xác nhận, chỉnh sửa, bác bỏ hoặc đánh dấu chưa rõ.
- Từ tài liệu đã được người dùng xác nhận, suy ra kiểm tra API và thuộc tính hình thức Python; chạy CrossHair bounded model checking với bound/thời gian/ngữ nghĩa được hỗ trợ, đồng thời tạo unit tests thực thi bổ sung. Mọi giới hạn/ngữ nghĩa không hỗ trợ phải được báo rõ; trạng thái unknown không được coi là pass.
- Rà soát thủ công, sửa/xác nhận từng mục, lịch sử phiên bản.
- Gợi ý kiểm thử dựa trên mô tả được xác nhận; chạy một tập con an toàn trong sandbox hoặc xuất kiểm thử để người dùng tự chạy.
- Nhật ký thao tác tối thiểu và xóa phiên theo chính sách.

### Ngoài phạm vi MVP

- Phân tích không giới hạn toàn bộ repository, nhiều PR cùng lúc hoặc tích hợp CI/CD tự động.
- Hỗ trợ TypeScript/JavaScript, Java, C/C++, React/JSX ở tư cách mã cần phân tích, Flutter/Dart.
- Tự động sửa mã hoặc tự động merge/deploy.
- Cam kết phát hiện toàn bộ lỗi, phân tích bảo mật toàn diện hoặc chứng minh hình thức tổng quát.
- Gửi mã nguồn BKplusSoft tới dịch vụ LLM bên ngoài trước khi có phê duyệt chính thức.
- Dùng dữ liệu thật của khách hàng trong nghiên cứu khi chưa được cho phép.

## 6. Luồng sử dụng chính

1. Người dùng đăng nhập bằng cơ chế được BKplusSoft phê duyệt.
2. Tạo phiên rà soát, chọn một PR/commit từ snapshot repository được cung cấp hoặc kết nối repository thử nghiệm chỉ đọc, xác định phần thay đổi do AI tạo, và nhập prompt/yêu cầu/tiêu chí chấp nhận tương ứng.
3. Xác định diff và các file Python liên quan rồi gửi phân tích.
4. Backend xác thực đầu vào, phân tích cú pháp, loại bỏ dữ liệu không cần thiết và tạo định danh phiên.
5. Parser trích cấu trúc và vị trí mã; bộ chuyển đổi tạo tài liệu hành vi theo cú pháp rõ ràng, ưu tiên quy tắc xác định từ cấu trúc mã. Mỗi câu tài liệu liên kết về symbol/file/dòng.
6. Hệ thống liên kết prompt/yêu cầu với câu tài liệu; LLM đề xuất các câu/mối liên kết đáng ngờ và câu hỏi xác thực tập trung, kèm bằng chứng.
7. Người dùng xem song song yêu cầu, mã, tài liệu và câu hỏi; xác nhận, chỉnh sửa, bác bỏ hoặc đánh dấu chưa rõ. Mọi thao tác được lưu phiên bản.
8. Chỉ từ các câu đã được người dùng xác nhận, hệ thống suy ra kiểm tra API/thuộc tính và gợi ý test; gắn từng kiểm tra với yêu cầu, câu tài liệu và mã nguồn.
9. Người dùng duyệt kiểm tra/test trước khi chạy; test thực thi trong container sandbox không có mạng, giới hạn CPU/bộ nhớ/thời gian và hệ thống tệp tạm. CrossHair trả trạng thái có counterexample/không tìm thấy trong lượt chạy/inconclusive/unsupported/timeout kèm điều kiện đã kiểm tra; không tìm thấy counterexample không được diễn giải là chứng minh đúng toàn cục.
10. Hiển thị kết quả và truy vết ngược về yêu cầu/tài liệu/mã, cùng trạng thái chưa xác minh nếu có; cho phép xóa phiên và xuất báo cáo đã khử bí mật.

## 7. Chức năng cần xây dựng

### MVP bắt buộc

- **F1. Xác thực và phân quyền:** đăng nhập, vai trò người dùng, giới hạn truy cập theo tổ chức; ưu tiên SSO/IdP hiện có nếu công ty cung cấp.
- **F2. Phiên rà soát:** tạo, xem, đổi tên, xóa; ghi nhận thời gian và người thực hiện; gắn phiên với PR hoặc commit cụ thể.
- **F3. Nhập liệu an toàn và nguồn gốc:** nhập prompt/yêu cầu, snapshot/PR diff và nguồn gốc phần mã AI tạo; giới hạn kích thước/file; cảnh báo không nhập secrets/thông tin khách hàng; phân biệt prompt gốc với yêu cầu được nhập lại.
- **F4. Phân tích cấu trúc và truy vết:** parse Python; trích hàm, tham số, nhánh và vị trí dòng; lần theo imports và lời gọi liên quan từ file thay đổi; báo lỗi parse, file thiếu hoặc giới hạn truy vết rõ ràng.
- **F5. Dịch mã sang tài liệu hành vi có cấu trúc:** tạo câu mô tả theo bộ cú pháp/từ vựng giới hạn, gồm đầu vào/đầu ra, điều kiện, vòng lặp, lời gọi, ngoại lệ và side effect; phân biệt câu suy ra bằng phân tích cấu trúc với phần LLM diễn giải. Mỗi câu phải dẫn tới vị trí mã cụ thể; không tạo nhận định không có bằng chứng.
- **F6. Truy vết prompt–tài liệu–mã và phát hiện sai khác:** chia yêu cầu thành đơn vị hành vi phân cấp; nối từng đơn vị với câu tài liệu và mã liên quan; LLM xác nhận liên kết ứng viên rồi kiểm tra cả cặp đã nối và nội dung chưa nối để phát hiện thiếu/sai hành vi theo taxonomy; hiển thị nguồn, lý do và độ bất định, không kết luận thay người dùng.
- **F7. Rà soát có người tham gia:** người dùng có thể xác nhận, sửa, bác bỏ hoặc đánh dấu chưa rõ từng câu/câu hỏi; lưu phiên bản và người xác nhận; không coi output LLM là đã xác nhận.
- **F8. Kiểm tra suy ra từ tài liệu đã xác nhận:** sinh kiểm tra cách dùng API và assertion tiền điều kiện/hậu điều kiện/bất biến có liên kết tới câu đã xác nhận; lập trình viên duyệt trước khi chạy. Dùng CrossHair để bounded model checking các hàm/thuộc tính Python được hỗ trợ; unit/integration test trong sandbox là bằng chứng động bổ sung. Trường hợp CrossHair không hỗ trợ, inconclusive hoặc timeout phải được báo riêng; “không tìm thấy counterexample” không phải bằng chứng đúng toàn cục.
- **F9. Sandbox:** chạy kiểm thử đã duyệt trong môi trường cô lập, không có thông tin xác thực hoặc quyền truy cập mạng; thời gian sống ngắn.
- **F10. Báo cáo:** tóm tắt trace links, mục đã xác nhận/chưa rõ, câu hỏi xác thực, kiểm tra/test đã chạy và giới hạn; xuất Markdown/JSON.
- **F11. Quản trị dữ liệu:** xóa phiên, cấu hình retention, hạn chế log nội dung mã, audit hoạt động thiết yếu.

### Sau MVP nếu được ưu tiên

- Tích hợp repository/pull request chỉ đọc và phân tích diff.
- SSO/SCIM, nhóm dự án, chính sách dữ liệu nhiều cấp.
- Hỗ trợ thêm framework kiểm thử Node phổ biến tại công ty.
- Bộ quy tắc phân tích bảo mật tĩnh bổ sung.

## 8. Kiến trúc đề xuất

Thiết kế ban đầu theo dạng modular monolith để nhóm nhỏ có thể triển khai, kiểm soát và vận hành; tách worker xử lý tác vụ nền khi cần.

- **Frontend:** React + TypeScript; giao diện phiên rà soát, diff/line references và xác nhận.
- **Backend API:** Node.js + TypeScript; REST API, xác thực, điều phối phiên và phân quyền.
- **Worker:** tiến trình Python riêng cho AST/literate conversion/API checks/CrossHair, cô lập khỏi dịch vụ API; hàng đợi tác vụ có thể thêm khi tải tăng.
- **Cơ sở dữ liệu:** PostgreSQL lưu người dùng, phiên, mô tả, trạng thái xác nhận và metadata; không lưu mã thô dài hạn mặc định.
- **Object storage:** tùy chọn, mã hóa và TTL ngắn nếu phải lưu tệp; MVP có thể tránh lưu file sau khi xử lý.
- **LLM gateway:** một adapter phía server để thay nhà cung cấp/model; chỉ bật nhà cung cấp đã được BKplusSoft phê duyệt. Không gửi nội dung nhạy cảm nếu chưa có thỏa thuận/quyết định phù hợp.
- **Code parser/indexer:** Python `ast` để lấy cấu trúc, imports, lời gọi và vị trí mã trong tập file thuộc snapshot; LLM giải thích nhưng không thay parser làm nguồn vị trí/truy vết.
- **Verifier/API checker:** CrossHair bounded symbolic execution cho assertion đã xác nhận và kiểm tra API Python dựa trên docstring/knowledge base phù hợp; lưu phiên bản/cấu hình/bound để kết quả có thể tái lập.
- **Test runner:** worker/container sandbox độc lập cho pytest/unit tests và CrossHair; không chạy mã người dùng trong tiến trình API.
- **Triển khai:** Docker images, môi trường staging trước production, HTTPS/reverse proxy, secrets manager, sao lưu DB, giám sát lỗi và cập nhật bảo mật.

Nhà cung cấp cloud cụ thể **chưa được chọn**. Trước khi triển khai với dữ liệu công ty cần BKplusSoft xác nhận cloud được phép, vùng lưu trữ, SSO, chính sách mã nguồn và nhà cung cấp LLM. Có thể phát triển local bằng Docker Compose và giữ cấu hình triển khai portable để chuyển sang cloud được duyệt.

### Các thực thể dữ liệu chính

- `User` / `Organization` / `Role`
- `ReviewSession` (trạng thái, người tạo, thời gian, retention deadline)
- `CodeArtifact` / `RepositorySnapshot` (nguồn snapshot, branch/commit/PR metadata, danh sách file đã chọn, hash; nội dung thô với TTL ngắn nếu cần)
- `ChangedFile` / `CodeReference` (đường dẫn, diff hunk, symbol, line range, liên kết gọi/import giữa các file)
- `Requirement` (nội dung, tiêu chí chấp nhận)
- `BehaviorItem` (mệnh đề có cấu trúc, vị trí mã, nguồn, trạng thái xác nhận, chỉnh sửa)
- `TraceLink` (prompt/tiêu chí ↔ câu tài liệu ↔ symbol/file/dòng; loại liên kết, bằng chứng, độ tin cậy)
- `ReviewFinding` (câu hỏi/cảnh báo, bằng chứng, trạng thái)
- `DerivedCheck` (kiểm tra API/thuộc tính được suy ra từ câu đã xác nhận, loại kiểm tra và bộ kiểm chứng/test runner sử dụng)
- `TestCase` / `TestRun` (mã kiểm thử, trạng thái duyệt, kết quả, giới hạn chạy)
- `AuditEvent` (sự kiện truy cập/thay đổi, không ghi nội dung mã hoặc prompt nhạy cảm)

## 9. API và giao diện mức khái niệm

Các endpoint ví dụ để định hướng thiết kế, chưa phải hợp đồng API cuối:

- `POST /api/reviews` — tạo phiên và gắn metadata PR/commit.
- `POST /api/reviews/{id}/source` — cung cấp diff/snapshot hoặc tham chiếu repository đã được cấp quyền chỉ đọc.
- `POST /api/reviews/{id}/analyze` — gửi yêu cầu để phân tích thay đổi và các file Python liên quan.
- `GET /api/reviews/{id}` — lấy trạng thái và kết quả.
- `PATCH /api/reviews/{id}/behavior-items/{itemId}` — sửa/xác nhận một mục.
- `POST /api/reviews/{id}/tests/propose` — tạo gợi ý kiểm thử từ mô tả đã xác nhận.
- `POST /api/reviews/{id}/tests/{testId}/run` — yêu cầu chạy sau khi người dùng duyệt.
- `DELETE /api/reviews/{id}` — xóa phiên và dữ liệu liên quan.

Giao diện chính gồm: danh sách phiên; form nhập; trang rà soát ba vùng (yêu cầu, mã nguồn, mô tả/cảnh báo); màn hình duyệt kiểm thử; báo cáo kết quả và trạng thái dữ liệu.

## 10. Phi chức năng, quyền riêng tư và an toàn

- Mã hóa TLS khi truyền và mã hóa lưu trữ theo khả năng cloud được chọn.
- Kiểm soát truy cập theo vai trò, session an toàn, chống CSRF/XSS, rate limit và giới hạn payload.
- Tách tenant/organization; chỉ BKplusSoft được phép truy cập deployment nội bộ.
- Mặc định không ghi mã nguồn, prompt hoặc output nhạy cảm vào log; che secrets trước khi gửi model nếu quy trình được duyệt.
- Chính sách retention ngắn, hiển thị rõ cho người dùng; xóa phiên có thể xóa dữ liệu liên quan theo thiết kế.
- LLM output được xem là không tin cậy; escape nội dung, không chạy lệnh do model đề xuất trực tiếp.
- Sandbox không mạng, không mount host/credential, user không đặc quyền, filesystem tạm, quota tài nguyên và timeout.
- Kiểm thử mã nguồn ứng dụng và cấu hình triển khai trước khi pilot; theo dõi lỗi, thời gian xử lý và chi phí model ở dạng tổng hợp.
- Không dùng mã/prompt công ty để huấn luyện mô hình; xác minh điều khoản nhà cung cấp trước khi bật tích hợp.

## 11. Kế hoạch thực hiện theo giai đoạn

Hướng dẫn IT5440 bố trí tiểu luận trong ba tuần. Do đó, bảng dưới đây là kế hoạch **prototype nghiên cứu và báo cáo trong ba tuần**, không phải cam kết triển khai production toàn công ty trong cùng thời gian. Ưu tiên chạy prototype trên dữ liệu tổng hợp/mã nguồn mở; chỉ pilot mã BKplusSoft khi có chấp thuận.

| Tuần | Công việc trọng tâm | Sản phẩm bàn giao | Tiêu chí hoàn tất |
|---|---|---|---|
| 1 — Khảo sát, nghiên cứu, đặc tả | Khảo sát quy trình BKplusSoft; chọn use case/PR Python; đọc VLP và tài liệu liên quan; chốt ≥3 RQs, baseline/metrics; review `docs/srs.md`; chốt grammar literate và thuộc tính kiểm tra; xác nhận dữ liệu/cloud/LLM | Biên bản khảo sát; RQs/phương pháp; SRS và wireframe đã chỉnh; bộ fixture nhiều file | Có xác nhận phạm vi/use case; nguồn dữ liệu và prompt được cho phép hoặc thay bằng dữ liệu tổng hợp; giới hạn CrossHair được định nghĩa |
| 2 — Xây dựng prototype cốt lõi | Dựng app tối thiểu; Python AST và literate converter; trace links prompt–tài liệu–mã; mismatch questions; UI review/confirm; lưu version/provenance | Luồng end-to-end từ một PR/commit mẫu tới tài liệu và xác nhận của người dùng | Câu tài liệu có line references; câu hỏi có bằng chứng; trạng thái chỉ đổi sau thao tác người dùng; case lỗi được hiển thị |
| 3 — Kiểm chứng, đánh giá, báo cáo | API checks/properties; CrossHair với giới hạn; sandbox; so sánh tác vụ baseline/CodeTrust nếu có người tham gia; phân tích kết quả, threats/limitations; hoàn thiện báo cáo, slide, mã nguồn và hướng dẫn | Prototype demo; dữ liệu/fixture hợp lệ; kết quả theo RQs; báo cáo đầy đủ và ngắn; slide; hướng dẫn chạy | Có kết quả có thể lặp lại, nêu rõ counterexample/không tìm thấy trong lượt chạy/inconclusive; có xác nhận công ty nếu báo cáo tuyên bố pilot tại BKplusSoft |

**Sau ba tuần:** Hoàn thiện bảo mật/SSO, backup/restore, monitoring, review pháp lý và triển khai production trên cloud được BKplusSoft chọn. Không đưa mã thật lên môi trường cloud/staging trước khi có quyết định bằng văn bản về provider, region, quyền truy cập, LLM và retention.

## 12. Dữ liệu thử nghiệm và đánh giá

- Khởi đầu bằng repository Python nhỏ, tổng hợp hoặc mã nguồn mở có giấy phép phù hợp; mỗi tác vụ tương ứng một PR/commit/thay đổi xuyên nhiều file.
- Tạo cặp prompt/yêu cầu và thay đổi: đúng yêu cầu, thiếu điều kiện biên, sai xử lý lỗi, sai xác thực/ủy quyền ở mức an toàn, sai kiểu dữ liệu/validation; lỗi có thể nằm ở file trực tiếp đổi hoặc tương tác với dependency liên quan. Chuẩn bị trace chuẩn giữa yêu cầu, mệnh đề hành vi và vị trí mã.
- Để người có chuyên môn lập nhãn lỗi và xác nhận đáp án chuẩn trước đánh giá.
- Mỗi tác vụ ghi nhận: phát hiện đúng/sai, thời gian, số lần sửa mô tả, test được chấp nhận, đánh giá hữu ích.
- Đánh giá riêng độ bao phủ và độ chính xác của liên kết truy vết prompt–tài liệu–mã; phân tích câu hỏi xác thực có giúp tìm sai khác hay gây cảnh báo sai.
- Chỉ dùng project code nội bộ sau khi có chấp thuận, xác định nơi xử lý/lưu trữ, retention và người có quyền truy cập.
- Báo cáo giới hạn của tập dữ liệu, người tham gia và model; không khái quát quá mức.

## 13. Rủi ro và giảm thiểu

| Rủi ro | Giảm thiểu |
|---|---|
| Mã công ty rò rỉ qua LLM/cloud/log | Phê duyệt kiến trúc và provider trước; chế độ dữ liệu tổng hợp; không log nội dung; retention ngắn |
| Tài liệu hoặc trace link sai nhưng nghe hợp lý | Sinh phần cấu trúc bằng quy tắc xác định khi có thể; mọi mệnh đề trỏ về mã; trace links có nguồn; người dùng xác nhận; đo precision/recall và giữ trạng thái chưa xác minh |
| Prompt nguồn không đầy đủ/không tồn tại | Phân biệt prompt gốc với tiêu chí do người dùng nhập lại; không dựng trace giả; ghi mức bao phủ và giới hạn |
| Câu hỏi LLM gây nhiễu | Chỉ hỏi về liên kết có bằng chứng; hiển thị lý do/nguồn; đo precision, thời gian rà soát và mức hữu ích |
| Thực thi mã độc trong test runner | Container tách biệt, không mạng, không credential, quota/timeout, image tối thiểu và xóa sau chạy |
| Scope quá rộng | Chốt Python và một PR/commit mỗi phiên; giới hạn số file/dung lượng/độ sâu dependency; không phân tích repo không giới hạn hay tích hợp CI tự động |
| Phụ thuộc một model/provider | LLM gateway và schema độc lập; fallback bằng chế độ phân tích cấu trúc không LLM |
| Chi phí/độ trễ model | Giới hạn đầu vào, tác vụ bất đồng bộ, cache có kiểm soát, ngân sách pilot và đo chi phí |
| Không đại diện quy trình BKplusSoft | Khảo sát trước khi thiết kế; xác nhận một use case và người dùng pilot |
| Cloud không được phép cho mã nội bộ | Không đưa mã nội bộ lên staging trước phê duyệt; giữ môi trường phát triển bằng dữ liệu giả |

## 14. Quyết định cần BKplusSoft xác nhận trước khi dùng dữ liệu thật

1. Cloud/provider và region được phép; deployment public-access có bị cấm không.
2. SSO/IdP và phương thức quản lý danh tính cần tích hợp.
3. Có được gửi mã nguồn tới LLM bên thứ ba không; nếu có thì provider/model và điều khoản nào được phép.
4. Mã nguồn có được lưu không, retention tối đa, yêu cầu xóa và sao lưu.
5. Repository/API Python mẫu, framework và test runner hiện dùng (ví dụ pytest) có thể dùng cho pilot.
6. Ai phê duyệt pilot và ai có quyền truy cập kết quả.

Trong khi chờ các quyết định này, phát triển và demo chỉ dùng dữ liệu giả/tổng hợp hoặc mã nguồn mở phù hợp.

## 15. Tiêu chí nghiệm thu MVP

- Người dùng được phép đăng nhập và tạo/xóa phiên rà soát.
- Có thể tạo phiên từ một PR/commit cụ thể trong repository Python và nhập prompt/yêu cầu liên quan.
- Hệ thống phân tích diff cùng tập file phụ thuộc trong giới hạn cấu hình, thể hiện đường truy vết xuyên file và tạo mô tả hành vi có tham chiếu file/dòng.
- Tài liệu hành vi có cú pháp/cấu trúc được mô tả trong SRS; liên kết hai chiều từ prompt/yêu cầu tới câu tài liệu và mã được lưu/hiển thị, trường hợp không có prompt nguồn được đánh dấu rõ.
- Hệ thống nêu câu hỏi xác thực tập trung với bằng chứng; người dùng có thể sửa, xác nhận, bác bỏ hoặc để chưa rõ từng mệnh đề.
- Chỉ sinh kiểm tra API/thuộc tính và gợi ý kiểm thử từ phần đã được người dùng xác nhận; có phê duyệt trước khi chạy.
- Chạy thử nghiệm trong sandbox với mạng tắt và giới hạn tài nguyên; kết quả truy vết về mục liên quan.
- Có thể chạy CrossHair trên các thuộc tính Python đã xác nhận trong bound đã cấu hình; báo cáo counterexample hoặc kết quả/giới hạn của checker. Unit test không được trình bày như kết quả model checking.
- Chính sách không lưu/retention, logging không chứa mã và xóa phiên được mô tả, cấu hình và kiểm tra.
- Có staging cloud được công ty phê duyệt hoặc demo cloud chỉ sử dụng dữ liệu tổng hợp.
- Có báo cáo pilot với phương pháp, số liệu, hạn chế và phản hồi người dùng.

## 16. Hạng mục triển khai tiếp theo

1. Xin BKplusSoft xác nhận các quyết định trong mục 14 và chọn một use case pilot.
2. Chuyển mục tiêu/phạm vi/câu hỏi nghiên cứu thành đề cương được giảng viên và công ty duyệt.
3. Rà soát bản SRS nháp tại [`docs/srs.md`](docs/srs.md) với BKplusSoft/giảng viên; chốt use case, nguồn PR Python, cloud/data policy và các giới hạn CrossHair; sau đó hoàn thiện wireframe.
4. Tiếp tục prototype local trong [`codetrust/`](codetrust/) bằng repository Python nhiều file tại [`demo-repo/`](demo-repo/); hiện chưa có xác thực hoặc lưu trữ bền vững.
5. Chuyển spike HTML/JS + Python stdlib sang stack sản phẩm đã chọn (React + Node API, Python AST/CrossHair worker), sau khi luồng trải nghiệm được góp ý; bổ sung Git base/head diff ingestion và nâng trace links từ lexical candidate thành retrieval/judge theo thiết kế VLP.
6. Triển khai API checks và CrossHair bounded model checking trên thuộc tính đã xác nhận; bổ sung test sandbox.
7. Triển khai staging sau khi cloud và điều kiện xử lý dữ liệu được phê duyệt.

## 17. Tuân thủ hướng dẫn tiểu luận IT5440

Kế hoạch này thuộc hướng **đánh giá triển khai thực tế** tại BKplusSoft theo phân loại trong `docs/course/HuongDanTieuLuan 2026.pdf`; cần xác nhận chính thức mã hướng/đề tài với giảng viên. Hướng dẫn yêu cầu nghiên cứu bài báo và tài liệu liên quan, xác định từ khóa, khảo sát hiện trạng công ty, xây dựng tối thiểu ba RQs, phương án và đo lường đánh giá, nêu đóng góp cùng triết lý nghiên cứu, và báo cáo thực nghiệm có đủ chi tiết để thấy hiệu quả triển khai tại doanh nghiệp. Cần có xác nhận/cho phép của công ty đối với dữ liệu và pilot. Vì vậy, chỉ xây demo phần mềm mà không khảo sát, thử nghiệm và đánh giá sẽ chưa đáp ứng hướng triển khai thực tế.

Khi soạn báo cáo đầy đủ, phải theo hướng dẫn PDF: trang bìa theo mẫu; cam kết trung thực; mục lục; danh sách bảng, hình và từ viết tắt; nội dung; phụ lục nếu có; tài liệu tham khảo. Quy cách gồm Times New Roman Unicode 13 pt (hoặc tương đương LaTeX), giãn dòng 1.5, lề trên 3.5 cm, dưới 3 cm, trái/phải 2.5 cm; tiêu đề chương/mục đúng cỡ và kiểu chữ hướng dẫn; đánh số đề mục tối đa bốn cấp, bảng/hình theo chương; viết tắt được giải nghĩa ở lần đầu; trích dẫn nguồn trong ngoặc vuông và chỉ liệt kê tài liệu thực sự được trích dẫn. Báo cáo ngắn cần theo cấu trúc bài báo khoa học gồm giới thiệu/đóng góp, nghiên cứu liên quan, cơ sở lý thuyết, giải pháp, cài đặt-thực nghiệm-đánh giá, kết luận.

Đề cương nội dung báo cáo thực nghiệm sẽ tổ chức theo RQs: (1) bối cảnh và hiện trạng tại BKplusSoft; (2) bài báo VLP và nghiên cứu liên quan; (3) RQs, phương pháp và đóng góp; (4) thiết kế CodeTrust, gồm ngôn ngữ tài liệu và trace links; (5) cài đặt; (6) thiết kế pilot/dataset/đối chứng và thước đo; (7) kết quả theo từng RQ; (8) thảo luận, giới hạn, quyền riêng tư và hiệu lực; (9) kết luận. Cần trích dẫn bài VLP và mọi nguồn liên quan theo đúng định dạng hướng dẫn; không khẳng định kết quả chưa đo được.


## Phân công đề xuất (cần nhóm xác nhận)

Phân công dựa trên việc còn mở theo checklist; chưa dựa trên năng lực từng người. Mỗi việc cần có test hoặc dữ liệu chạy được trước khi tick. Thành viên chỉnh phần của người khác phải báo trước để tránh xung đột.

| Thành viên | MSHV | Phụ trách chính | Bước | Sản phẩm bàn giao | Phụ thuộc |
|---|---|---|---|---|---|
| Phạm Văn Chí | 20252776M | Điều phối, tích hợp, review PR, S11 phần SRS/README, chốt phạm vi nghiệm thu | S11 | Ma trận yêu cầu → bài báo → thành phần → bằng chứng; SRS/README khớp mã | Cần kết quả của mọi người |
| Trần Duy Mẫn | 20252638M | Prompt hierarchy, embedding top-3, judge, lưu ứng viên bị bác bỏ, ca unit không liên kết; chạy benchmark LLM khi API khả dụng | S05, S03 (phần chạy LLM) | Test có mô hình giả lập và có mô hình thật; `reports/s03_llm.json` | Quota OpenAI hết lỗi 429 |
| Nguyễn Minh Phương | 20252637M | Mở rộng corpus S03 (thêm ca, ca nhiều file), kiểm tra không rò oracle, chấm điểm | S03 | Corpus lớn hơn, báo cáo precision/recall theo nhóm Bảng II | Không |
| Nguyễn Nhật Minh | 20252093M | API knowledge base: mở rộng mục, đối chiếu từng mục theo phiên bản Python đích, đo precision/recall verifier API | S06 | KB có nguồn/phiên bản đã kiểm chứng, test mở rộng | Không |
| Lê Tuấn Đạt | 20252796M | CrossHair: sinh pre/post từ mệnh đề đã xác nhận, hỗ trợ phương thức trong lớp, sandbox (container) và giới hạn tài nguyên | S07 | Worker cô lập, test counterexample/timeout/unknown | Không |
| Bùi Tú Hoàng | 20252581M | Vòng đề xuất sửa, diff, snapshot mới, xác nhận lại và kiểm tra lại | S08 | Endpoint và giao diện vòng sửa, test end-to-end | S07 (kết quả CrossHair), S05 |
| Lê Văn Lợi | 20252781M | Giao diện: lịch sử, báo cáo, điều hướng từ finding tới mã, kiểm thử trình duyệt tự động | S09 | Kiểm thử giao diện trong trình duyệt, báo cáo xuất được | Không |

Việc chung:
- S04 còn lại (decorator, f-string, đánh giá bản dịch với người dùng): Nguyễn Minh Phương và Lê Văn Lợi.
- S10 (thực nghiệm baseline, ablation, pass@1, token, thời gian): Trần Duy Mẫn và Nguyễn Minh Phương chạy; Phạm Văn Chí tổng hợp. Cần S03, S05 xong và API khả dụng.
- Nghiên cứu người dùng và báo cáo tiểu luận (RQ, khảo sát, Likert): cả nhóm; Phạm Văn Chí tổng hợp báo cáo. Cần người tham gia và chấp thuận dữ liệu.

## Giải thích các bước S01–S11 (dành cho thành viên mới)

Bối cảnh: bài báo VLP đề xuất cho AI sinh mã, rồi dịch mã thành mô tả ngôn ngữ tự nhiên có cấu trúc (tài liệu literate). Người dùng đọc mô tả, so với yêu cầu ban đầu (prompt), xác nhận hoặc sửa. Phần đã xác nhận được dùng để kiểm tra mã bằng công cụ. CodeTrust làm lại quy trình đó cho mã Python trong một PR hoặc commit.

Luồng của CodeTrust: prompt + mã Python → mô tả hành vi tiếng Việt → nối từng ý trong prompt với từng mô tả mã → nêu câu hỏi ở chỗ có thể lệch → người dùng xác nhận → kiểm tra API và CrossHair → (đề xuất) sửa mã.

| Bước | Nói đơn giản | Ví dụ cụ thể | Trạng thái |
|---|---|---|---|
| S01 | Đối chiếu bài báo với mã: mục nào của bài báo đã có, đã giản lược hay chưa có | Bảng I của bài báo tương ứng `LiterateVisitor` trong `server.py` | Xong |
| S02 | Tái tạo Hình 3 của bài báo: ví dụ AI sao chép tệp nhưng làm mất tệp nguồn khi trùng tên | `reproduction/figure3.py` và `tests/test_figure3.py` | Xong |
| S03 | Có bộ ca thử để đo bộ phát hiện sai lệch. Có 7 loại sai (Bảng II): thiếu bước, thừa bước, prompt thiếu đặc tả, thiếu kiến thức miền, sai thao tác, sai giá trị, sai luồng | `benchmark/cases.py` có mã `min(scores)` trong khi prompt nói "highest"; đáp án ở `oracle.py`, tách khỏi dữ liệu đưa cho bộ phát hiện | Một phần, chưa chạy với LLM thật |
| S04 | Dịch mã Python thành câu mô tả theo quy tắc cố định (không dùng AI), và có cấu trúc cha-con | `if x < 0: raise ValueError` thành "Nếu `x < 0` thì ...", "Phát sinh `ValueError`" | Một phần |
| S05 | Chia prompt thành các ý nhỏ, tìm 3 mô tả mã giống nhất cho mỗi ý (embedding), nhờ LLM xác nhận có thật sự liên quan không | Ý "convert to lowercase" không nối được với mô tả nào, thì nghi ngờ thiếu bước | Mã có, chưa kiểm chứng (cần API) |
| S06 | Kho kiến thức về cách dùng đúng API và bộ kiểm tra tự động | `math.sqrt(-4)` hoặc `open(f, 'rw')` bị báo sai theo tài liệu Python | Một phần |
| S07 | Chạy CrossHair (công cụ tìm đầu vào làm mã sai) trên khẳng định mà người dùng đã xác nhận | `assert x != 7` thì CrossHair tìm ra x = 7 | Một phần |
| S08 | Khi tìm thấy lỗi, đề xuất sửa mã, hiện diff, kiểm tra lại | Chưa có | Chưa làm |
| S09 | Giao diện web dùng được từ đầu đến cuối: lịch sử, báo cáo, điều hướng, nút chạy kiểm tra | Bước 4 trên giao diện đã có nút phê duyệt và chạy CrossHair | Một phần |
| S10 | Thực nghiệm đo hiệu quả: so với baseline (không dùng CodeTrust), ablation (tắt từng thành phần), precision, pass@1, token, thời gian | Chưa có số liệu | Chưa làm |
| S11 | Đồng bộ tài liệu: SRS, README, ghi chú triển khai, báo cáo kết quả và giới hạn | Tài liệu phải khớp với mã chạy thật | Chưa làm |

Thuật ngữ:
- Mismatch: chỗ mã không khớp prompt. Detector là bộ phát hiện mismatch.
- Trace link: liên kết một ý của prompt với một mô tả mã.
- Oracle: đáp án chuẩn dùng để chấm điểm; tuyệt đối không đưa cho detector.
- Precision: trong các cảnh báo, bao nhiêu phần trăm đúng. Recall: trong các lỗi thật, bao nhiêu phần trăm được phát hiện.
- Counterexample: đầu vào cụ thể làm khẳng định sai. "Không tìm thấy counterexample" không có nghĩa là mã đúng.
- Ablation: tắt từng thành phần để xem thành phần đó đóng góp bao nhiêu.
- pass@1: tỷ lệ mã đúng ngay lần sinh đầu tiên.

Cách bắt đầu: chạy `make test`, rồi `make run` và mở http://127.0.0.1:8000. Bấm "Tải ví dụ Hình 3" và đi qua các bước trên giao diện. Đọc `docs/implement_notes.md` để biết từng phần được làm thế nào và giới hạn ra sao.
