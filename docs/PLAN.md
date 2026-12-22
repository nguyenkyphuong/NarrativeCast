# PLAN — NarrativeCast (mỗi giai đoạn = 1 session Claude Code riêng)

Đây là khung khởi đầu. Từ S1 trở đi, Claude được viết lại nội dung các giai đoạn sau cho phù hợp với phương pháp đã chọn (ghi lý do vào DECISIONS.md). Mỗi giai đoạn chỉ ghi **mục tiêu** và **tiêu chí xong**, không áp phương pháp.

Công cụ có thể dùng: 🟣 Claude Code · 🟢 Codex CLI (ChatGPT Plus) · 🔵 Antigravity CLI `agy` (Google AI Pro) · 💬 ChatGPT/Gemini web, Claude tự điều khiển qua Chrome bằng skill `/web-llm`. Claude tự quyết dùng công cụ nào cho việc nào.
☁️ = Google Colab GPU qua `./scripts/run_colab.sh` (mặc định T4); bước không ghi ☁️ chạy trên máy. Không có Colab thì chạy cùng lệnh trên máy, chỉ chậm hơn.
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
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–21/08/2026 (`docs/01_problem.md` §0–1). Không mở rộng chủ đề.
- [x] Script tải `open-index/hacker-news` theo tháng, chỉ lấy cột được phép; ghi revision và mã băm. Bỏ `score`, `descendants`, `kids`, `dead`, `deleted`.
- [x] Dựng thread gốc từ `parent`; làm sạch HTML; băm tác giả bằng khóa bí mật không commit.
- [x] Bộ lọc chủ đề chỉ nhìn văn bản và tổ tiên của nó. Đo precision trên 200 văn bản và ước lượng phần bị bỏ sót.
- [x] Kiểm tra độ đầy đủ từng ngày, bản trùng, văn bản dài/ngắn, tập trung theo tác giả và thread.
- [x] Quyết định có nối dữ liệu 22/08–12/2026 từ API chính thức không, **trước khi** xem bất kỳ kết quả nào.
- [x] Khám phá nội dung chỉ trên dữ liệu tới 06/2025; với 2026 chỉ xem số lượng và độ đầy đủ.
- [x] **Done khi**: qua cổng **G1**; dữ liệu tải lại được bằng một lệnh; `docs/02_data.md` có hình, nguồn, điều khoản, hạn chế.

## S3 — Tiền xử lý & biểu diễn văn bản · Sonnet
- [ ] So hai đơn vị văn bản: cả bình luận, và câu/đoạn chứa ý kiến.
- [ ] So 3 mô hình embedding: MiniLM (2021, mốc chống rò rỉ), EmbeddingGemma-300M, Qwen3-Embedding-0.6B; thêm phương án nhận biết lập trường. ☁️ T4 khi chạy EmbeddingGemma và Qwen3; bộ kiểm tra nhỏ với MiniLM chạy trên máy.
- [ ] Bộ kiểm tra nhỏ trên dữ liệu train: cặp cùng mệnh đề, cặp trái lập trường, cặp khác mệnh đề. Chọn theo khả năng tách ba loại này.
- [ ] Lưu embedding theo tháng kèm mã băm của mô hình và văn bản; ghi ngày phát hành từng mô hình. ☁️ T4 cho toàn bộ dữ liệu; file upload chỉ gồm `id, text`.
- **Done khi**: chạy lại bằng một lệnh, có cache, có bảng so sánh, lựa chọn ghi vào DECISIONS.md.

## S4 — Phát hiện & theo dõi narrative theo thời gian · **Opus**
- Nơi chạy: trên máy (gom cụm bằng CPU, embedding đọc từ cache S3). Chỉ dùng ☁️ nếu mô hình chấm là mô hình mở chạy cục bộ.
- [ ] Kho narrative bền vững: khởi tạo 01–03/2023, cập nhật mỗi thứ Hai, có bán kính, ngưỡng từ chối, sinh, ngủ, tách, nhập.
- [ ] Ablation nối narrative: chỉ độ tương đồng, so với thêm độ phủ hai chiều.
- [ ] So ít nhất 3 cách: gom lại + ghép (đối chứng), k-means khởi động ấm, và gom theo mật độ hoặc ngưỡng bán kính; thử đồng thuận nhiều seed để nâng độ ổn định.
- [ ] LLM viết câu mệnh đề từ bằng chứng trước T; mô hình thứ hai chấm: đúng mệnh đề, lẫn lập trường, narrative hay chỉ là topic. Mẫu khoảng 500 cặp, ghi rõ ai/mô hình nào chấm và độ đồng thuận.
- [ ] Độ phủ ứng viên cho narrative mới (§6).
- [ ] Test xóa/xáo trộn dữ liệu từ T trở đi.
- **Done khi**: qua **G2, G3, G5**; có hình dòng thời gian narrative; `leakage-auditor` không còn lỗi nghiêm trọng.

## S5 — Nhãn, đặc trưng, baseline & khung đánh giá · **Opus**
- Nơi chạy: trên máy (nhãn, mô phỏng, baseline thống kê và mô hình cây). Chỉ dùng ☁️ nếu có baseline là mô hình sâu.
- [ ] Nhãn chính, nhãn chặt, burst; bảng chéo giữa chúng; độ nhạy K = 5/10 và W = 14/28/56.
- [ ] Mô phỏng null: thị phần không đổi, có phụ thuộc theo thread, chạy lại cả khâu chọn ứng viên.
- [ ] Khung cuốn chiếu với luật nhãn chín T + h ≤ T'; đặc trưng tầng T và T+X.
- [ ] Các baseline ở §7, kể cả quay về trung bình và BERTrend phỏng theo.
- [ ] Bootstrap theo khối tuần; tính MDE; rồi **khóa** định nghĩa và giả thuyết bằng một commit có tag.
- **Done khi**: qua **G4**; bảng baseline trên validation trong `reports/tables/`; test vẫn chưa mở.

## S6 — Mô hình chính · **Opus**
- Nơi chạy: mô hình cây/tuyến tính trên máy; ☁️ T4 khi train/tune mô hình sâu và khi cần suy luận bộ gán độc lập bằng mô hình lớn.
- [ ] Đặc trưng ngữ nghĩa tầng S, theo thứ tự ưu tiên: lan tỏa qua thread, đà láng giềng, độ mới, biến động lập trường, độ trôi/gắn kết.
- [ ] Cùng bộ học và ngân sách tinh chỉnh cho T, T+X, T+X+S; hiệu chuẩn bằng dự đoán ngoài mẫu trong quá khứ.
- [ ] Mở test **một lần**; lưu phiếu dự đoán kèm mã băm.
- [ ] Chấm lại H1 bằng nhãn từ bộ gán độc lập.
- **Done khi**: bảng kết quả h = 3/7/14 có khoảng tin cậy, H1 được trả lời, có biểu đồ hiệu chuẩn, `leakage-auditor` sạch.

## S7 — Ablation, phân tích lỗi, case study · Sonnet
- [ ] Bỏ từng nhóm đặc trưng ngữ nghĩa; đổi embedding (☁️ T4 nếu embedding đó chưa có trong cache S3); đổi K và W (trên máy).
- [ ] Lỗi theo tuổi, kích thước, loại narrative; tách "sự kiện bên ngoài bất ngờ" và "lỗi gán".
- [ ] 3 case study trên test: một đúng, một báo động giả, một bỏ sót, theo dạng "các tuần → dự đoán → kiểm chứng" như trong đề.
- **Done khi**: `docs/07_analysis.md` trả lời "ngữ nghĩa có giúp không, khi nào".

## S8 — Demo · Sonnet
- [ ] Chọn tuần và horizon; Top-K, xác suất, câu mệnh đề, văn bản bằng chứng đã ẩn danh; bật/tắt "thực tế sau đó".
- **Done khi**: chạy bằng một lệnh từ kết quả đã lưu, có ảnh chụp màn hình.

## S9 — Báo cáo, slide, vấn đáp · Sonnet
- [ ] Đọc toàn văn mọi bài dùng làm luận cứ chính (hiện nhiều bài mới ở mức tóm tắt).
- [ ] `reports/QA.md` gồm 10 câu hỏi khó trong `docs/external/s1_critique_chatgpt.md`.
- **Done khi**: báo cáo PDF dạng bài báo, slide, QA; mọi con số khớp `reports/tables/`.

## S10 — Kiểm toán cuối · Sonnet
- **Done khi**: clone sạch chạy lại được, review độc lập (subagent + agent ngoài) không còn lỗi nghiêm trọng, README hoàn chỉnh, `docs/GRADING_CHECKLIST.md` tick đủ.
