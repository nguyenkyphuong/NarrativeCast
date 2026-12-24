# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S3 — Tiền xử lý & biểu diễn (2026-12-24), gồm cả lần làm lại thứ hai của bộ lọc S2. **Số cũ gắn với 189.691 hoặc 395.237 bài là của các bản lọc trước.**

## Giai đoạn tiếp theo
- S4 — Phát hiện & theo dõi narrative (Opus). Đọc thêm: `docs/01_problem.md` §2–6, §9 (cổng G2, G3, G5); `docs/03_representation.md` §1, §5–7; `docs/02_data.md` §6.

## Những điều đã chốt (chi tiết trong các docs trên và `docs/DECISIONS.md`)
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–20/12/2026. Origin là 00:00 UTC thứ Hai. Train tới 06/2025, validation 07–12/2025, test khóa từ 05/01/2026.
- Quyền dùng dữ liệu theo giai đoạn: bảng ở `01_problem.md` §2. Người thiết kế không đọc nội dung sau 06/2025.
- Bộ lọc: DeBERTa-v3-large + RoBERTa-large + MPNet + TF-IDF, 7 kỳ, kỳ nào chỉ học nhãn trước kỳ đó, ngưỡng 0,5. **Không chỉnh thêm.**
- Biểu diễn chính `main` = `qwen4b_stance/comment` (2.560 chiều). `small` (0.6B): kiểm độ nhạy; `split`: 0.6B theo đoạn; `leak_check` (MiniLM 2021): kiểm rò rỉ.

## Trạng thái hiện tại
- `data/processed/topic.parquet`: **432.030 bài, 73.978 tác giả, 68.663 thread, 0 ngày trống**.
- Vector: 4 bộ × 48 tháng, đủ và đã kiểm (`03_representation.md` §6).
- Nạp tại origin T: `corpus_window(cfg, start, T, "main")` trong `narrativecast.embed.encode`: trả bảng đơn vị và ma trận float32 cùng thứ tự; 28 ngày mất 0,2 giây; tự chặn mốc sau 06/2025 nếu không ghi `after_dev=True`. **Đừng dùng `corpus_embeddings` hay đọc thẳng `topic.parquet` khi mô phỏng origin**: chúng không chặn tương lai.
- Lệnh: `make data`, `make embed` (bỏ qua phần đã có), `make embed-eval`, `make test` (43 xanh).
- Con số chính:
  - Bộ lọc (eval5, 1.200 bài mới, ba AI gán mù): precision 0,865 (0,828–0,895); recall trong ứng viên 0,786 (0,733–0,841); tính cả vòng từ khóa khoảng 0,69 (0,54–0,73).
  - Người chấm 80 bài ở bản lọc trước: κ 0,79 với AI. eval5 chưa có người chấm.
  - Biểu diễn chính, vòng xác nhận hai: S@1 − O@1 = 0,367 (0,310–0,423); 0.6B 0,260; MiniLM 0,183. Người chấm: κ 0,75 (50 cặp vòng trước), 0,70 (40 cặp vòng hai; bất đồng chủ yếu là AI cho D, người cho S).

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **G2 có thể trượt**: cần ≥ 0,80 bài khớp đúng mệnh đề, trong khi bài gần nhất chỉ cùng mệnh đề 37% (hai số không cùng phép đo). Chỉ dựa vào embedding là không đủ.
2. **G3 có thể trượt**: ARI giữa hai seed mới 0,41–0,51, cần ≥ 0,60; chưa có cách nào được chứng minh là vượt.
3. **Sáu định nghĩa còn hở** (mục dưới): chốt trước khi xem điểm.
4. **Tín hiệu "tăng" giả**: bộ lọc nhảy +13% đúng đầu validation (07/2025), +9% đúng đầu test (01/2026); ảnh hưởng lên từng narrative chưa đo.
5. **Bộ lọc sót khoảng 31% bài đúng chủ đề**, nhiều câu đáp ngắn; bản hiện tại chưa có người chấm.
6. Lần sửa mã cuối của S3 (`embed/encode.py`, `data/labeling.py`, `topic_eval.py`, `topic_outside.py`) chưa được `leakage-auditor` soát lại; test đều qua. Soát kèm ở cuối S4.

Gợi ý: chốt mục 3, rồi thử nhỏ trên vài tháng train để xem 1 và 2 có đạt nổi không, trước khi dựng cả hệ thống. Không hạ chuẩn sau khi đã thấy điểm.

## Việc dở dang / lỗi đã biết
- **Độ gần không đủ để kết luận cùng narrative**: ở vòng xác nhận hai (đo trên tập 395.237 bài, láng giềng cả trước lẫn sau), bài gần nhất cùng mệnh đề chỉ 37%. Cần thêm bước kiểm (NLI theo cặp có dấu hiệu giúp, chưa xác nhận). LLM chỉ được đặt câu mệnh đề và chấm chất lượng, **không** được quyết định gán hay gộp (`01_problem.md` §3).
- Nhãn cặp S/O/D dùng lại được cho S4; đọc cảnh báo ở `03_representation.md` §6 trước (ô `label` trống phần lớn là D). Khi chỉnh cho origin T, chỉ dùng cặp có cả hai bài đăng trước T.
- Bộ lọc nhảy bậc ở mốc kỳ: 07/2025 +13%, 01/2026 +9%, 07/2024 +7%, 07/2023 −6%, 01/2025 +3%, 01/2024 0%. Mốc là ngày 1 của tháng, thường rơi giữa tuần của một origin. Đây là số bài mỗi tháng; ảnh hưởng lên thị phần của từng narrative chưa đo.
- Quý 1/2023 được chấm một phần trong mẫu học: S5 nên thử bỏ các origin đầu tháng 4/2023.
- Bộ lọc sót nhiều câu đáp ngắn; 37% bình luận có bài cha ngoài tập chính (văn bản cha có ở `data/interim/candidates`, cột `parent_text`).
- Tập tăng mạnh theo thời gian: khoảng 57–326 bài/ngày tới 06/2025, khoảng 700 bài/ngày năm 2026. Tham số cố định theo số bài sẽ lệch.
- Trọng số bộ lọc không có tại máy (chỉ có điểm từng bài ở `data/interim/topic_scores`). Lọc bài mới phải huấn luyện lại.
- Đã hứa: chấm mù một mẫu 2026 cho bộ lọc, **chỉ để báo cáo**, sau khi khóa phương pháp.

## Chỗ định nghĩa còn hở, S4 phải chốt vào `01_problem.md` TRƯỚC khi xem điểm (Codex nêu, chưa xử lý)
1. Mẫu nào để chỉnh, mẫu nào để nghiệm thu cổng G2, và làm gì khi trượt: §2 vừa nói validation để "khóa định nghĩa", vừa chỉ cho chọn siêu tham số.
2. G2 có hai đơn vị chấm (bài gán đúng mệnh đề; phần tử kho là narrative thật): cần hai mẫu riêng.
3. ARI (G3): tính trên cùng tập bài nào, bài "chưa khớp" xử lý ra sao, báo kèm tỉ lệ gán được.
4. Độ phủ: tách độ phủ của kho và của tập ứng viên (narrative đang nổi bị loại khỏi ứng viên là đúng thiết kế).
5. Luật ID khi tách/nhập, và lịch sử 28 ngày được kế thừa hay gán lại.
6. G5 ở S4 chỉ gồm kho, lượt gán, tập ứng viên; khi thử xóa tương lai phải dựng lại cả đơn vị và cache, vì hàm nạp kiểm mã băm cả tháng.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no
- (không). Soát cuối: `leakage-auditor` không thấy rò rỉ (`02_data.md` §7); Codex: `docs/external/s3_final_review_codex.md`.

## Ghi chú cho session sau
- Máy: Apple M4, RAM 16 GB, dùng chung với agent dự án khác. Mặc định chạy tại máy; GPU thuê: ưu tiên Kaggle miễn phí (`scripts/s3_kaggle.sh`, 2×T4, 30 giờ/tuần, phải xếp hàng 5–30 phút), rồi mới tới Colab.
- Cấm GPT-6.3 Astra; script đã ghim `gpt-6.2-astra`, nên đặt `CODEX_EFFORT=medium` khi chấm. Codex vừa reset hạn mức 24/12 (lượt reset miễn phí đã dùng). Gemini: `AGY_MODEL=gemini-4-neon-high`.
- Người dùng sẵn lòng chấm tay: S4 nên chuẩn bị trang chấm narrative tiếng Việt (khoảng 100 mục), theo mẫu `data/topic_human.py`.
