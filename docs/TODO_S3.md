# Việc còn lại của S2–S3 (file tạm; xóa khi bàn giao)

Đọc file này sau mỗi lần nén ngữ cảnh. Tick ngay khi xong và ghi số thật. Không làm S4.
Quy tắc: kiểm kê trước việc lâu; mỗi kết quả lớn được một bên khác soát; không đụng dự án cạnh bên; không GPT-6.3 Astra; Colab chỉ khi cần và phải tắt phiên.

## A. Chốt trước khi huấn luyện
- [x] Codex soát S2–S3 (`docs/external/s2_s3_review2_codex.md`), sửa lỗi ảnh hưởng lần chạy
- [x] DeBERTa-large: +0,0101 AP (KTC +0,004 đến +0,017), đạt luật ghi trước, được thêm vào bộ lọc
- [x] Tokenizer DeBERTa trong repo khớp bản đã đo; test qua; `s2_filter_compare.md` sinh lại
- [x] Chạy thử cả chuỗi cỡ nhỏ với đúng DeBERTa; commit

## B. Huấn luyện và chấm lại (Colab, `scripts/s2_colab.sh "A100 L4"`)
- [ ] Chạy, nhập về, phiên Colab đã tắt. TRONG LÚC CHẠY: không sửa mục `topic` của configs/default.yaml, configs/topic_labels.csv, eval cũ, candidates; không chạy `topic_remote export` tại repo. Gói về: data/interim/topic_out.tgz
  - Từ 20:50 ngày 23/12: Colab hết chỗ A100, G4, L4; vòng tự xin mỗi 4 phút (`logs/s2_colab_v3_*.log`). 22:30 chưa có thì chạy T4.
  - Kaggle (người dùng đã đồng ý, dataset riêng tư `nc-topic-filter-input`): tài khoản quá mới nên bị từ chối, thử lại mỗi 20 phút. Khi MỘT bên xong và đã nhập thì dừng bên kia; cuối S3 báo người dùng về dataset này để họ quyết định xóa hay giữ. Nhập gói Kaggle: giải nén `data/interim/topic_out_kaggle/out.tgz` rồi `topic_remote import <thư mục>`.
- [ ] Đủ điểm cho 1.878.540 ứng viên, 48 tháng; không có điểm hỏng
- [ ] `boundary`: tỉ số ở mốc kỳ (bản cũ 0,86–1,22)

## C. Đo bộ lọc mới
- [ ] `topic_eval sample 5` tại máy, dấu băm khớp; ba bên gán mù 1.200 bài eval5
- [ ] `topic_eval collect` + `report` (bản cũ P 0,890, R 0,769); `topic_check report`
- [ ] `dataset`, `quality`
- [ ] `topic_outside sample` (thư mục outside3, 1.500 bài), ba bên gán, `report`. Nếu sót > 10% thì ghi rõ
- [ ] Kiểm đủ phiếu, κ, số lô rỗng trước khi gộp

## D. Vector
- [ ] `embed.units`; đếm bài và đoạn chưa có vector
- [ ] MiniLM tại máy; đo thử 0.6B tại máy; 4B trên Colab (`s3_colab.sh`, `--extra`), chia phần
- [ ] Ghép, kiểm: đủ 48 tháng, chuẩn ≈ 1, không gắn nhầm bài, tính lại mẫu ngẫu nhiên (4B ≥ 0,99)
- [ ] Bộ đánh giá S3 (vòng 1 và 2) vẫn dựng lại được khi tập chính đổi (`confirm pool round2` khóa id theo tập chính)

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
