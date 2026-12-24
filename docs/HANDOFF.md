# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S4 — Phát hiện & theo dõi narrative (24/12/2026). Qua G2, G3, G5; `leakage-auditor` không còn lỗi nghiêm trọng. Thiết kế và mọi lần đổi: `docs/04_design.md` (§9).

## Giai đoạn tiếp theo
- S5 — Nhãn, đặc trưng, baseline & khung đánh giá (Opus). Đọc thêm: `docs/01_problem.md` §2, §4–7; `reports/tables/s4_candidates.md`.
- **Việc đầu tiên: chốt luật "nổi bật" và "ứng viên"** (điểm yếu 1 và 2), chỉ dùng train, trước khi viết đặc trưng. Luật hiện nay quá chặt nên không đủ nhãn dương để học; kho đã có sẵn 106/108 cụm lớn của hai tuần sau, vậy sửa **định nghĩa ứng viên**, không sửa khâu phát hiện. Người dùng đã nhắc riêng điều này.

## Những điều đã chốt (chi tiết trong các docs trên và `docs/DECISIONS.md`)
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–20/12/2026. Origin là 00:00 UTC thứ Hai. Train tới 06/2025, validation 07–12/2025, test khóa từ 05/01/2026.
- Quyền dùng dữ liệu theo giai đoạn: bảng ở `01_problem.md` §2. Người thiết kế không đọc nội dung sau 06/2025.
- Bộ lọc: DeBERTa-v3-large + RoBERTa-large + MPNet + TF-IDF, 7 kỳ, kỳ nào chỉ học nhãn trước kỳ đó, ngưỡng 0,5. **Không chỉnh thêm.**
- Biểu diễn chính `main` = `qwen4b_stance/comment` (2.560 chiều). `small` (0.6B): kiểm độ nhạy; `split`: 0.6B theo đoạn; `leak_check` (MiniLM 2021): kiểm rò rỉ.

- Kho và luật gán đã **khóa bằng mã băm** (`configs/s4_lock.json`). Luật: narrative gần nhất trong bán kính 0,55; Qwen3-14B ≥ 22 và tổng 14B + 32B ≥ 38 (log-odds). Đổi bất cứ phần nào thì `Registry(after_dev=True)` báo lỗi. Riêng `narratives.prominent` chưa khóa: S5 quyết.
- **Từ đây tới lần chấm khóa, không in thống kê nào của phần từ 01/2026** (điểm đã tính sẵn; `04_design.md` §9.19).

## Trạng thái hiện tại
- Dữ liệu: `data/processed/topic.parquet` 432.030 bài. Kho: `data/processed/registry/main` (194 origin tới 14/12/2026, 435 narrative); seed 1, 2 tới 23/06/2025. Câu và điểm: `data/interim/s4/{claims,scores}*.parquet` (**không commit; mất thì phải thuê GPU lại khoảng 1 giờ, và số có thể lệch nhẹ. Nên sao lưu**).
- Dùng trong mã: `Registry(cfg)` → `.assign(T, a, b)`, `.strength(T, a, b)`, `.active(T)`, `.candidates(T)`, `.prominent(T, a, b)`, `.claims[i]`. Sau 06/2025 thêm `after_dev=True`. Bài được chấm trong [T−28, T+14) với kho tại T.
- Lệnh: `make narratives-report` (bảng, hình), `make narratives` (dựng lại, cần GPU), `make test` (gồm 4 ca chống rò rỉ chạy cả chuỗi thật).

| | Cần | Nghiệm thu 1 | **Nghiệm thu 2** | Validation (một lần) |
|---|---|---|---|---|
| Bài khớp đúng mệnh đề | ≥0,80 | 0,784 | **0,940** (0,92–0,96) | 0,800 (0,75–0,87) |
| Narrative thật | ≥0,80 | 0,885 | **0,925** (0,80–1,00) | 0,800 (0,68–0,91) |
| Trái lập trường | ≤0,15 | 0 | **0** | 0 |
| ARI hai seed / hai tuần | ≥0,60 / 0,80 | 0,56 / 0,95 | **0,80 / 0,99** | – |

Nghiệm thu 2 là đa số ba bên (cận dưới khi chưa có Gemini: 0,905 và 0,875). **Validation là cận dưới** (chưa phân xử), nên hai cột không so thẳng được; so cận dưới với cận dưới. Bảng: `reports/tables/s4_*.md`; hình: `reports/figures/s4_timeline.png`.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Gần như không có nhãn dương theo luật hiện nay.** 117 mốc train: h = 3 có 3 nhãn dương, h = 7 có 10, h = 14 có 32; khoảng 3 ứng viên mỗi mốc. Luật K(A) = min(10, ⌊A/4⌋): 11 / 40 / 56 (A là số narrative đang hoạt động). Thêm mầm ≥2 tác giả với top 5: 5 / 38 / 84. Không luật nào trong bảng cứu được h = 3, vì sàn 5 tác giả trong 3 ngày quá cao. Gợi ý: sàn co theo h, hoặc nhãn "tăng thị phần so với chính nó"; tính MDE trước khi chọn.
2. **Ứng viên bỏ lỡ phần lớn cụm lớn sắp tới.** Kho có sẵn 106/108 cụm lớn của 14 ngày sau, nhưng chỉ 6 thuộc C_T; 50 đang nổi bật, 50 mới là mầm (`s4_coverage.md`). Đưa mầm vào ứng viên là hướng đáng thử nhất.
3. **Ít bài được gán** (khoảng 8–9%), nên số đếm nhỏ và nhiễu: thị phần tác giả đổi trung vị 0,41–0,57 (log) giữa hai nửa tháng liền nhau. Nên dùng mô hình đếm có co (beta-binomial) thay cho tỉ lệ thô.
4. **ARI hai seed chỉ đúng trên phần bài cả hai cùng gán (32%)**; tính cả bài chưa khớp là 0,42. Phải luôn báo kèm.
5. **Độ đúng trên validation nằm sát ngưỡng** (0,80), thấp hơn train. Nghiệm thu 2 dùng lại nhiều câu đã gặp lúc chỉnh (385/400 mục).
6. Vài narrative vẫn quá chung ("LLMs are good for some tasks but not all") và có cặp gần nghĩa ("AI helps write code but makes errors" với "AI-generated code is unreliable…"). Đặc trưng nên tính quan hệ láng giềng.
7. Cửa sổ tương lai bị cắt ở cuối dữ liệu: S5 phải loại origin có T + h vượt mốc, nếu không sẽ sinh nhãn 0 giả.

## Việc dở dang / lỗi đã biết
- **Chờ người chấm**: `data/interim/s4/cham_tay.html` (100 mục, tiếng Việt, bấm phím 1/2/3, tải về `cham_tay.csv`). Có thì tính κ người–AI cho báo cáo.
- Chưa làm: độ nhạy khi đổi mô hình nhúng (MiniLM) cho kho; phiếu Codex cho mẫu test của bộ dò mệnh đề; đo bước nhảy bộ lọc 01/2026 (thuộc test, để sau lần chấm khóa; mốc 07/2025 đã đo, không thấy tăng giả).
- Đã xóa 24/12 theo ý người dùng: mô hình, ứng viên và điểm của các bản lọc S2 cũ (v1, v2, m0). `scripts/s2_label_batches/9_p7.py` vì vậy không chạy lại được; nhãn và bảng vẫn còn. Log cũ: `logs/logs_S0-S4.tgz`; mẫu nháp S4: `data/interim/s4/archive`.
- Khóa cache điểm không gồm lời nhắc và revision mô hình: đổi lời nhắc phải đổi tên tệp cache. Dựng lại từ cache rỗng có thể lệch số học nhẹ.
- Quý 1/2023 được chấm một phần trong mẫu học: S5 nên thử bỏ các origin đầu tháng 4/2023.
- 37% bình luận có bài cha ngoài tập chính (văn bản cha có ở `data/interim/candidates`, cột `parent_text`).
- Tập tăng mạnh theo thời gian: khoảng 57–326 bài/ngày tới 06/2025, khoảng 700 bài/ngày năm 2026. Tham số cố định theo số bài sẽ lệch.
- Trọng số bộ lọc không có tại máy (chỉ có điểm từng bài ở `data/interim/topic_scores`). Lọc bài mới phải huấn luyện lại.
- Đã hứa: chấm mù một mẫu 2026 cho bộ lọc, **chỉ để báo cáo**, sau khi khóa phương pháp.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no (chấm tay là việc tự nguyện, không chặn S5).

## Ghi chú cho session sau
- Máy Apple M4, RAM 16 GB, dùng chung với agent dự án khác. GPU: Kaggle miễn phí (`scripts/s4_kaggle.sh`, 2×T4) cho việc nhỏ; việc lớn, thuê máy rồi đặt `NC_SSH="ssh -p … root@…"` cho `scripts/s4_gpu.sh`. 32B cần GPU ≥24 GB. Người dùng tự thuê và hủy máy.
- Cấm GPT-6.3 Astra; script đã ghim `gpt-6.2-astra`. Gemini Neon Cao: AI Studio có hạn mức ngày; Gemini web vẫn dùng được nhưng treo với lô 9 mục, chạy tốt với lô 3 (`NC_LOT=3 scripts/s4_web_prompt.py`, khoảng 60–100 giây mỗi lô).
