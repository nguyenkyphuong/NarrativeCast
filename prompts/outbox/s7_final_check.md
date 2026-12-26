Bạn là phản biện khó tính, độc lập. Dưới đây là LUẬT (ghi trước), BẢNG, BẢNG Q5 và BẢN PHÂN TÍCH. Việc: (1) nêu mọi con số trong bản phân tích không khớp bảng (số lấy từ validation hay từ bảng không kèm ở đây thì bỏ qua); (2) nêu câu kết luận mạnh hơn hoặc yếu hơn mức luật và số liệu cho phép; (3) lời giải thích hồi quy về trung bình có hợp lý không, còn cách giải thích nào khác. Tiếng Việt, tối đa 400 từ, xếp theo mức nghiêm trọng, trích đúng câu sai.

=== LUẬT

## 3. Nhãn của trọng tài
n, c là số tác giả (trong mẫu) khẳng định mệnh đề trong 28 ngày trước và sau T; N, C là tổng trên mọi narrative còn sống; nhãn cắt như `09_forecast.md` §1, α = 0,2. Δ = log((c + 0,5)/(n + 0,5)) − log(C/N). Hàng được chấm: bộ chính có n ≥ 3 (đúng phạm vi hệ thống nói) và trọng tài có n ≥ 3.

## 4. Câu hỏi và tiêu chuẩn (test, h = 28)
- **Q1. Hướng của trọng tài khớp bộ nào hơn?** Spearman của Δ trọng tài với Δ bộ chính và với Δ bộ hai, trên cùng hàng (11 origin, vì bộ hai không có n ở origin đầu). "Khớp bộ chính hơn" khi chênh dương và KTC trên 0; ngược lại tương tự; KTC chứa 0 là "chưa phân định".
- **Q2 (chính). Dự báo có hơn hằng số khi chấm bằng trọng tài không?** Mô hình đủ, bản 2, dự báo đã lưu. Tỉ lệ ba lớp của trọng tài khác của bộ chính vì số đếm khác, nên mọi mô hình được sửa tần suất như nhau: p_u × π_trọng tài(u) / π_chính(u), chuẩn hóa lại, π tính trên các origin *khác*. So RPS với hằng số tốt nhất của chính nhãn trọng tài. **Đạt** khi giảm dương và KTC trên 0. RPS không sửa tần suất báo kèm.
- **Q3. Có hơn công thức trộn có hiệu chỉnh không?** Như Q2, so với *trộn*. Đạt cùng luật.
- **Phụ**: Spearman giữa (p tăng − p giảm) và Δ trọng tài, của mô hình và của trộn; AUC tăng, giảm; ablation ngữ nghĩa; từng người đọc riêng; n trọng tài ≥ 10.
- KTC: bootstrap theo origin (cửa sổ không chồng), kèm bootstrap theo narrative. Kết luận "đạt" cần cả hai trên 0.
- **Mốc nhiễu**: Spearman của Δ giữa hai nửa tác giả của trọng tài, và giữa hai người đọc.

## 5. Cách đọc
- Q2 đạt, Q3 đạt: hệ thống đoán được hướng *thật*, không chỉ thói quen của bộ gán; câu "theo nhãn của bộ gán chính" được nới.
- Q2 đạt, Q3 không: có đoán được hướng, nhưng phần hơn công thức đếm chỉ thấy ở nhãn chính.
- Q2 không đạt: phải viết là hệ thống chỉ đoán được phép đo của chính nó. Không đổi luật, không thử người đọc khác để cứu.
- Test đã bị xem nên đây vẫn là mô tả; nhưng nhãn trọng tài thì chưa từng tồn tại khi mô hình được khóa.



7. **Sức phát hiện và cách đọc khi Q2 trượt** (26/12/2026 01:58, trước khi chấm test; sau khi GPT-6.2 soát mã, `docs/external/s7_review_code_codex.md`). Người soát chỉ ra rằng câu ở mục 5 "Q2 không đạt: hệ thống chỉ đoán được phép đo của chính nó" quá mạnh nếu phép chấm quá nhiễu. `s7_power.md` đo điều đó mà không dùng nhãn trọng tài: lấy nhãn bộ chính làm sự thật, giữ một phần tác giả, chấm lại. Trên test, Q2 đạt 100% / 95% / 25% số lần khi giữ 75% / 50% / 25% tác giả (n trung vị 6 / 4 / 2). Trên validation (5 origin): 60% / 10% / 2%.
   - Q1–Q3, cách tính và điều kiện "Đạt" **không đổi**. Cách đọc khi Q2 trượt, theo n trung vị của trọng tài trên các hàng hệ thống nói: **từ 4 trở lên**, giữ nguyên câu ở mục 5; **dưới 4**, viết "phép chấm không đủ sức, chưa phân định". Thay đổi này nới cho hệ thống và được ghi sau khi đã thấy validation âm (mục 5), nên phải khai.
   - Mức n này chỉ đúng nếu nhãn trọng tài nhiễu như nhãn bộ chính cùng cỡ; nhiễu hơn thì sức thấp hơn. Vì vậy báo kèm mức giảm quan sát được bên cạnh mức kỳ vọng ở cùng n.
   - Lô được chấm: mọi lô Gemini có lúc dừng; ghi danh sách vào `data/interim/s7/frozen_test.json`, hai báo cáo dùng chung danh sách này. Báo thêm: tỉ lệ bài đã đọc theo từng cửa sổ; Q1 chỉ trên narrative đã sống ở T−28 ngày; bootstrap khối hai origin kề nhau.

9. **Q4, thêm trước khi chấm test: dự báo *mức* có đúng theo trọng tài không?** (26/12/2026 02:13). Lý do: `s7_halves_val.md` (validation, chỉ bộ chính) cho thấy khi mốc n lấy từ nửa tác giả độc lập, lợi thế về hướng đổi từ +6,4% thành −4,7%, còn dự báo số tác giả tương lai giữ nguyên lợi thế (+11,6% so với trộn). Hướng so với số vừa đo thưởng cho việc đoán nhiễu của chính số đó; số tác giả tương lai thì không.
   - *Cách chấm*: mọi narrative còn sống ở 12 origin; dự báo m đã lưu (bản 2) của mỗi mô hình, mỗi origin quy về tổng số tác giả tương lai theo trọng tài; độ lệch Poisson với c của trọng tài. So đủ với giữ nguyên và với trộn. **Đạt** khi giảm dương và cả hai KTC (theo origin, theo narrative) trên 0. Báo kèm: chỉ hàng n ≥ 3 của bộ chính; bộ hai làm người chấm; bỏ ngữ nghĩa.
   - Q4 là câu hỏi **phụ, nghĩ ra sau** khi validation về hướng âm; Q2 vẫn là câu hỏi chính và phải báo trước Q4. Kết quả thử mã trên validation được phép xem trước.

11. **Sửa cách đọc sau khi `leakage-auditor` soát mã** (26/12/2026 07:11, trước khi khóa lô và chấm test). Không lỗi mã nào làm sai Q2, Q3; lô ngẫu nhiên theo ngày đăng (Kruskal p = 0,56).
   - **Q2 đạt không đủ để nói "hướng thật".** Trọng tài đọc lại bài của *chính các tác giả* đã nằm trong đầu vào, nên n của nó chung nhiễu chọn mẫu với đầu vào. Câu ở mục 5 thu lại thành: "hướng vẫn thấy khi người khác đọc lại cùng người viết; chưa chứng minh trên người viết khác".
   - **Q5, thêm trước khi chấm: hướng có còn khi mốc đo là người viết khác không?** `s7_halves.py test`: nhãn bộ chính, mô hình chỉ thấy nửa tác giả A, mốc n lấy từ nửa B. Còn nếu hơn hằng số trung bình dương ở cả hai ô "mốc B"; mất nếu âm. Trên validation: −5,7% và −4,7%, trong khi mốc A cho +6,4% và +7,1%. Chỉ là mô tả (khoảng là của các lần chia, không phải KTC).
   - **Q4 gọi đúng tên**: chia *tổng đã biết* của tuần cho các narrative (thị phần), không phải dự báo số người tuyệt đối. Nó được chọn sau khi thấy còn lợi thế trên validation. So sánh chính là với *trộn*, vì "giữ nguyên" yếu ở narrative nhỏ.
   - **n của trọng tài dễ cao hơn bộ chính** (nhiều cặp mỗi bài; GPT-6.2 góp khoảng nửa số cặp và có độ đúng thấp nhất, 0,82), nên ngưỡng n ≥ 4 ở mục 7 dễ đạt hơn lúc hiệu chỉnh. Thêm độ nhạy "bỏ GPT-6.2".
   - Q1 trong mã từng lọc thêm bộ hai n ≥ 3, luật không có: bỏ lọc, số có lọc báo kèm. "Hai người đọc cùng nêu" chỉ có 47 lô, báo nhưng không diễn giải.
   - Lúc khóa, danh sách lô và mã băm ghi vào `reports/tables/s7_frozen_test.txt` rồi commit trước khi chấm.



=== BẢNG

# S7 — Phân xử nhãn hướng bằng trọng tài đọc mở, test, h = 28

Luật: `docs/07_arbiter.md`. Sinh bởi `scripts/s7_arbiter.py report`.

Bài trọng tài đã đọc: 12314 (gpt-6-2-astra 89 lô, claude-opus-5-6 40 lô, gemini-4-neon-medium 179 lô); Gemini và Opus 5.6 cùng đọc 1880; 12 origin.

| Phép đo | Cặp bài–narrative | n trung vị (hàng hệ thống nói) | Giảm / chưa rõ / tăng |
|---|---|---|---|
| bộ chính | 12623 | 8 | 24% / 60% / 16% |
| trọng tài | 14260 | 7 | 17% / 72% / 10% |
| Gemini một mình | 6554 | 3 | 16% / 78% / 6% |
| Bỏ GPT | 7315 | 3 | 14% / 78% / 8% |
| Hai người đọc cùng nêu | 935 | 0 | 8% / 92% / 0% |
| Gemini, bài chung | 1269 | 0 | 16% / 84% / 0% |
| Opus 5.6, bài chung | 1988 | 1 | 20% / 77% / 2% |

Hàng chấm: 379 trên 480 hàng hệ thống nói.

Phần bài đã đọc theo từng cửa sổ 28 ngày (của mọi bài, mẫu là 25% tác giả): 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 8%, 9%, 9%.

| Đồng ý về hướng | Spearman Δ | κ nhãn |
|---|---|---|
| Hai nửa tác giả của trọng tài (20 lần chia) | 0.05 | 0.03 |
| Gemini và Opus 5.6 (cùng bài) | 0.57 | 0.29 |
| Trọng tài và bộ chính | 0.28 | 0.16 |
| Trọng tài và bộ hai | 0.09 | 0.04 |
| Bộ chính và bộ hai | 0.03 | 0.09 |

| Q1 (357 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| Spearman với bộ chính | 0.30 | 0.22 đến 0.39 | 0.19 đến 0.41 |
| Spearman với bộ hai | 0.09 | 0.00 đến 0.16 | -0.03 đến 0.21 |
| Chênh (chính trừ hai) | +0.21 | +0.11 đến +0.35 | +0.04 đến +0.36 |

Chỉ hàng bộ hai có n ≥ 3 (286 hàng): bộ chính 0.26, bộ hai 0.21.

Chỉ narrative đã sống ở T−28 ngày (309 hàng): bộ chính 0.27, bộ hai 0.20.

| Q2, Q3: chấm bằng trọng tài (379 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -3.7% | -10.5% đến +3.4% | -9.9% đến +2.4% |
| RPS, sửa tần suất: đủ so với trộn | +1.4% | -2.7% đến +5.4% | -1.8% đến +4.8% |
| RPS, sửa tần suất: trộn so với hằng số | -5.2% | -9.2% đến -0.9% | -9.6% đến -1.1% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +0.7% | -2.3% đến +3.2% | -1.3% đến +2.9% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +0.8% | -1.7% đến +2.5% | -1.1% đến +2.8% |
| RPS, để nguyên: đủ so với hằng số | -11.3% | -19.5% đến -3.5% | -21.6% đến -2.2% |
| RPS, để nguyên: đủ so với trộn | +1.3% | -3.8% đến +5.9% | -2.4% đến +5.6% |
| RPS, để nguyên: trộn so với hằng số | -12.8% | -18.3% đến -7.0% | -21.3% đến -5.8% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.1% | -2.7% đến +4.4% | -1.3% đến +3.6% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +0.7% | -1.9% đến +2.9% | -1.4% đến +3.0% |
| Spearman dự báo–Δ: đủ | 0.15 | 0.04 đến 0.27 | 0.05 đến 0.24 |
| Spearman dự báo–Δ: trộn | 0.01 | -0.08 đến 0.11 | -0.07 đến 0.10 |
| Spearman: đủ trừ trộn | +0.13 | +0.08 đến +0.20 | +0.08 đến +0.19 |
| AUC tăng | đủ 0.55; trộn 0.47 | | |
| AUC giảm | đủ 0.61; trộn 0.54 | | |

| Q4: thị phần tương lai khi biết tổng của tuần (độ lệch Poisson) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| trọng tài, mọi narrative (1432 hàng): đủ so với giữ nguyên | +17.6% | +14.6% đến +20.4% | +10.6% đến +24.4% |
| trọng tài, mọi narrative (1432 hàng): đủ so với trộn | +3.2% | +2.3% đến +4.0% | -0.3% đến +7.2% |
| trọng tài, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | -0.3% | -0.5% đến -0.0% | -1.1% đến +0.5% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với giữ nguyên | -0.1% | -4.5% đến +4.3% | -8.1% đến +11.0% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với trộn | +11.1% | +9.6% đến +12.6% | +6.2% đến +14.6% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.1% | +0.7% đến +1.5% | +0.4% đến +1.7% |
| bộ chính, mọi narrative (1432 hàng): đủ so với giữ nguyên | +32.9% | +27.7% đến +37.9% | +28.1% đến +37.3% |
| bộ chính, mọi narrative (1432 hàng): đủ so với trộn | +14.7% | +12.0% đến +17.1% | +11.9% đến +17.3% |
| bộ chính, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | +1.2% | +0.5% đến +1.9% | +0.5% đến +1.9% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với giữ nguyên | +29.2% | +22.5% đến +35.8% | +22.5% đến +35.6% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với trộn | +20.7% | +16.9% đến +23.8% | +16.7% đến +24.6% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.3% | +0.3% đến +2.2% | +0.1% đến +2.5% |
| bộ hai, mọi narrative (1432 hàng): đủ so với giữ nguyên | +11.3% | +8.6% đến +14.2% | +5.0% đến +18.2% |
| bộ hai, mọi narrative (1432 hàng): đủ so với trộn | +5.8% | +4.3% đến +6.9% | +2.6% đến +9.2% |
| bộ hai, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | +0.3% | -0.1% đến +0.7% | -0.4% đến +1.1% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với giữ nguyên | -5.3% | -9.6% đến -0.7% | -11.7% đến +3.2% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với trộn | +13.0% | +11.6% đến +14.3% | +10.7% đến +15.3% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.3% | +0.6% đến +2.0% | +0.5% đến +2.0% |

Bootstrap khối hai origin kề nhau (sửa tần suất, chấm bằng trọng tài):

- đủ so với hằng số: -3.7% (-9.1% đến +1.7%)
- đủ so với trộn: +1.4% (-1.9% đến +4.1%)


=== BẢNG Q5

# S7 — Lợi thế về hướng khi mốc đo là người khác (test, h = 28)

Mô hình chỉ thấy nửa tác giả A. 8 lần chia; trung bình (nhỏ nhất đến lớn nhất, không phải KTC); khoảng 1094 hàng mỗi lần, n ≥ 3 ở cả hai nửa.

| Mốc n | Tương lai c | Hơn hằng số | Hơn trộn | Trộn hơn hằng số | Spearman dự báo–Δ |
|---|---|---|---|---|---|
| A (đầu vào) | A | +10.0% (+9.4% đến +10.4%) | +7.2% (+5.2% đến +8.7%) | +3.0% (+1.6% đến +4.8%) | 0.42 (0.39 đến 0.45) |
| A (đầu vào) | B | +10.7% (+7.6% đến +13.1%) | +7.3% (+6.2% đến +8.5%) | +3.7% (+0.2% đến +6.1%) | 0.44 (0.36 đến 0.53) |
| B (người khác) | A | -2.8% (-6.8% đến -0.9%) | +4.0% (+2.3% đến +5.1%) | -7.1% (-10.4% đến -4.3%) | 0.13 (0.07 đến 0.18) |
| B (người khác) | B | -2.4% (-4.7% đến -0.4%) | +4.0% (+2.4% đến +5.0%) | -6.7% (-9.1% đến -5.0%) | 0.15 (0.11 đến 0.19) |

Cùng dự báo, đích là **thị phần tương lai** (chia tổng thật của tuần cho các narrative, độ lệch Poisson):

| Hàng | Chấm bằng | Hơn giữ nguyên | Hơn trộn |
|---|---|---|---|
| mọi narrative | nửa A | +28.2% (+26.5% đến +29.6%) | +8.4% (+7.3% đến +9.8%) |
| mọi narrative | nửa B | +28.4% (+25.7% đến +32.6%) | +8.1% (+6.6% đến +9.2%) |
| n ≥ 3 ở nửa A | nửa A | +20.0% (+18.0% đến +23.3%) | +13.4% (+11.0% đến +15.7%) |
| n ≥ 3 ở nửa A | nửa B | +21.2% (+16.2% đến +26.4%) | +13.2% (+11.2% đến +15.4%) |


=== PHÂN TÍCH

# 07 — Phân tích kết quả (S7)

**Câu hỏi: hệ thống đoán hướng thảo luận của một chủ đề tốt tới đâu, và tin được khi nào?**

**Trả lời ngắn.**
1. **Theo cách đếm của chính nó, hệ thống đoán hướng tốt hơn mọi đối thủ**: h = 28, test, sai số thấp hơn công thức trộn có hiệu chỉnh 11,5% (9,6 đến 13,0), thấp hơn tỉ lệ nền 16,3%.
2. **Lợi thế đó không đứng vững khi đổi người đo.** Trọng tài độc lập: −3,7% so với hằng số (KTC chứa 0). Đổi mốc sang nhóm người viết khác (bản rút gọn): −2,4% và −2,8% so với hằng số, dù vẫn hơn công thức trộn 4,0%. Theo luật ghi trước, phải kết luận: **hệ thống chỉ đoán được hướng theo phép đo của chính nó; chưa chứng minh được là đoán được hướng thảo luận thật.**
3. **Phần còn lại là tín hiệu yếu**: thứ tự "cái nào dễ tăng hơn" tương quan 0,15 với trọng tài (0,04 đến 0,27), công thức trộn chỉ 0,01. Đủ để xếp hạng tham khảo, không đủ để tin từng lời "tăng".
4. **Chia thị phần tương lai** (khi biết tổng của tuần) bền hơn hướng nhưng cũng chưa đạt trọn tiêu chuẩn ở trọng tài (mục 2).

Mọi số trên test là **mô tả**: test 2026 đã bị xem cho các giả thuyết khác trước đó (`07_disclosure.md`).

## 2. Hướng đo được có thật không: trọng tài độc lập

Hai bộ gán nhãn gần như không đồng ý về hướng (κ 0,11), nên S7 đo lại bằng hai cách. Luật và danh sách lô được commit trước khi chấm (`07_arbiter.md`, `s7_frozen_test.txt`).

**Cách 1: người đọc khác, cùng người viết.** Ba LLM (GPT-6.2, Opus 5.6, Gemini Neon) đọc 308 trong 854 lô, tức 12.314 bài, khoảng 36% số bài của mẫu 25% tác giả, ở 12 thời điểm; mù ngày và mù dự báo, mỗi lô một người đọc (`s7_arbiter_test.md`).

| Câu hỏi ghi trước (test, h = 28) | Kết quả | KTC theo thời điểm | KTC theo narrative | Đạt? |
|---|---|---|---|---|
| Q1. Trọng tài khớp bộ chính hơn bộ hai? (Spearman 0,30 và 0,09) | +0,21 | 0,11 đến 0,35 | 0,04 đến 0,36 | Khớp bộ chính hơn |
| **Q2 (chính). Hệ thống hơn hằng số?** | **−3,7%** | −10,5 đến 3,4 | −9,9 đến 2,4 | **Không** |
| Q3. Hơn công thức trộn? | +1,4% | −2,7 đến 5,4 | −1,8 đến 4,8 | Không |
| Q4 (phụ). Thị phần tương lai, mọi narrative, so với giữ nguyên | +17,6% | 14,6 đến 20,4 | 10,6 đến 24,4 | Có |
| Q4 (phụ). Như trên, so với trộn | +3,2% | 2,3 đến 4,0 | **−0,3** đến 7,2 | Không (sát ngưỡng) |

- **Theo luật ghi trước, phép chấm không bị coi là quá thưa.** Trọng tài đếm được trung vị 7 người mỗi hàng. Ở cỡ đó, nếu hướng của bộ chính là thật, Q2 phải ra khoảng +15 đến +18% (`s7_power.md`). Mức kỳ vọng này giả định trọng tài nhiễu ngang bộ chính; nhiễu hơn thì sức thấp hơn. Trên cùng 379 hàng, nhãn bộ chính cho +17,5%.
- **Trọng tài cũng nhiễu**: hai nửa tác giả của chính nó chỉ tương quan 0,05 về hướng. Vậy kết quả này là *không xác nhận được*, không phải *chứng minh hướng không đoán được*.
- **Q1 yếu hơn vẻ ngoài**: chỉ xét hàng bộ hai có ít nhất 3 người thì còn 0,26 và 0,21.
- **Validation cũng âm**: Q2 −13,0% (−18,0 đến −8,8); với riêng Opus 5.6 là −5,9% (theo thời điểm −11,4 đến −0,0; theo narrative −16,0 đến 3,3). Các độ nhạy định trước (bỏ GPT, Gemini một mình, n ≥ 10) đều không đạt.
- **Q4 ở narrative có từ 3 người**: hơn trộn 11,1% (cả hai KTC trên 0), nhưng **ngang với giữ nguyên thị phần** (−0,1%). Với bộ hai làm người chấm thì kém giữ nguyên 5,3%. Ở nhóm này công thức trộn là đối thủ yếu.

**Cách 2: cùng bộ gán, người viết khác.** Bản rút gọn của hệ thống (không ngữ nghĩa, chỉ logistic) học và dự báo từ nửa tác giả A; hướng được đo với mốc của A hoặc của B (`s7_halves_test.md`, trung bình 8 lần chia; khoảng là nhỏ nhất đến lớn nhất).

| Mốc so sánh | Hướng, hơn hằng số | Hướng, hơn trộn | Tương quan |
|---|---|---|---|
| Nhóm A, số hệ thống đã thấy | +10,0% và +10,7% | +7,2% và +7,3% | 0,42 và 0,44 |
| Nhóm B, người viết khác | **−2,8% và −2,4%** | +4,0% và +4,0% | 0,13 và 0,15 |

Thị phần tương lai thì giữ được khi chấm bằng nhóm B: hơn trộn 8,1%, hơn giữ nguyên 28,4% (từ 3 người: 13,2% và 21,2%).

**Cách giải thích hợp lý nhất: hồi quy về trung bình.** "Tăng" hay "giảm" được tính so với số *vừa đếm*. Số đó tình cờ cao thì lần sau dễ "giảm". Hệ thống học được điều này, và nó đúng về mặt thống kê, nhưng phần lớn là đoán sai số của phép đếm, không phải đoán dư luận. Đổi sang mốc không chung sai số thì phần hơn hằng số mất, phần hơn công thức trộn còn khoảng một nửa. Đây là suy luận phù hợp với cả hai phép đo, chưa phải chứng minh nhân quả.

"Hằng số" ở cả hai cách là tỉ lệ tính từ chính nhãn đem chấm (biết trước đáp án chung), nên khó thắng hơn tỉ lệ nền ở mục 1.

**Bài học cho người làm sau**: nhãn "tăng/giảm so với hiện tại" lấy từ cùng số đếm với đầu vào sẽ thổi phồng kết quả. Nên chấm bằng mốc đo độc lập.

