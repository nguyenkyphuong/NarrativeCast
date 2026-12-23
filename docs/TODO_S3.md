# Việc còn lại của S2–S3 (file tạm; xóa khi bàn giao)

Đọc file này sau mỗi lần nén ngữ cảnh. Tick ngay khi xong và ghi số thật. Không làm S4.
Quy tắc: kiểm kê trước việc lâu; mỗi kết quả lớn được một bên khác soát; không đụng dự án cạnh bên; không GPT-6.3 Astra; Colab chỉ khi cần và phải tắt phiên.

**Đêm 23–24/12: người dùng đã ngủ, tự làm tới hết mục F rồi `/handoff`, không hỏi.** Yêu cầu của họ: kĩ, không qua loa; tiết kiệm cả tài nguyên lẫn thời gian; giao subagent khi cần; không lấn S4 nhưng làm bước đệm thật cao.
- Khoảng 2:00 (vài tháng đầu chấm xong trên Kaggle): nếu Kaggle chắc kịp mốc 10:25 và Colab nhanh hơn < 1 giờ thì tắt Colab; nhanh hơn ≥ 1 giờ thì giữ cả hai; Kaggle có nguy cơ quá giờ thì giữ Colab làm chính.
- Chỉ nhập kết quả của MỘT bên.
- Nhúng bài mới: ưu tiên Kaggle (miễn phí, còn hạn mức tới 26/12), Colab là dự phòng.
- Phân việc: `runner` chạy gán nhãn ba bên; hai agent sạch soát cuối (rò rỉ; đối chiếu số docs/02); phiên chính giữ quyết định, sửa mã, kết luận.
- Để dành cho người dùng khi thức dậy (không chặn việc): chấm khoảng 40 cặp vòng xác nhận 2, một mẫu eval5; xóa hay giữ dataset Kaggle và các bản sao `data/interim/*_v1`, `*_v2`.

## A. Chốt trước khi huấn luyện
- [x] Codex soát S2–S3 (`docs/external/s2_s3_review2_codex.md`), sửa lỗi ảnh hưởng lần chạy
- [x] DeBERTa-large: +0,0101 AP (KTC +0,004 đến +0,017), đạt luật ghi trước, được thêm vào bộ lọc
- [x] Tokenizer DeBERTa trong repo khớp bản đã đo; test qua; `s2_filter_compare.md` sinh lại
- [x] Chạy thử cả chuỗi cỡ nhỏ với đúng DeBERTa; commit

## B. Huấn luyện và chấm lại (Colab, `scripts/s2_colab.sh "A100 L4"`)
- [ ] Chạy, nhập về, phiên Colab đã tắt. TRONG LÚC CHẠY: không sửa mục `topic` của configs/default.yaml, configs/topic_labels.csv, eval cũ, candidates; không chạy `topic_remote export` tại repo. Gói về: data/interim/topic_out.tgz
  - 23/12 22:27: chạy trên **Kaggle** T4 ×2 (tài khoản `phngnguynk`, kernel `nc-topic-filter`), dự kiến xong 7:00–8:30 (ước lại lúc 23:29: huấn luyện xong khoảng 1:30, chấm 4,5–6 giờ, `boundary` khoảng 1 giờ). Phiên Kaggle tối đa 12 giờ, tức 10:25: khi vài tháng đầu chấm xong phải ngoại suy; nếu có nguy cơ quá giờ thì chuẩn bị bản chạy khác có lưu trọng số float16 và chấm chia phiên. Đã dừng vòng xin GPU Colab. Theo dõi: `scripts/s2_kaggle.sh status`, `logs/s2_kaggle_run.log`. Xong thì `scripts/s2_kaggle.sh pull`, giải nén `data/interim/topic_out_kaggle/out.tgz` vào thư mục mới, `python -m narrativecast.data.topic_remote import <thư mục>`, rồi `topic_eval sample 5` tại máy và so dấu băm.
  - 23/12 23:35: người dùng muốn dùng thêm Colab; vòng xin A100/G4/L4 chạy tới 02:30 (`logs/s2_colab_v3_1xx.log`). `s2_colab.sh` TỰ NHẬP kết quả khi xong: khi đó không nhập gói Kaggle nữa và dừng kernel Kaggle. Kaggle về trước thì dừng phiên Colab của mình rồi mới nhập.
  - 24/12 02:00: Kaggle huấn luyện xong cả 7 kỳ, bắt đầu chấm 01:32, đo được khoảng 45 bài/giây mỗi GPU, nên chấm xong khoảng 7:20 và xong hẳn khoảng 8:20–8:45 (mốc 12 giờ là 10:25). Đã TẮT Colab L4 (còn 5 kỳ DeBERTa, không thể về trước). Chỉ còn Kaggle: kết quả lấy từ đây.
  - Cuối S3: hỏi người dùng có xóa hai dataset Kaggle riêng tư (`phngnguynk/nc-topic-filter-input`, `nkpd2305/nc-topic-filter-input`) không.
- [ ] Đủ điểm cho 1.878.540 ứng viên, 48 tháng; không có điểm hỏng
- [ ] `boundary`: tỉ số ở mốc kỳ (bản cũ 0,86–1,22)

## C. Đo bộ lọc mới
- [ ] `topic_eval sample 5` tại máy, dấu băm khớp; ba bên gán mù 1.200 bài eval5
- [ ] `topic_eval collect` + `report` (bản cũ P 0,890, R 0,769); `topic_check report`
- [ ] `dataset`, `quality`
- [ ] `topic_outside sample` (thư mục outside3, 1.500 bài), ba bên gán, `report`. Nếu sót > 10% thì ghi rõ
- [ ] Kiểm đủ phiếu, κ, số lô rỗng trước khi gộp

## D. Vector (đã kiểm kê bằng agent; sao lưu: `data/embeddings_backup`, xóa khi mọi kiểm tra đạt)
Chỉ bắt đầu khi `topic.parquet` đã chốt (xong eval5 và `dataset`).
- [ ] `embed.units`
- [ ] `encode --missing data/interim/s3_missing`: ghi phần thiếu; ước giờ (100 nghìn bài: 4B 2 giờ T4; 0.6B 40 phút T4, 12 giờ tại máy; MiniLM 3 phút tại máy)
- [ ] MiniLM tại máy: `encode --models minilm --kinds comment`
- [ ] GPU thuê, ưu tiên Kaggle (đã chạy thử cả chuỗi tại máy bằng `NC_DRY`, vector khớp cache ≥ 0,9999): `scripts/s3_kaggle.sh push data/interim/s3_missing "qwen4b_stance/comment qwen_stance/comment qwen_stance/passage"` → `status` → `pull data/embeddings_new`. Chỉ đẩy sau khi kernel bộ lọc đã xong. Dự phòng: `s3_colab.sh` (OUT riêng, gọi riêng từng mô hình).
- [ ] Ghép: `encode --models ... --kinds ... --extra data/embeddings_new --no-model`
- [ ] Kiểm: 48 tháng × 4 bộ; thứ tự `post_id` trùng `topic.parquet`; vector cũ giống từng bit với bản sao lưu; chuẩn 0,9995–1,0005; tính lại mẫu gồm bài mới (4B 200 bài ở phiên khác, ≥ 0,99); tương quan 4B~0.6B mới–mới, cũ–cũ, mới–cũ (trước: 0,56–0,58), xáo dòng về 0. Tránh `corpus_embeddings` cho 4B (gần 5 GB)
- [ ] Bộ đánh giá S3 vẫn dựng lại được (`confirm pool round2` đã lấy từ candidates)

## E. Tài liệu và bàn giao
- [ ] docs/02: 1.878.540 ứng viên, 35.967 nhãn, bốn thành phần, bảng so mới, eval5, sót ngoài ứng viên, topic_check (không bị cắt theo token), số bài tập cuối, mọi giới hạn
- [ ] docs/03: số bài/đơn vị, dung lượng, kết quả kiểm vector
- [ ] Gắn nhãn phiên bản cho số cũ (eval3, eval4 thuộc bộ lọc trước)
- [ ] Subagent sạch đối chiếu mọi con số trong docs/02, docs/03 với bảng; `leakage-auditor` soát lần cuối
- [ ] HANDOFF < 60 dòng, PLAN, DECISIONS; test, ruff; commit; `colab sessions` không còn phiên của mình
- [ ] Hỏi người dùng có muốn chấm một mẫu eval5 không (không bắt buộc); báo các bản sao `data/interim/*_v1`, `*_v2`

## Giao subagent
- `runner`: gán nhãn hàng loạt, nhúng tại máy, lệnh ồn
- `leakage-auditor`, `general-purpose`: soát độc lập cuối giai đoạn

## F. Bước đệm cho S4 (không làm S4)
- [x] Soát rò rỉ lần 1: được huấn luyện, đã vá các điểm phụ
- [x] (còn: viết lại HANDOFF) Soát "S4 nhận được gì": hàm nạp, khóa nối bài–đơn vị–vector, tài liệu, cảnh báo; bổ sung phần thiếu
- [x] Đối chiếu số docs/01, docs/03 lần 1 (agent), đã sửa 14 chỗ
- [ ] Sau khi có tập mới: tính lại "2026 gấp hơn 7 lần 2024" ở docs/01 §4; "15% bài dưới 100 ký tự, 38% bình luận có cha ngoài tập" ở docs/03 §7
- [ ] Đề nghị người dùng chấm khoảng 40 cặp của vòng xác nhận thứ hai (chưa có người kiểm)
