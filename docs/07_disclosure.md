# 07 — Bảng khai giả thuyết và các lần mở test

"Ghi trước" nghĩa là tiêu chuẩn đã commit trước khi có số.

| Mã | Phát biểu | Ghi trước | Dữ liệu | Kết quả | Loại |
|---|---|---|---|---|---|
| H1 | Ngữ nghĩa nâng AP Top-5, h = 28 | Có, tag `s6-lock` | Test, mở đầu | **Không đạt** (−0,002); nhãn thứ hai cũng không đạt | Xác nhận |
| H2 | V3 giảm độ lệch so với T+X | Có, tag `s6-lock` | Test, mở đầu | Đạt 3,2%, nhưng chỉ đếm dài hạn đã được 2,2% | Xác nhận; không quy cho ngữ nghĩa |
| H3, H4 | Ngữ nghĩa trên chủ đề khác | Có thiết kế (`07_design.md`) | – | **Không thực hiện** | – |
| E | Mô phỏng Top-5, trộn N/S với V1–V4 | Có | Train, validation | Trượt validation, không mở test | Dừng |
| H5 | Embedding 4B nhận ra cùng mệnh đề tốt hơn khớp từ | Có | 300 bài neo train | **Đạt**, S@1 0,373 so với 0,203 | Xác nhận |
| H6 | Ngữ nghĩa giúp narrative dưới 28 ngày tuổi | Có, nghĩ ra sau khi biết H1, H2 | Test, xem thêm | Đạt 8,0% với nhãn chính | Thăm dò |
| H6b | H6 với bộ gán thứ hai | Có | Test, xem thêm | **Không xác nhận** (+0,5%, KTC chứa 0) | Kiểm chứng H6 |
| H7 | LLM đọc trực tiếp giúp dự báo | Có | Train, validation | Không đạt, không mở test | Dừng |
| D1 | Học hướng tăng/giảm | Có, nhưng đối thủ quá yếu | Train, validation | Rút lại | Bỏ |
| M1 | V3 hơn trộn cuốn chiếu, chia phần theo tổng thật | Chỉ phần test; số train, validation đã có trước tiêu chuẩn | Test, xem thêm | 13,6% (h = 28); không biết tổng thì +7,0%, KTC chứa 0 | Mô tả |
| H8 | C336 cộng ngữ nghĩa hơn C336 (lồng nhau) | Có, nghĩ ra sau các lần xem test khác | Test, xem thêm | **Không đạt** (−0,3%); nhãn thứ hai +3,3% | Thăm dò |

## Mọi lần chấm trên test (theo thứ tự)

1. S6: H1, H2 và các phép so phụ đã khóa; sau đó đối chứng của H2 và các phép độ nhạy.
2. H6; nhóm 28–84 ngày tuổi (bị bác); cơ chế M1–M4.
3. H1 chấm lại bằng nhãn thứ hai (`s6_second.md`).
4. H6 bằng nhãn thứ hai. Phép này đổi cả nhãn lẫn cách chuẩn mức, nên "không xác nhận" lẫn hai yếu tố.
5. Bảng chính (`s7_main.md`), độ bền theo narrative, phân tích lỗi và ba case.
6. Độ nhạy theo mức tuần (`s7_level.md`), do `leakage-auditor` chỉ ra.
7. H8 (`s7_nested_test.md`). Sau lần chạy đầu có sửa mã in: bỏ cột hệ số đã chín của nhãn thứ hai vì tính sai (`08_direction.md` §10); phép so chính không đổi.

Mẫu chấm mù bộ gán (450 cặp) cũng lấy từ bài giai đoạn test, chỉ để đo chất lượng nhãn. S6 đã thử 35 bộ đặc trưng trên train. H5 dùng lại 300 bài neo train đã dùng khi giữ mô hình 4B ở S3, nên lợi thế của 4B có thể hơi lạc quan.

## S6b (mô hình hướng, `09_forecast.md`)
- Validation (07–12/2025), vốn đã bị xem trước đó: bản 1 mở một lần sau khi khóa tiêu chuẩn (commit c6b105f); bảng "nói đúng bao nhiêu lần" nghĩ ra sau khi mở; bản 2 chấm lại lần hai, chỉ mô tả.
- Lựa chọn thiết kế làm trên train: 6 mô hình điểm, 3 cách đặt mức, 3 mức α, 2 bộ học hướng; sau validation thêm 9 cách ghép E1/E2, 2 biến thể boosting, 3 biến thể TabPFN.
- Test 2026: bản 2 (chính) và bản 1, chấm một lần sau tag `s6b-lock`; kèm nhãn thứ hai và độ hiệu chỉnh.
- Sau khi mở test (hậu nghiệm): độ bền theo narrative (`s6b_robust.md`) và phụ thuộc bộ gán (`s6b_ruler.md`, **không xác nhận** P1 bằng nhãn cùng thước của bộ hai).

## S7 (soát và phân xử, 25–26/12/2026)
Trừ khi ghi khác, các phép dưới đây dùng dự báo đã lưu và khóa từ trước; không chọn mô hình nào theo test.
- `leakage-auditor` soát phần S6 làm lấn: khớp lại C336, C336+S và giả dược ở h = 28 bằng cùng mã (H8 tái lập đúng −0,3%), đếm "bất ngờ" bằng nhị thức âm, tính lại lợi ích theo nhóm khi không biết tổng tuần.
- `s7_errors.md` sửa **sau khi đã xem test**: khoảng 95% đổi từ Poisson sang nhị thức âm (độ phân tán học trên validation). Số lần "bùng lên" giảm từ 249 xuống 114, "tụt xuống" từ 83 xuống 7. `s7_level.md`: "giữ nguyên" nay dùng cùng mức làm trơn với bảng chính nên lợi ích của V3 giảm từ 22,9% xuống 18,1%.
- Phân xử nhãn hướng (`07_arbiter.md`): câu hỏi, cách tính và điều kiện "Đạt" ghi ở f9eb50d và không đổi. Người đọc đổi **bốn lần** vì hết hạn mức (§6.3, 6.4, 6.5, 6.8); hai lần cuối diễn ra **sau khi đã thấy validation âm**. Cách đọc khi Q2 trượt được nới theo sức phát hiện (§6.7), cũng sau khi thấy validation.
- Lỡ nhìn sớm: lúc trọng tài mới đọc 55/854 lô test, một bảng mô tả đã in 31 dòng chấm bằng trọng tài (§6.6).
- **Chấm một lần lúc 09:01 ngày 26/12/2026**, sau khi commit danh sách 308 lô và mã băm (ccdbd78). Kết quả: **Q2 và Q3 không đạt**, Q1 khớp bộ chính hơn, Q4 đạt so với giữ nguyên nhưng không đạt so với trộn trên mọi narrative.
- Q4 và Q5 là câu hỏi phụ, **thêm sau khi thấy validation âm** (§6.9, §6.11), ghi trước khi chấm trên test. Trong Q4, nhóm n ≥ 3 và bộ hai chỉ để báo kèm.
- Gemini web: lúc đầu bị loại vì chạy sai chế độ, sau đó được nhận theo điều kiện ghi khi đã thấy 1 trong 12 phần đối chứng (§6.10).
- Cách đọc Q2 khi *đạt* bị siết lại trước khi chấm, theo bản soát của `leakage-auditor` (§6.11).
- `s7_halves_test.md` (Q5): **ngoại lệ duy nhất có khớp lại mô hình**: bản rút gọn (không ngữ nghĩa, logistic) khớp cuốn chiếu trên nửa tác giả, 8 lần chia, không chọn gì. Danh sách narrative còn sống và ngày sinh vẫn tính từ mọi tác giả. Hướng: mất phần hơn hằng số, còn hơn trộn 4,0%; thị phần giữ.
- Bảng validation với riêng Opus 5.6, thấy trước khi đổi người đọc (§6.5): Q2 −5,9%, báo ở `07_analysis.md` §2.
- **Thăm dò sau khi hướng trượt** (26/12, chỉ train và validation): "trên hay dưới mức bình thường", hai mốc (16, 32 tuần) và năm nhóm tuổi; không thay được câu hỏi chính, không mở test.
- Thị phần tương lai được đưa lên đầu bài **sau khi** thấy hướng trượt. Luật chấm nó trên dự báo đăng ký trước: `reports/registered/2026-12-26_level_scoring.md`, ghi trước khi origin nào chín.
- `s7_power.md`: sức phát hiện của phép chấm, chỉ dùng nhãn bộ chính (test đã mở từ S6b).
- Phân tích lỗi của S6b (`s7_system.md`): luật ghi trước ở `07_arbiter.md` §7.

## S8 (26/12/2026): sửa lỗi mã ở hai bảng của S6b
- **Lỗi**: `scripts/s6b_after.py` và `scripts/s6b_ruler.py` đưa số đếm kiểu không dấu (UInt32) của bộ gán hai vào luật hướng. Phép `0 − 1` tràn thành số rất lớn, nên narrative có 0 người theo bộ hai bị ghi "tăng rõ" thay vì "giảm rõ". Tìm ra khi đối chiếu κ trong lúc thử mã chấm, **trước khi có số nào của dự báo đăng ký trước**.
- **Phạm vi**: chỉ các số theo bộ gán hai trong `s6b_second.md` và `s6b_ruler.md`. Không dính: dự báo, mọi kết quả theo nhãn chính, phép phân xử bằng trọng tài và phép chia nửa tác giả ở S7 (đều đổi sang số thực hoặc số có dấu trước), mã chấm S8.
- **Sửa**: `s6b_ruler.py` đổi kiểu số. `s6b_after.py` đang khóa nên giữ nguyên; `scripts/s8_second_fixed.py` gọi lại nó với số có dấu.
- **Trước → sau**, h = 28. Nhãn cùng thước: đủ so với trộn −5,4% → −5,1% (−8,7 đến −1,7); so với hằng số −10,8% → −11,7%; κ 0,10 → 0,12. Nhãn lẫn: so với trộn +3,2% → +4,9%; so với tỉ lệ nền +0,5% → +3,5%; so với bỏ ngữ nghĩa +0,9% → +1,2% (0,1 đến 2,3); κ 0,11 → 0,15.
- Con số "AUC 0,53" cũ ở `09_forecast.md` (bộ hai tự đoán đợt tăng của nó) không có mã lưu lại nên không dựng lại được; thay bằng 0,57, tính với nhãn đã sửa.
- **Kết luận không đổi**: bộ gán hai vẫn không xác nhận hướng. Phần nhãn lẫn nay đẹp hơn, nhưng vẫn thua hằng số 10,0% nên vẫn không dùng làm chỗ dựa. `07_arbiter.md` là luật đã ghi trước nên giữ nguyên κ 0,11 cũ.

## S8: chấm sơ bộ dự báo đăng ký trước
- Luật commit 1bdc0b0 (11:27 ngày 26/12), làm rõ ở f240a35 và 2676d2b, đều **trước khi có số** (12:38, commit badc5c7). Các làm rõ theo bản soát của `leakage-auditor` và Codex; không đổi phép chấm đã định.
- Bộ lọc chủ đề phải học lại vì S2 không lưu trọng số: chạy trên máy thuê 4x RTX 4090, không phải T4 như dự kiến lúc đầu (DECISIONS). Trùng quyết định khóa 97,0% trên 4.000 bài, tính cả bài bị loại; riêng bài được giữ: chung 873, thêm 73, mất 48. Trọng số lần này dùng cho mọi đợt sau.
- Hai lượt Kaggle gửi trước đó bị bỏ, quyết định trước khi có số nào; chỉ dùng kết quả máy thuê.
- Xem số xong không đổi mô hình, dự báo hay cách chấm. Có **thêm cột** "trộn + đặc trưng" vào bảng sau khi thấy số, vì luật 25/12 có liệt kê đối thủ này mà mã bỏ sót (`leakage-auditor` chỉ ra); các ô cũ không đổi.
- `leakage-auditor` tự tính lại mọi ô bằng mã riêng: khớp.

**Giới hạn của "ghi trước"**: có vài cặp commit luật và commit kết quả cách nhau dưới một phút (3dfd69b và 490c215, b534e1e và f0791af, 66edc38 và a63e689). Git chứng minh thứ tự hai commit, không chứng minh mã chưa được chạy trước commit đầu.

## S10 (26/12/2026): phép kiểm thêm sau vòng phản biện cuối
- `s10_shift_past.md`: Gemini Neon chỉ ra phép chỉnh tần suất của trọng tài mượn nhãn của cả origin sau T. Luật đã khóa cho phép nên số chính giữ −3,7%. Tính lại chỉ bằng quá khứ, làm **sau khi đã thấy kết quả**: −6,6% (−14,0 đến 0,9) so với hằng số, +1,0% (−3,4 đến 5,1) so với trộn. Kết luận không đổi, chỉ bất lợi hơn cho hệ thống; báo cáo ghi cả hai số.

## S10 (28/12/2026): chấm chính thức đợt 30/11
- Chạy sau 07:00 giờ Việt Nam ngày 28/12, dữ liệu [30/11, 28/12) giờ UTC. Không đổi luật, mô hình, dự báo hay mã chấm. Trước khi chạy, mã chấm dựng lại trùng khớp bảng sơ bộ và 47 origin cũ.
- Kết quả **kém hơn lần sơ bộ**: hướng theo bộ chính đổi dấu, từ +3,6% thành −0,3% so với trộn và từ +1,1% thành −2,5% so với tỉ lệ nền. Mức thảo luận theo bộ hai vẫn gần 0. Báo cả hai lần, lấy lần đủ 28 ngày làm số chính.
- Phần đã chấm ở lần sơ bộ giữ nguyên quyết định lọc chủ đề. Hai ngày mới có 6.249 ứng viên, 1.974 bài đúng chủ đề, chấm bằng trọng số đã lưu. Một ứng viên cũ đổi chữ thành `[flagged]` sau lần sơ bộ; bài đó không thuộc tập đúng chủ đề nên không ảnh hưởng số.
- Tỉ lệ ứng viên qua bộ lọc của 21–27/12 là 30%, cao hơn 23% của 01–20/12. Từng ngày từ tháng 10 dao động 17–37%, và ngày 22/12 có một thread về AI với 683 bài đúng chủ đề, nên đây là biến động dữ liệu chứ chưa thấy dấu hiệu lỗi xử lý.
- `leakage-auditor` tính lại bằng mã riêng: mọi ô khớp, không có lỗi nghiêm trọng. Hướng theo bộ hai rất mong manh: nếu tỉ lệ mốc bỏ các narrative chưa sống ở 02/11 thì +2,8% so với trộn thành −1,8%, −5,8% so với tỉ lệ nền thành −13,2%. Cách tính trong bảng là cách của luật, giữ nguyên; không dùng +2,8% làm chỗ dựa.
- Khâu GPU chạy trên Kaggle 2x T4, không phải máy thuê 4x RTX 4090 như lần sơ bộ. 100 cặp đối chứng của 14B và 100 cặp của 32B đều tương quan 1,0000 với điểm khóa; phi-4 lần này không có cặp đối chứng. phi-4 chạy song song với nhánh 14B và 32B, và bỏ lượt nhúng đối chứng riêng vì lượt nhúng chính đã gồm các bài đối chứng (cosine nhỏ nhất 0,9995).
