# Cập nhật ngày 16/11/2026

Đã đối chiếu phương pháp với mục III–V, Bảng I–II và Hình 3 của bài báo. Đã bổ sung ma trận tái tạo, giai đoạn triển khai và tiêu chí nghiệm thu vào plan.md và srs.md.

Đã triển khai EXT-01 trong vlp.py và app.js. Pipeline ghi total_units, analyzed_units và truncated khi áp dụng giới hạn 200 doc units. Giao diện hiển thị số mệnh đề thực sự được phân tích khi bị cắt.

Còn phải triển khai bộ ca tái tạo Hình 3 và taxonomy, grammar literate đầy đủ, API knowledge base, worker CrossHair, vòng sửa, lịch sử quyết định và đánh giá benchmark. Các kết quả định lượng của tác giả chưa được tái lập trong workspace này.

# CodeTrust — Implementation Notes

File này ghi nhận các phần đã thực sự hoàn tất, các quyết định đã chốt và phần còn chờ. Chỉ chuyển hạng mục sang “Hoàn tất” khi có artifact hoặc triển khai có thể kiểm tra được.

## Trạng thái hiện tại

- [x] Đọc danh sách tài liệu trong workspace và nhận diện bài nghiên cứu trọng tâm: `Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming` (`papers/2607.02333v1.pdf`).
- [x] Chốt tên sản phẩm/đề tài theo yêu cầu người dùng: **Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft**.
- [x] Cập nhật phạm vi kỹ thuật theo quyết định mới: mã mục tiêu là Python trong một PR/commit nhiều file; dùng CrossHair cho bounded model checking theo nguyên mẫu bài báo. React vẫn là lựa chọn giao diện; Node.js/TypeScript nếu dùng chỉ là backend của CodeTrust, không phải ngôn ngữ mã được phân tích.
- [x] Cập nhật phạm vi theo yêu cầu: mỗi phiên xử lý một PR hoặc commit/thay đổi cụ thể, phân tích diff và lần theo các file/module liên quan trong giới hạn cấu hình; không giới hạn thành phân tích toàn bộ repository.
- [x] Rà soát nội dung bài VLP và cập nhật kế hoạch để bám sát cơ chế cốt lõi: tài liệu hành vi có cấu trúc, trace links prompt–tài liệu–mã, mismatch detection/câu hỏi xác thực tập trung, xác nhận/chỉnh sửa của con người, suy ra API checks/thuộc tính đã xác nhận. Ghi bằng chứng bài báo dùng Python/CrossHair (Hình 1, tr. 1–2; §IV-D, tr. 7) và chuyển mã mục tiêu CodeTrust sang Python theo quyết định người dùng.
- [x] Rà soát `HuongDanTieuLuan 2026.pdf` và ghi vào kế hoạch các yêu cầu của hướng đánh giá triển khai thực tế, tối thiểu ba RQs dự kiến, khảo sát công ty, đánh giá có đo lường/xác nhận, bố cục và quy cách báo cáo.
- [x] Soạn/cập nhật kế hoạch chi tiết tại [`plan.md`](plan.md): bối cảnh, mục tiêu, phạm vi, luồng sử dụng, chức năng, kiến trúc cloud-portable, an toàn, giai đoạn, đánh giá, rủi ro, tiêu chí nghiệm thu, liên kết với VLP và yêu cầu tiểu luận.
- [x] Soạn SRS nháp tại [`srs.md`](srs.md): vai trò, đầu vào/luồng PR nhiều file, 12 nhóm yêu cầu chức năng, giao diện, dữ liệu/API, bảo mật/cô lập CrossHair, nghiệm thu và quyết định còn mở.
- [x] Điều chỉnh lịch trong [`plan.md`](plan.md) theo khung tiểu luận ba tuần của hướng dẫn; tách prototype/báo cáo khỏi triển khai production toàn công ty.
- [x] Bắt đầu local prototype trong [`codetrust/`](codetrust/): Python AST-to-literate slice, multi-file lexical trace candidates, reviewer actions, fictional PR sample, web UI, source/file limits, loopback-only server.
- [x] Prototype nhận diện rõ file AI-generated so với file ngữ cảnh; mọi candidate trace hiện chỉ dựa trên lexical overlap và được gắn nhãn cần reviewer kiểm tra.
- [x] Tạo repository demo độc lập tại [`demo-repo/`](demo-repo/), khởi tạo Git, commit baseline và nhánh `ai-generated/positive-total-validation` với thay đổi Python nhiều file cùng prompt/tiêu chí chấp nhận.
- [x] Theo yêu cầu người dùng, tích hợp commit README ban đầu đã có trên remote rồi push thành công cả `main` và `ai-generated/positive-total-validation`; hai nhánh đang track `origin`, working tree sạch.
- [x] Khởi tạo Git riêng trong [`codetrust/`](codetrust/), tích hợp README khởi tạo sẵn có trên remote, push prototype `54bd826` và sửa README hướng dẫn clone/run bằng commit `c01029f`; nhánh `main` đã đồng bộ với `origin`.
- [x] Sửa lỗi phân tích do gắn nhãn phạm vi AI trước khi tạo danh sách statements; bổ sung traceback an toàn không in source vào log; push commit `c78ca85` lên `codetrust` origin/main.
- [x] Ghi rõ cloud/provider chưa được chọn và không sử dụng mã nội bộ hoặc LLM bên thứ ba cho đến khi có phê duyệt; có thể tiếp tục bằng dữ liệu giả/tổng hợp.

## Chưa triển khai

- [ ] Chưa khảo sát/quy trình phỏng vấn tại BKplusSoft; chưa xác nhận use case cụ thể.
- [ ] Chưa có SRS được phê duyệt hay wireframe; local prototype mới là spike, chưa phải bản được BKplusSoft nghiệm thu.
- [x] Có SRS bản nháp v0.1; chưa được BKplusSoft/giảng viên duyệt.
- [ ] Chưa có authentication, database schema/durable storage, Git PR diff ingestion hay CrossHair sandbox worker.
- [ ] Chưa chạy bộ kiểm thử hay đánh giá người dùng.
- [ ] Chưa chọn cloud, region, identity provider, LLM provider/model hay retention thực tế.
- [ ] Chưa triển khai staging/production; chưa chạy pilot hoặc đánh giá người dùng.

## Quyết định đang dùng làm giả định trong kế hoạch

- Giao diện: React + TypeScript.
- Backend: Node.js + TypeScript.
- Dữ liệu MVP: một prompt/yêu cầu và một PR/commit/thay đổi Python; phân tích diff cùng các dependency liên quan xuyên nhiều file với giới hạn dung lượng, số file và độ sâu truy vết.
- Phương pháp cốt lõi theo VLP: tài liệu hành vi có cú pháp/cấu trúc kiểm soát; liên kết prompt/yêu cầu–tài liệu–mã; LLM gợi ý mismatch/câu hỏi rà soát có bằng chứng; con người xác nhận; kiểm tra được suy ra từ nội dung đã xác nhận.
- Tuyên bố mức đảm bảo phải phản ánh triển khai thật: unit/integration test không tương đương model checking; dùng CrossHair cho assertion/thuộc tính được hỗ trợ, ghi lại version/cấu hình chạy, phân biệt có counterexample, không tìm thấy counterexample trong lượt chạy, inconclusive/unsupported và timeout.
- Hướng tiểu luận giả định: đánh giá triển khai thực tế tại BKplusSoft; có ba RQs dự thảo trong plan, cần xác nhận với giảng viên/công ty.
- Kiến trúc MVP: modular monolith cùng worker tách biệt cho tác vụ không tin cậy; PostgreSQL; Docker; sandbox cô lập cho chạy test.
- Cloud: portable, chưa gắn với AWS/Azure/GCP hay nền tảng cụ thể; cần phê duyệt của BKplusSoft trước dữ liệu thật.

## Nhật ký cập nhật

### 2026-11-11

- Tạo `plan.md` và `implement_notes.md` làm baseline kế hoạch; sau đó cập nhật phạm vi từ một hàm/tệp sang một PR/commit cụ thể xuyên nhiều file.
- Cập nhật plan theo mô tả VLP đã rà soát; thêm trace links, tài liệu có cấu trúc, câu hỏi xác thực, human validation, kiểm tra dẫn xuất và ranh giới rõ giữa test với model checking.
- Đối chiếu phần triển khai trong paper: tài liệu literate theo cú pháp, trace link đơn vị hành vi, mismatch detection, property checks và CrossHair cho Python; bằng chứng trang/mục được ghi vào plan.
- Theo quyết định mới của người dùng, chuyển ngôn ngữ mã mục tiêu từ TypeScript/JavaScript sang Python và dùng CrossHair; phân biệt rõ stack xây CodeTrust (React, có thể dùng Node.js/TypeScript cho API) với ngôn ngữ repository được phân tích (Python).
- Tạo SRS v0.1 làm đầu vào review; các giới hạn cloud, repository/prompt mẫu, auth, retention, LLM provider và CrossHair vẫn đang mở.
- Tạo prototype local đầu tiên; source được xử lý trong memory, không ghi mã vào log và không thực thi mã tải lên. Trace links hiện là heuristic lexical overlap, không phải phương pháp LLM của bài báo; CrossHair/LLM/cloud chưa kết nối.
- Local spike hiện dùng HTML/CSS/JavaScript tĩnh và Python stdlib để có thể chạy không cài dependency; đây chưa phải stack sản phẩm React + Node API đã đề xuất.
- Demo repo đã được push lên remote đã cấu hình. Nhánh feature có thể dùng làm nguồn cho PR; chưa tạo PR.
- Repo CodeTrust đã push local prototype lên remote; chưa chạy tests, chưa triển khai cloud và chưa kết nối CrossHair/LLM.
- Đọc hướng dẫn tiểu luận và đưa yêu cầu của hướng triển khai thực tế, RQs, đánh giá tại công ty và quy cách báo cáo vào plan.
- Tạo source code cho local prototype; chưa chạy bộ kiểm thử hay đánh giá người dùng.
- Tăng cỡ chữ và line-height cho nội dung chính, biểu mẫu, truy vết, trạng thái và mã nguồn trong CodeTrust để dễ đọc hơn; commit `a985e44` đã push lên `origin/main`.
- Việt hóa nhãn, hướng dẫn, trạng thái và thông báo thao tác trên giao diện CodeTrust; giữ nguyên các tên kỹ thuật như Python, AST và CrossHair; commit `a07e7f1` đã push lên `origin/main`.

- Bắt đầu tái tạo một phần VLP trong CodeTrust: AST-to-literate tiếng Việt có giữ nguyên biểu thức/mã nguồn, nhóm tài liệu theo hàm/lớp; prompt decomposition giữ trích dẫn chính xác và phân cấp; embedding retrieval top-3, LLM trace-link judge và phát hiện mismatch theo taxonomy. Model mặc định ghim `gpt-5.4-2026-03-05`, embedding `text-embedding-3-small`.
- Đọc khóa `OPENAI_API_KEY` từ `.env` workspace bằng loader phía máy chủ; khóa không hiển thị, không ghi log, không đưa vào Git. Mặc định không gửi dữ liệu ra ngoài; cần checkbox đồng ý rõ ràng cho từng phiên.
- Thêm 5 kiểm thử cho AST translation, prompt-unit quote/hierarchy, cosine similarity và điều kiện consent; tất cả qua, `py_compile`, `node --check` và `git diff --check` cũng qua.
- Thử tích hợp trực tiếp bằng PR mẫu giả lập; OpenAI trả HTTP 429 liên tục sau retry/backoff. Chưa thu được kết quả decomposition/trace/mismatch từ model. Không gửi mã BKplusSoft/khách hàng trong lượt thử.
- Chưa thể gọi đây là reproduce hoàn chỉnh: còn thiếu VLP grammar đầy đủ, repair/code-generation loop, API knowledge-base verifier, CrossHair worker và đánh giá benchmark/user study.
- Đã push phần tái tạo một phần và kiểm thử lên `codetrust` origin/main bằng commit `4d366c0`; repository sạch sau push.

## Tích hợp Hình 3

CodeTrust tải mẫu qua nút **Tải ví dụ Hình 3**. Route chỉ cung cấp prompt diễn giải và hàm lỗi, oracle ở bộ kiểm thử. Đã chạy 11 kiểm thử, kiểm tra cú pháp JavaScript và git diff --check. Phần đánh giá bằng mô hình thật và kiểm tra trình duyệt còn mở.
