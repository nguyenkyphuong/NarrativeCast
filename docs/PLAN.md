# PLAN — NarrativeCast (mỗi giai đoạn = 1 session Claude Code riêng)

Đây là khung khởi đầu. Từ S1 trở đi, Claude được viết lại nội dung các giai đoạn sau cho phù hợp với phương pháp đã chọn (ghi lý do vào DECISIONS.md). Mỗi giai đoạn chỉ ghi **mục tiêu** và **tiêu chí xong**, không áp phương pháp.

Công cụ có thể dùng: 🟣 Claude Code · 🟢 Codex CLI (ChatGPT Plus) · 🔵 Antigravity CLI `agy` (Google AI Pro) · 💬 ChatGPT/Gemini web, Claude tự điều khiển qua Chrome bằng skill `/web-llm`. Claude tự quyết dùng công cụ nào cho việc nào.
Model Claude: **Opus** cho S1, S2, S4, S5, S6; **Sonnet** cho phần còn lại.

---

## S0 — Môi trường & khung repo · Sonnet ✅
- Mục tiêu: môi trường Python tái lập được, khung repo theo CLAUDE.md §6, lệnh chạy test.
- [x] **Done khi**: test rỗng chạy xanh, commit đầu tiên.

## S1 — Tổng quan tài liệu & phát biểu bài toán · **Opus** ✅
- Mục tiêu: hiểu các nghiên cứu **gần đây (ưu tiên từ 2023)** sát nhất với bài toán, rồi **tự chọn** định nghĩa, dữ liệu cần có, phương pháp, baseline và cách đánh giá dựa trên đó.
- Gợi ý: nhờ Gemini Deep Research và ChatGPT (suy luận cao) qua `/web-llm` để mở rộng tìm kiếm và phản biện; tự kiểm tra từng paper có thật và đúng năm.
- [x] **Done khi**:
  - `docs/01_literature.md`: các công trình liên quan (đa số từ 2023 trở đi; bài cũ hơn chỉ khi là nền tảng, có ghi lý do), mỗi cái có nguồn kiểm tra được, và bảng "họ làm gì / dùng được gì cho đề tài".
  - `docs/01_problem.md`: phát biểu hình thức mọi điểm ở CLAUDE.md §2, kèm lý do và nguồn.
  - `docs/DECISIONS.md`: các lựa chọn chính kèm nguồn và phương án đã loại.
  - Các mục S2–S10 bên dưới được viết lại cụ thể theo các lựa chọn này.
  - `reports/refs.bib`.

## S2 — Dữ liệu · **Opus** ✅
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–20/12/2026 (`docs/01_problem.md` §0–1). Không mở rộng chủ đề.
- [x] Script tải `open-index/hacker-news` theo tháng, chỉ lấy cột được phép; ghi revision và mã băm. Bỏ `score`, `descendants`, `kids`, `dead`, `deleted`.
- [x] Dựng thread gốc từ `parent`; làm sạch HTML; băm tác giả bằng khóa bí mật không commit.
- [x] Bộ lọc chủ đề chỉ nhìn văn bản và tổ tiên của nó. Đo precision trên 200 văn bản và ước lượng phần bị bỏ sót.
- [x] Kiểm tra độ đầy đủ từng ngày, bản trùng, văn bản dài/ngắn, tập trung theo tác giả và thread.
- [x] Quyết định có nối dữ liệu 22/08–12/2026 từ API chính thức không, **trước khi** xem bất kỳ kết quả nào.
- [x] Khám phá nội dung chỉ trên dữ liệu tới 06/2025; với 2026 chỉ xem số lượng và độ đầy đủ.
- [x] **Done khi**: qua cổng **G1**; dữ liệu tải lại được bằng một lệnh; `docs/02_data.md` có hình, nguồn, điều khoản, hạn chế.

## S3 — Tiền xử lý & biểu diễn văn bản · Sonnet ✅
- [x] So hai đơn vị văn bản: cả bình luận, và câu/đoạn chứa ý kiến.
- [x] So 3 mô hình embedding: MiniLM (2021, mốc chống rò rỉ), EmbeddingGemma-300M, Qwen3-Embedding-0.6B; thêm phương án nhận biết lập trường.
- [x] Bộ kiểm tra nhỏ trên dữ liệu train: cặp cùng mệnh đề, cặp trái lập trường, cặp khác mệnh đề. Chọn theo khả năng tách ba loại này.
- [x] Lưu embedding theo tháng kèm mã băm của mô hình và văn bản; ghi ngày phát hành từng mô hình.
- [x] Thêm ngoài kế hoạch: Qwen3-Embedding-4B, hai vòng xác nhận trên bài neo mới, người chấm 50 cặp; làm lại bộ lọc S2 (vòng từ khóa rộng hơn, bốn thành phần, đo lại trên eval5 và mẫu ngoài ứng viên).
- [x] **Done khi**: chạy lại bằng một lệnh, có cache, có bảng so sánh, lựa chọn ghi vào DECISIONS.md.

## S4 — Phát hiện & theo dõi narrative theo thời gian · **Opus** ✅
- [x] Kho narrative bền vững: khởi tạo 01–03/2023, cập nhật mỗi thứ Hai, có bán kính, ngưỡng từ chối, sinh, ngủ, tách, nhập.
- [x] Ablation nối narrative: chỉ độ tương đồng, so với thêm độ phủ hai chiều.
- [x] So ít nhất 3 cách: gom lại + ghép (đối chứng), k-means khởi động ấm, và gom theo mật độ hoặc ngưỡng bán kính; thử đồng thuận nhiều seed để nâng độ ổn định.
- [x] LLM viết câu mệnh đề từ bằng chứng trước T; mô hình thứ hai chấm: đúng mệnh đề, lẫn lập trường, narrative hay chỉ là topic. Mẫu khoảng 500 cặp, ghi rõ ai/mô hình nào chấm và độ đồng thuận.
- [x] Độ phủ ứng viên cho narrative mới (§6).
- [x] Test xóa/xáo trộn dữ liệu từ T trở đi.
- **Done khi**: qua **G2, G3, G5**; có hình dòng thời gian narrative; `leakage-auditor` không còn lỗi nghiêm trọng.

## S5 — Nhãn, đặc trưng, baseline & khung đánh giá · **Opus** ✅
- [x] **Làm trước tiên:** chốt luật nổi bật và ứng viên từ `reports/tables/s4_candidates.md` (luật hiện nay gần như không có nhãn dương cho h = 3).
- [x] Nhãn chính, nhãn chặt, burst; bảng chéo giữa chúng; độ nhạy K = 5/10, sàn, W = 14/28.
- [x] Mô phỏng null: thị phần không đổi, có phụ thuộc theo thread, chạy lại cả khâu chọn ứng viên.
- [x] Khung cuốn chiếu với luật nhãn chín T + h ≤ T'; đặc trưng tầng T và T+X.
- [x] Các baseline ở §7, kể cả quay về trung bình và BERTrend phỏng theo.
- [x] Bootstrap theo khối tuần; tính MDE; rồi **khóa** định nghĩa và giả thuyết bằng một commit có tag.
- [x] **Done khi**: qua **G4** (bản sửa; bản đầu trượt); bảng baseline trên validation trong `reports/tables/`; test vẫn chưa mở.

## S6 — Mô hình chính · **Opus** ✅ (H1 không đạt)
Đọc trước: `docs/05_design.md` §12–13 (giao thức khóa). Không đổi luật nhãn, horizon, G4 hay H1. Validation đã chấm một lần, không chọn gì theo nó.
- [x] Tầng ngữ nghĩa S: **tự do chọn phương pháp** (đặc trưng, cách biểu diễn, cách đưa vào mô hình), dựa trên tài liệu gần đây và số liệu train. Không có hướng nào được áp sẵn; danh sách ở `01_problem.md` §7 chỉ là ý ban đầu. Mọi thử nghiệm chỉ trên train cuốn chiếu.
- [x] Đối thủ phải vượt: logistic T/T+X **và** "quay về trung bình". Cùng bộ học, cùng 4 cấu hình, cùng hiệu chuẩn cho T, T+X, T+X+S. Ghi lại số bộ đặc trưng đã thử.
- [x] Tính lại MDE cho cặp của H1 trên train; khóa tầng S bằng commit có tag **trước** khi mở test.
- [x] Mở test **một lần**; lưu phiếu dự đoán kèm mã băm.
- [x] Chấm lại H1 bằng nhãn từ bộ gán độc lập: cũng không đạt (`reports/tables/s6_second.md`).
- **Done khi**: bảng kết quả h = 7/14/28 có khoảng tin cậy, H1 được trả lời, có biểu đồ hiệu chuẩn, `leakage-auditor` sạch.

## S6b — Xây mô hình dự báo · **Opus** (**phần quan trọng nhất của đồ án**) ✅ (P1, P2 đạt với nhãn chính, **nhãn thứ hai không xác nhận**; `docs/09_forecast.md`)
**MỤC TIÊU LÀ ĐIỂM 10, hội đồng khó tính. Đây là phần quyết định.** Làm tới nơi tới chốn, không làm cho xong; "chạy được" chưa đủ. Điểm 10 đến từ mô hình tốt thật và bằng chứng đứng vững khi bị hỏi xoáy, không đến từ số được tô đẹp (`CLAUDE.md` §4–5).
Mục tiêu: hệ thống dự đoán được thảo luận của mọi người trong một chủ đề sẽ đi về hướng nào. Session này tự nghiên cứu, tự định nghĩa, tự thiết kế và xây trọn vẹn; chỉ theo `CLAUDE.md`. Lỗi đã mắc trước đó: `docs/s6b_pitfalls.md`.
- **Done khi**: có mô hình dự báo chạy được, biết rõ nó tốt tới đâu, `leakage-auditor` sạch, pytest xanh.

## S7 — Phân tích và chốt kết quả · Opus (viết lại 25/12/2026, `docs/08_direction.md`)
S6 đã làm lấn sang và để lại **bản nháp**: `docs/07_analysis.md`, `docs/07_disclosure.md`, `reports/tables/s7_{main,level,nested,nested_test,errors}.md`. 
- [x] **Làm trước tiên: soát phần làm lấn theo `docs/s7_review_checklist.md`** (tệp đã xong và gỡ, lấy lại ở tag `truoc-don-dep-s7`; kết quả soát ở `07_analysis.md`); chưa xong thì không tick mục nào dưới đây.
- [x] **Phân xử nhãn hướng** (điểm yếu số một, `09_forecast.md` §10): trọng tài thứ ba, khác họ với hai bộ gán, chấm mù một mẫu narrative–tuần đủ cả hai cửa sổ; ghi luật và cỡ mẫu trước. Trả lời: hướng của trọng tài khớp bộ nào, và mô hình có hơn hằng số và công thức trộn theo hướng đó không. Kết quả nào cũng báo. **Kết quả: không xác nhận** (`07_analysis.md` §2).
- [x] **Đặt lại trọng tâm**: câu hỏi chính là "hệ thống dự đoán hướng thảo luận của chủ đề tốt tới đâu, tin được khi nào"; ngữ nghĩa có giúp dự báo không là ablation. Sửa `docs/07_analysis.md` theo đó.
- [x] Phân tích mô hình của S6b.
- [x] Bảng chính: lấy từ S6b (`s6b_v2_*.md`: hướng và số tác giả, đối thủ trộn có hiệu chỉnh), kèm `s6b_ruler.md`; trên test ghi rõ là mô tả. `s7_main.md` chỉ còn là phụ.
- [ ] (đợt 30/11 đã chấm 28/12; còn hai đợt) Chấm dự báo đăng ký trước khi chín (28/12/2026, 04/01, 11/01/2027) theo `reports/registered/2026-12-25_h28_scoring.md`.
- [x] Bảng khai mọi lần mở test và mọi giả thuyết (H1–H8, D1), tách xác nhận với thăm dò.
- [x] Ablation gọn từ kết quả đã có; đường làm thưa đầu vào.
- [x] Phân tích lỗi: tuổi, kích thước, "sự kiện bất ngờ" và "lỗi gán"; 3 case study: đúng, báo động giả, bỏ sót.
- **Done khi**: `docs/07_analysis.md` trả lời câu hỏi trung tâm, `leakage-auditor` sạch, pytest xanh.

## S8 — Demo · Sonnet ✅ (chấm chính thức 28/12, 04/01, 11/01: lệnh ở HANDOFF)
- [x] (chuyển từ S7, người dùng đồng ý 26/12/2026) Chấm **sơ bộ** dự báo đăng ký đợt 30/11 bằng dữ liệu tới hết 25/12, luật ghi trước. Chấm chính thức sau 07:00 các ngày 28/12, 04/01, 11/01 là việc riêng, session nào tới ngày thì làm.
- [x] Hiện **xác suất** và số người dự báo, không chỉ mũi tên tăng/giảm; ghi rõ "theo cách đếm của hệ thống, trọng tài độc lập chưa xác nhận" (`07_analysis.md` §2).
- [x] Chọn tuần và horizon; Top-K, xác suất, câu mệnh đề, văn bản bằng chứng đã ẩn danh; bật/tắt "thực tế sau đó".
- **Done khi**: chạy bằng một lệnh từ kết quả đã lưu, có ảnh chụp màn hình.

## S9 — Báo cáo, slide, vấn đáp · Sonnet
**Yêu cầu của người dùng (26/12/2026)**: viết như một paper. Báo cáo môn học theo **mẫu ACL**; nộp hội nghị **AITI 2027** (https://aiti-conf.org) để được cộng 1 điểm (tính khi **nộp**, không cần được nhận).
- AITI (tra 26/12/2026, xem lại trang trước khi nộp): **không nhận mẫu ACL**. Mẫu IEEE hai cột `\documentclass[conference,a4paper]{IEEEtran}`, tiếng Anh, **tối đa 6 trang gồm cả tài liệu tham khảo**, abstract 150–250 từ, PDF. Hạn (23:59 giờ VN): abstract **19/02/2027**, toàn văn **26/02/2027**, kết quả 12/04, camera-ready 19/04; hội nghị 20–21/05/2027 ở TP.HCM, phải có tác giả trình bày. Nộp qua CMT, hợp nhất là Track 6.
- **Phản biện kín hai chiều**: bỏ tên, trường, email, lời cảm ơn; repo công khai có tên người dùng nên bài nộp không dẫn link repo, dùng bản ẩn danh; cân nhắc đổi tên hệ thống trong bài.
- [x] Bản ACL tiếng Việt (`reports/paper/report.pdf`), slide, QA: xong 26/12/2026.
- [x] Đổi cả bản Việt sang mẫu IEEE và viết bản Anh cùng nội dung (26/12/2026, người dùng yêu cầu): `report.tex`, `aiti.tex`, `report_en.tex`.
- [ ] **S9b**: sau 11/01/2027 thay số chính thức vào cả hai bản; lấy số từ `docs/report_facts.md`.
- [x] Trục bài: dự báo mức thảo luận của narrative, và cách chấm hướng bằng mốc đo độc lập cho thấy nhãn "tăng/giảm so với số vừa đếm" thổi phồng kết quả.
- [ ] Đưa kết quả dự báo đăng ký trước vào bài: đợt 30/11 đã xong (28/12); còn 07/12 (chấm 04/01) và 14/12 (chấm 11/01).
- [ ] Kiểm chính sách khai báo dùng AI của IEEE; khai đúng mức. Người dùng tự tạo tài khoản CMT và tự nộp.
- [x] Đọc toàn văn mọi bài dùng làm luận cứ chính.
- [x] `reports/QA.md` gồm 10 câu hỏi khó trong `docs/external/s1_critique_chatgpt.md`.
- **Done khi**: báo cáo PDF dạng bài báo, slide, QA; mọi con số khớp `reports/tables/`.

## S10 — Kiểm toán cuối · Sonnet
- [x] Lệnh gộp, gói bài nộp, chạy thử từ thư mục trống (26/12/2026).
- [x] Ba mô hình khác nhau chấm hai lần; lỗi lần một đã sửa.
- [x] Sửa lỗi chấm lần hai (`docs/10_sua_theo_cham.md`), soát `leakage-auditor`, tick checklist (28/12/2026).
- [x] Chấm chính thức đợt 30/11, thay số ở mọi tài liệu (28/12/2026).
- [ ] Sau 11/01/2027: sửa `mps`, UInt32 trong tệp khóa.
- **Done khi**: clone sạch chạy lại được, review độc lập (subagent + agent ngoài) không còn lỗi nghiêm trọng, README hoàn chỉnh, `docs/GRADING_CHECKLIST.md` tick đủ.
