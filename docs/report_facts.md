# Nguồn số duy nhất của báo cáo, slide và QA (S9)

Mọi con số trong `reports/paper/`, `reports/slides/` và `reports/QA.md` phải có ở đây. `scripts/s9_check_numbers.py` kiểm hai chiều: chuỗi ở cột "Chuỗi trong nguồn" phải còn nguyên trong tệp nguồn, và số nào xuất hiện trong bài mà không có trong cột "Viết trong bài" hay "Số phụ" thì báo lỗi.

Quy ước: "+x%" là phần sai số giảm được so với đối thủ, âm là kém hơn. KTC là khoảng tin cậy 95%; nếu không ghi khác thì bootstrap khối 8 tuần. "Bộ chính" là bộ gán Qwen3, "bộ hai" là MiniLM + phi-4. Test là năm 2026 và **đã bị xem cho giả thuyết khác, nên mọi số trên test là mô tả**. Số theo bộ hai của S6b chỉ lấy bản đã sửa ở S8.

## A. Dữ liệu và lọc chủ đề

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| A1 | 15.844.178 bài; 1.878.540 ứng viên; 432.030 bài đúng chủ đề | reports/tables/s2_data_quality.md | 15,844,178 ;; 1,878,540 ;; 432,030 | Quy mô, 01/2023 đến 20/12/2026 |
| A12 | dạng làm tròn để nói miệng: gần 16 triệu, 432 nghìn | reports/tables/s2_data_quality.md | 15,844,178 ;; 432,030 | Chỉ trong lời nói |
| A2 | 73.978 tác giả; 68.663 thread; 1.450 ngày, 0 ngày trống | reports/tables/s2_data_quality.md | 73,978 / 68,663 ;; 1450 / 0 | Không thiếu ngày nào |
| A3 | 1% tác giả nhiều bài nhất viết 24,2% số bài | reports/tables/s2_data_quality.md | 24.2% số bài | Vì vậy đếm người, không đếm bài |
| A4 | một thread chiếm tới 45,2% số bài của một tuần, trung vị 12,1% | reports/tables/s2_data_quality.md | 12.1% / 45.2% | Như trên |
| A5 | precision 0,865 (0,828–0,895); recall trong ứng viên 0,786 (0,733–0,841) | docs/02_data.md | 0,828–0,895 (Wilson) ;; 0,733–0,841 | Đo trên 1.200 bài, 04/2023–06/2025, ba họ mô hình gán mù |
| A6 | recall cả hai vòng khoảng 0,69 (0,54–0,73) | docs/02_data.md | 0,69 (0,54–0,73) | Phải nói kèm A5 |
| A7 | κ 0,87–0,92 giữa ba họ mô hình | docs/02_data.md | 0,92 / 0,88 / 0,87 | |
| A8 | người chấm mù khớp 75/80 (κ 0,87) và 72/80 (κ 0,79) | docs/02_data.md | khớp đa số AI 75/80 bài, κ = 0,87 ;; khớp 72/80 bài, κ = 0,79 | Đo trên hai bộ lọc trước, một người |
| A9 | 35.967 nhãn huấn luyện bộ lọc; 7 kỳ | docs/02_data.md | 35.967 bài ;; cả 7 kỳ | Do mô hình ngôn ngữ gán |
| A10 | 3 dải mỗi dải 10.001 id bị thiếu, đã tải bù | docs/02_data.md | 3 dải × 10.001 id | |
| A13 | khoảng thiếu nhỏ 97 bài | docs/02_data.md | 97 id | |
| A11 | bộ lọc nhảy bậc ở mốc đổi mô hình, tỉ số 0,94 đến 1,13 | docs/02_data.md | (tỉ số 0,94–1,13) | Giới hạn |

## B. Narrative: chất lượng và độ ổn định

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| B1 | nghiệm thu lần 1 trượt: đúng mệnh đề 0,784, ARI hai seed 0,56 (cần 0,80 và 0,60) | docs/04_design.md | Đúng mệnh đề 0,784 ;; ARI hai seed 0,56 (cần 0,60) | Phải nêu là đã trượt một lần |
| B10 | một người chấm mù 100 mục nghiệm thu lần 2: 0,94 | reports/tables/s4_human.md | \| Người \| 0.94 \| 0.89–1.00 \| | Người chấm là tác giả đồ án |
| B2 | lần 2: đúng mệnh đề 0,940 (0,917–0,961), 400 lượt; narrative thật 0,925 (0,800–1,000), 40 phần tử | reports/tables/s4_accept2.md | 0.917–0.961 ;; 0.800–1.000 | Nói kèm: 385/400 mục dùng câu đã gặp lúc chỉnh |
| B3 | validation: đúng mệnh đề 0,800 (0,746–0,873), 250 lượt; narrative thật 0,800 (0,680–0,907), 100 phần tử; trái lập trường 0 | reports/tables/s4_validation.md | 0.746–0.873 ;; 0.680–0.907 | Chấm một lần sau khi khóa; là cận dưới |
| B4 | ARI hai tuần 0,99; hai seed 0,80, chỉ trên 32% số bài cả hai cùng gán; kể cả bài chưa khớp 0,42 | reports/tables/s4_accept2.md | \| trung bình \| 0.80 \| 0.32 \| 0.42 \| 0.99 \| | Không được báo 0,80 một mình |
| B5 | khoảng 8% số bài được gán | reports/tables/s4_accept2.md | \| 0.99 \| 0.96 \| 0.08 \| | Số đếm là của bài nói rõ mệnh đề |
| B6 | precision bộ chính 0,76 (0,68–0,86), bộ hai 0,62 (0,52–0,72); giữ được 49% và 60% cặp đúng; 450 cặp | reports/tables/s7_audit.md | 0.76 (0.68 đến 0.86) ;; 0.62 (0.52 đến 0.72) ;; 0.49 (0.44 đến 0.55) ;; 0.60 (0.55 đến 0.65) | Chênh precision 0,14 (0,02–0,27). Chấm từng cặp, không chấm hướng |
| B7 | chênh precision 0,14 (0,02–0,27) | reports/tables/s7_audit.md | 0.14 (0.02 đến 0.27) | |
| B8 | kho đã có tâm cho 106/108 cụm đông người nhất về sau | reports/tables/s4_coverage.md | 106/108 cụm | "Có tâm gần", chưa chắc cùng mệnh đề |
| B9 | AUC tách bài đúng mệnh đề: 0,65 bằng khoảng cách embedding, 0,79 bằng tổng điểm hai mô hình kiểm | docs/04_design.md | so với 0,65 của cosine ;; tổng 0,79 | Hai mẫu khác nhau (1.068 và 1.048 cặp) |

## C. Dự báo trên test 2026, bộ gán chính

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| C1 | hướng h = 28, so với trộn +11,5% (9,6 đến 13,0) | reports/tables/s6b_v2_test.md | \| +11.5% \| +9.8% đến +13.0% \| +9.6% đến +13.0% \| | "theo nhãn của bộ gán chính" |
| C2 | hướng h = 28, so với tỉ lệ nền +16,3% (11,7 đến 21,0) | reports/tables/s6b_v2_test.md | \| +16.3% \| +12.5% đến +20.0% \| +11.7% đến +21.0% \| | như C1 |
| C3 | hướng h = 28, so với giữ nguyên +19,7% (16,2 đến 23,4) | reports/tables/s6b_v2_test.md | \| +19.7% \| +16.7% đến +22.7% \| +16.2% đến +23.4% \| | như C1 |
| C4 | hướng h = 28, so với trộn + đặc trưng +5,5% (4,0 đến 7,0) | reports/tables/s6b_v2_test.md | \| +5.5% \| +4.1% đến +6.7% \| +4.0% đến +7.0% \| | như C1 |
| C5 | hướng h = 28, so với bỏ ngữ nghĩa +2,9% (2,0 đến 4,0) | reports/tables/s6b_v2_test.md | \| +2.9% \| +2.1% đến +3.8% \| +2.0% đến +4.0% \| | "nhỏ"; không nói "chắc chắn giúp" |
| C6 | h = 14: +11,1% (8,5 đến 14,3); +13,8% (11,7 đến 16,2); +5,2% (3,5 đến 6,6); +2,0% (1,1 đến 3,0); +1,0% (0,3 đến 1,8) | reports/tables/s6b_v2_test.md | +8.5% đến +14.3% ;; +11.7% đến +16.2% ;; +3.5% đến +6.6% ;; +1.1% đến +3.0% ;; +0.3% đến +1.8% | Thứ tự: nền, giữ nguyên, trộn, trộn + đặc trưng, bỏ ngữ nghĩa |
| C7 | h = 7: +9,1% (7,4 đến 10,9); +7,7% (6,5 đến 8,9); +2,4% (1,6 đến 3,2); +1,4% (0,7 đến 1,9); +0,4% (0,1 đến 0,7) | reports/tables/s6b_v2_test.md | +7.4% đến +10.9% ;; +6.5% đến +8.9% ;; +1.6% đến +3.2% ;; +0.7% đến +1.9% ;; +0.1% đến +0.7% | Thứ tự như C6 |
| C8 | số người (CRPS) h = 28: so với trộn +7,8% (6,4 đến 9,3); giữ nguyên +12,1% (8,1 đến 16,5); bỏ ngữ nghĩa +0,6% (0,3 đến 0,9) | reports/tables/s6b_v2_test.md | +6.4% đến +9.3% ;; +8.1% đến +16.5% ;; +0.3% đến +0.9% | |
| C9 | số người h = 14: +4,6% (4,0 đến 5,2); +9,5% (6,9 đến 12,1). h = 7: +3,2% (2,6 đến 3,8); +5,7% (4,1 đến 7,5) | reports/tables/s6b_v2_test.md | +4.0% đến +5.2% ;; +6.9% đến +12.1% ;; +2.6% đến +3.8% ;; +4.1% đến +7.5% | Trộn rồi giữ nguyên |
| C20 | khoảng 80% ở 28 ngày thật ra chứa 93% số đếm (mọi narrative), 88% khi dự báo từ 3 người | reports/tables/s6b_calibration_test.md | mọi narrative 93%; dự báo từ 3 người trở lên 88% | "khoảng quá rộng" |
| C10 | 1.924 hàng, 47 tuần; 5.645 hàng cho số người; 130 narrative | reports/tables/s6b_v2_test.md | 1924 hàng, 47 tuần ;; 5645 hàng, 47 tuần | Các tuần chồng nhau; khoảng 12 kỳ độc lập |
| C11 | 130 narrative; 75% được lợi so với trộn; bỏ 5 narrative lợi nhất còn +10,1% | reports/tables/s6b_robust.md | 130 narrative ;; \| 75% \| +10.1% \| | |
| C12 | hướng so với trộn: train +5,1% (2,8 đến 7,8) | reports/tables/s6b_v2_train.md | \| +5.1% \| +2.7% đến +7.7% \| +2.8% đến +7.8% \| | train đã dùng để thiết kế |
| C13 | hướng so với trộn: validation +8,2% (5,8 đến 10,2), 22 tuần | reports/tables/s6b_v2_val.md | \| +8.2% \| +5.4% đến +11.5% \| +5.8% đến +10.2% \| | |
| C14 | nhóm trên 38% (nói) và 27% (thật) khi nói tăng; 48% và 50% khi nói giảm | reports/tables/s6b_calibration_test.md | 38% / 27% ;; 48% / 50% | "xác suất giảm sát, tăng bị nói quá" |
| C15 | nói "giảm" từ 0,5: đúng 78% trong 122 lần; "tăng": 53% trong 45 lần | reports/tables/s7_system.md | \| giảm \| 122 \| 63% \| 78% \| ;; \| tăng \| 45 \| 57% \| 53% \| | Phải kèm: đối thủ 78% (67 lần), 65% (31 lần) |
| C16 | trộn + đặc trưng: 78% trong 67 lần, 65% trong 31 lần | reports/tables/s7_system.md | \| giảm \| 67 \| 59% \| 78% \| ;; \| tăng \| 31 \| 55% \| 65% \| | |
| C17 | dưới 28 ngày tuổi +21,8% (12,3 đến 29,3); từ 84 ngày +7,4% (5,8 đến 9,0) | reports/tables/s7_system.md | +12.3% đến +29.3% ;; +5.8% đến +9.0% | So với trộn; một phần vì trộn yếu ở nhóm đó |
| C18 | số thật vượt trên khoảng 95%: 1,6% số hàng, 8% tổng sai số | reports/tables/s7_system.md | 89 (1.6%) \| 8% | Sai số chủ yếu là nhiều lệch nhỏ |
| C19 | nhãn: 21% giảm, 66% chưa rõ, 13% tăng | reports/tables/s6b_ruler.md | 21% / 66% / 13% | h = 28, test, bộ chính |

## D. Top-5

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| D1 | h = 28: 3,60 trên 5, chép lại 3,60, chênh 0,00 (−0,11 đến 0,23); trộn 3,45 | reports/tables/s9_top5.md | \| 28 \| 47 \| 3.60 \| 3.60 \| 3.45 \| +0.00 (-0.11 đến +0.23) \| | "ngang chép lại 28 ngày trước" |
| D2 | h = 14: 3,33 và 3,33, chênh 0,00 (−0,10 đến 0,14); trộn 3,29 | reports/tables/s9_top5.md | \| 14 \| 49 \| 3.33 \| 3.33 \| 3.29 \| +0.00 (-0.10 đến +0.14) \| | |
| D3 | h = 7: 3,20 và 3,30, chênh −0,10 (−0,22 đến 0,06); trộn 3,18 | reports/tables/s9_top5.md | \| 7 \| 50 \| 3.20 \| 3.30 \| 3.18 \| -0.10 (-0.22 đến +0.06) \| | "thấp hơn chút, KTC chứa 0" |

## E. Hướng khi đổi người đo (test, h = 28)

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| E1 | trọng tài: so với hằng số −3,7% (theo thời điểm −10,5 đến 3,4; theo narrative −9,9 đến 2,4) | reports/tables/s7_arbiter_test.md | \| -3.7% \| -10.5% đến +3.4% \| -9.9% đến +2.4% \| | "không xác nhận được", KHÔNG nói "chứng minh hướng không đoán được" |
| E2 | trọng tài: so với trộn +1,4% (−2,7 đến 5,4; −1,8 đến 4,8) | reports/tables/s7_arbiter_test.md | \| +1.4% \| -2.7% đến +5.4% \| -1.8% đến +4.8% \| | |
| E3 | cùng 379 hàng, nhãn bộ chính: +17,5% (13,0 đến 22,1) so với hằng số | reports/tables/s7_arbiter_test.md | \| +17.5% \| +13.0% đến +22.1% \| +12.8% đến +22.4% \| | Loại khả năng do tập con |
| E4 | trọng tài đọc 12.314 bài, 308/854 lô, 12 thời điểm | reports/tables/s7_arbiter_test.md | Bài trọng tài đã đọc: 12314 | GPT-6.2, Opus 5.6, Gemini Neon; mù ngày và dự báo |
| E5 | 308 trong 854 lô | docs/07_analysis.md | 308 trong 854 lô | Đổi người đọc bốn lần vì hết hạn mức |
| E6 | tương quan với thay đổi thật: hệ thống 0,15 (0,04 đến 0,27), trộn 0,01 | reports/tables/s7_arbiter_test.md | \| 0.15 \| 0.04 đến 0.27 \| ;; \| 0.01 \| -0.08 đến 0.11 \| | "tín hiệu yếu" |
| E7 | hai nửa tác giả của trọng tài chỉ tương quan 0,05 | reports/tables/s7_arbiter_test.md | (20 lần chia) \| 0.05 \| | Trọng tài cũng nhiễu |
| E8 | mốc cùng nhóm A: +10,0% và +10,7% so với hằng số | reports/tables/s7_halves_test.md | \| +10.0% (+9.4% đến +10.4%) ;; \| +10.7% (+7.6% đến +13.1%) | Bản rút gọn, trung bình 8 lần chia; khoảng là nhỏ nhất–lớn nhất |
| E9 | mốc nhóm B: −2,8% và −2,4% so với hằng số; vẫn hơn trộn +4,0% | reports/tables/s7_halves_test.md | \| -2.8% (-6.8% đến -0.9%) \| +4.0% (+2.3% đến +5.1%) ;; \| -2.4% (-4.7% đến -0.4%) \| +4.0% (+2.4% đến +5.0%) | |
| E24 | chia đôi, mốc A: +10,0% (9,4 đến 10,4), so trộn +7,2% (5,2 đến 8,7), ρ 0,42; kết quả B: +10,7% (7,6 đến 13,1), +7,3% (6,2 đến 8,5), ρ 0,44 | reports/tables/s7_halves_test.md | +7.2% (+5.2% đến +8.7%) ;; 0.42 (0.39 đến 0.45) ;; +7.3% (+6.2% đến +8.5%) ;; 0.44 (0.36 đến 0.53) | Bản rút gọn; khoảng là nhỏ nhất và lớn nhất của 8 lần chia |
| E25 | chia đôi, mốc B: −2,8% (−6,8 đến −0,9), so trộn +4,0% (2,3 đến 5,1), ρ 0,13; kết quả B: −2,4% (−4,7 đến −0,4), +4,0% (2,4 đến 5,0), ρ 0,15 | reports/tables/s7_halves_test.md | 0.13 (0.07 đến 0.18) ;; 0.15 (0.11 đến 0.19) | Như E24 |
| E26 | chia đôi, mốc B, kết quả B: trộn kém hằng số −6,7% (−9,1 đến −5,0) | reports/tables/s7_halves_test.md | -6.7% (-9.1% đến -5.0%) | Nêu cạnh "vẫn hơn trộn 4,0%" |
| E27 | trọng tài đọc khoảng 9% số bài mỗi kỳ | reports/tables/s7_arbiter_test.md | 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 8%, 9%, 9% | Mẫu 25% tác giả (E20) |
| C21 | narrative 28 đến 84 ngày tuổi: +20,9% (17,1 đến 24,8) so với trộn | reports/tables/s7_system.md | +20.9% (+17.1% đến +24.8%) | Đi cùng C17 |
| A14 | nhãn học: κ 0,82 đến 0,90 trên các bài gán chung | docs/02_data.md | κ = 0,90 (300 bài, đợt đầu) và 0,82 (200 bài, đợt p6) | Không phải ba bên cùng gán mọi bài |
| E10 | bộ hai cùng thước: so với trộn −5,1% (−8,7 đến −1,7); so với hằng số −11,7% (−15,6 đến −8,1); κ 0,12; 1.299 hàng | reports/tables/s6b_ruler.md | \| 1299 \| 29% / 63% / 8% \| 0.12 \| -5.1% (-8.7% đến -1.7%) ;; -11.7% (-15.6% đến -8.1%) | Bản đã sửa ở S8 |
| E11 | bộ chính so với hằng số tốt nhất: +16,1% (11,4 đến 20,9) | reports/tables/s6b_ruler.md | +16.1% (+11.4% đến +20.9%) | |
| E12 | hai nửa tác giả của cùng bộ chính chỉ đồng ý κ 0,05 (validation) | reports/tables/s7_noise.md | \| n ≥ 3 (720) \| 0.05 \| 0.19 \| | Mốc nhiễu để đọc κ 0,12 |
| E13 | mô phỏng: nếu hướng thật thì phép chấm cho khoảng +15% đến +18% | docs/07_analysis.md | khoảng +15 đến +18% | Giả định trọng tài nhiễu ngang bộ chính |
| E14 | số người trung vị trọng tài đếm được: 7 | reports/tables/s7_arbiter_test.md | \| trọng tài \| 14260 \| 7 \| | |
| E15 | validation cũng âm −13,0% (−18,0 đến −8,8) | docs/07_analysis.md | Q2 −13,0% (−18,0 đến −8,8) | |
| E18 | trọng tài, để nguyên xác suất: so với hằng số −11,3% (−19,5 đến −3,5) | reports/tables/s7_arbiter_test.md | \| -11.3% \| -19.5% đến -3.5% \| | Luôn đứng cạnh −3,7%, là số sau khi chỉnh tần suất nhãn theo luật |
| E19 | Q1: tương quan với bộ chính 0,30, với bộ hai 0,09 | docs/07_analysis.md | (Spearman 0,30 và 0,09) | |
| E20 | trọng tài đọc mẫu 25% tác giả | reports/tables/s7_arbiter_test.md | mẫu là 25% tác giả | |
| E17 | lỡ thấy một bảng khi trọng tài mới đọc 55 lô | docs/07_arbiter.md | mới đọc 55/854 lô | Khai ở phụ lục |
| E16 | lời "giảm" từ 0,5 theo trọng tài đúng 40% (20 lần), "tăng" 11% (9 lần) | reports/tables/s7_system.md | \| giảm \| 20 \| 66% \| 40% \| ;; \| tăng \| 9 \| 60% \| 11% \| | Ít lần |

## F. Mức thảo luận (chia tổng đã biết của kỳ), test, h = 28, 12 thời điểm

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| F1 | bộ chính: +32,9% (27,7 đến 37,9) so với giữ nguyên; +14,7% (12,0 đến 17,1) so với trộn | reports/tables/s7_arbiter_test.md | \| +32.9% \| +27.7% đến +37.9% \| ;; \| +14.7% \| +12.0% đến +17.1% \| | Luôn nói "khi biết tổng của kỳ" |
| F2 | trọng tài: +17,6% (14,6 đến 20,4); +3,2% (2,3 đến 4,0), theo narrative −0,3 đến 7,2 | reports/tables/s7_arbiter_test.md | \| +17.6% \| +14.6% đến +20.4% \| ;; \| +3.2% \| +2.3% đến +4.0% \| -0.3% đến +7.2% \| | So với trộn: không đạt chuẩn đã định |
| F3 | bộ hai: +11,3% (8,6 đến 14,2); +5,8% (4,3 đến 6,9) | reports/tables/s7_arbiter_test.md | \| +11.3% \| +8.6% đến +14.2% \| ;; \| +5.8% \| +4.3% đến +6.9% \| | |
| F4 | người viết khác: +28,4% (25,7 đến 32,6); +8,1% (6,6 đến 9,2) | reports/tables/s7_halves_test.md | +28.4% (+25.7% đến +32.6%) \| +8.1% (+6.6% đến +9.2%) | Bản rút gọn; khoảng của 8 lần chia |
| F5 | từ 3 người, so với giữ nguyên: trọng tài −0,1% (−4,5 đến 4,3), bộ hai −5,3% (−9,6 đến −0,7) | reports/tables/s7_arbiter_test.md | \| -0.1% \| -4.5% đến +4.3% \| ;; \| -5.3% \| -9.6% đến -0.7% \| | Phải nêu |
| F6 | từ 3 người, so với trộn: trọng tài +11,1% (9,6 đến 12,6) | reports/tables/s7_arbiter_test.md | \| +11.1% \| +9.6% đến +12.6% \| | Ở nhóm này trộn là đối thủ yếu |
| F7 | 1.432 hàng; 480 hàng từ 3 người | reports/tables/s7_arbiter_test.md | mọi narrative (1432 hàng) ;; n ≥ 3 (480 hàng) | |

## G. Dự báo đăng ký trước, đợt 30/11/2026: sơ bộ (G1–G5, 26/28 ngày) và **chính thức** (G9–G14, đủ 28 ngày, chấm 28/12/2026)

Số chính thức là số để nói; số sơ bộ báo kèm vì luật yêu cầu báo cả hai lần.

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| G1 | bộ chính, mức thảo luận: +20,4% so với giữ nguyên, +11,7% so với trộn | reports/registered/so_bo_2026-11-30.md | \| chính \| Mức thảo luận, mọi narrative \| 119 \| +20,4% \| +11,7% \| | Một đợt, thiếu 2 ngày, không kiểm định |
| G2 | bộ hai, mức thảo luận: +0,5% và −0,8% | reports/registered/so_bo_2026-11-30.md | \| hai \| Mức thảo luận, mọi narrative \| 119 \| +0,5% \| -0,8% \| | Phải đứng cạnh G1 |
| G3 | hướng, bộ chính: +3,6% so với trộn, +1,1% so với tỉ lệ nền | reports/registered/so_bo_2026-11-30.md | \| chính \| Hướng (RPS) \| 39 \| +8,1% \| +3,6% \| +2,2% \| +0,6% \| +1,1% \| | |
| G4 | hướng, bộ hai: +3,3% và −2,0% | reports/registered/so_bo_2026-11-30.md | \| hai \| Hướng (RPS) \| 32 \| +9,6% \| +3,3% \| +1,2% \| +1,9% \| -2,0% \| | |
| G5 | từ 3 người, so với giữ nguyên: +12,6% (bộ chính) và −1,9% (bộ hai) | reports/registered/so_bo_2026-11-30.md | \| 39 \| +12,6% \| +20,2% \| ;; \| 39 \| -1,9% \| +4,7% \| | |
| G6 | 361 dự báo, 3 đợt 30/11, 07/12, 14/12/2026; chín 28/12/2026, 04/01 và 11/01/2027; 21/26 ngày đã có trong kho lúc đăng ký | docs/09_forecast.md | 361 dòng, origin 30/11, 07/12, 14/12/2026 | Đợt sạch nhất là 14/12 |
| G7 | 21/26 ngày | docs/07_analysis.md | 21/26 ngày đã nằm trong kho | |
| G8 | bộ lọc học lại trùng 97,0% quyết định cũ | docs/07_analysis.md | trùng 97,0% quyết định khóa | |
| G9 | chính thức, bộ chính, mức thảo luận: +18,9% so với giữ nguyên, +10,6% so với trộn | reports/registered/chinh_thuc_2026-11-30.md | \| chính \| Mức thảo luận, mọi narrative \| 119 \| +18,9% \| +10,6% \| | Một đợt, không kiểm định |
| G10 | chính thức, bộ hai, mức thảo luận: +0,3% và −0,4% | reports/registered/chinh_thuc_2026-11-30.md | \| hai \| Mức thảo luận, mọi narrative \| 119 \| +0,3% \| -0,4% \| | Phải đứng cạnh G9 |
| G11 | chính thức, hướng, bộ chính: −0,3% so với trộn, −2,5% so với tỉ lệ nền | reports/registered/chinh_thuc_2026-11-30.md | \| chính \| Hướng (RPS) \| 39 \| +8,2% \| -0,3% \| -1,2% \| -1,1% \| -2,5% \| | Kém tỉ lệ nền ở cả hai bộ |
| G12 | chính thức, hướng, bộ hai: +2,8% và −5,8% | reports/registered/chinh_thuc_2026-11-30.md | \| hai \| Hướng (RPS) \| 32 \| +5,2% \| +2,8% \| +1,0% \| +1,2% \| -5,8% \| | Phải đứng cạnh G11 |
| G13 | chính thức, từ 3 người, so với giữ nguyên: +11,6% (bộ chính) và −1,7% (bộ hai) | reports/registered/chinh_thuc_2026-11-30.md | \| 39 \| +11,6% \| +16,5% \| ;; \| 39 \| -1,7% \| +5,3% \| | |
| G14 | 21/28 ngày của đợt 30/11 đã có trong kho lúc đăng ký | reports/registered/2026-12-25_h28_scoring.md | 21/28 ngày của origin 30/11 | Dự báo không dùng phần đó |

## H. Ngữ nghĩa (ablation và giả thuyết)

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| H1 | ΔAP −0,002 (−0,011 đến 0,012), không đạt; MDE 0,055 đến 0,064 | reports/tables/s6_test.md | \| 8 \| -0,002 \| -0,011 đến 0,012 \| | Giả thuyết xác nhận duy nhất về ngữ nghĩa. Không nói "không có tác dụng" |
| H2 | MDE khoảng 0,06 | reports/tables/s5_mde.md | \| 28 \| 4 \| 0,040 \| 0,064 \| ;; \| 28 \| 8 \| 0,053 \| 0,055 \| | |
| H3 | 47 thời điểm, 2.017 ứng viên, 75 ca dương (0,037) | reports/tables/s6_test.md | 47 origin, 2017 ứng viên, 75 dương (tỉ lệ nền 0,037) | |
| H12 | precision@5 của logistic: 0,20 (T), 0,21 (T+X, T+X+S); quay về trung bình 0,20 | reports/tables/s6_test.md | \| 0,90 \| 0,21 \| 0,117 \| ;; \| 0,87 \| 0,20 \| -0,007 \| | Bài toán "chưa nổi bật mà sắp nổi", khác Top-5 toàn kho |
| H13 | M1: 13,6% khi biết tổng, +7,0% khi không | docs/07_disclosure.md | 13,6% (h = 28); không biết tổng thì +7,0% | Phụ lục |
| H14 | H8 theo bộ hai +3,3% | docs/07_disclosure.md | nhãn thứ hai +3,3% | Phụ lục |
| H15 | dạng phần trăm của S@1: 20,3% và 37,3% | reports/tables/s7_ladder.md | \| BM25 \| 0,203 \| ;; \| Qwen3 4B \| 0,373 \| | |
| H4 | AP: logistic T 0,245; T+X 0,238; T+X+S 0,236; TabPFN 0,227; quay về trung bình 0,216; mức 28 ngày 0,157; Chronos-2 0,112; BERTrend phỏng theo 0,046; đà 0,037 | reports/tables/s6_test.md | \| logistic T \| 0,245 \| ;; \| logistic TX \| 0,238 \| ;; \| logistic TXS \| 0,236 \| ;; \| TabPFN T \| 0,227 \| ;; \| Quay về trung bình \| 0,216 \| ;; \| Mức 28 ngày \| 0,157 \| ;; \| Chronos-2 \| 0,112 \| ;; \| BERTrend phỏng theo \| 0,046 \| ;; \| Đà \| 0,037 \| | BERTrend là bản phỏng theo, không phải bản gốc |
| H16 | AP hơn tỉ lệ nền (KTC khối 8): 0,208 (0,168; 0,307); 0,201 (0,157; 0,304); 0,199 (0,154; 0,305); 0,190 (0,152; 0,304); 0,179 (0,153; 0,324); 0,120 (0,096; 0,209); 0,075 (0,062; 0,117); 0,009 (0,007; 0,013); 0,000 (−0,003; 0,006) | reports/tables/s6_test.md | 0,208 \| 0,164 đến 0,320 \| 0,168 đến 0,307 ;; 0,009 \| 0,006 đến 0,014 \| 0,007 đến 0,013 |  |
| H17 | AP logistic đủ đặc trưng trừ quay về trung bình: 0,020 (−0,052 đến 0,055) | reports/tables/s6_test.md | logistic TXS trừ Quay về trung bình \| 0,020 \| -0,052 đến 0,055 | Không khác có ý nghĩa |
| E21 | chỉnh tần suất chỉ bằng quá khứ: −6,6% (−14,0 đến 0,9) so với hằng số | reports/tables/s10_shift_past.md | -6.6% \| -14.0% đến +0.9% | Phép kiểm thêm ở S10, không thay −3,7% |
| E22 | ca báo động giả ở Hình 4: xác suất tăng 0,48 | reports/tables/s7_system.md | 10% / 42% / 48% | Chưa tới 0,5 |
| E23 | sức phát hiện khi chỉ giữ một nửa tác giả: vẫn hơn hằng số 10,9%, đạt 95% số lần | reports/tables/s7_power.md | \| test \| 50% \| 344 \| 4 \| +10.9% \| 95% \| | Giả định nhãn bộ chính là thật |
| H5 | tìm bài cùng mệnh đề (S@1): BM25 0,203; Qwen3 4B 0,373; LLM 0,623; 300 bài | reports/tables/s7_ladder.md | \| BM25 \| 0,203 \| ;; \| Qwen3 4B \| 0,373 \| ;; \| LLM \| 0,623 \| | 4B hơn BM25 0,170 (0,103 đến 0,237) |
| H6 | chênh 0,170 (0,103 đến 0,237) | reports/tables/s7_ladder.md | 0,103 đến 0,237 | |
| H7 | hướng, bộ hai: ngữ nghĩa +1,2% (0,1 đến 2,3) | reports/tables/s6b_second.md | \| +1.2% \| +0.3% đến +2.2% \| +0.1% đến +2.3% \| | |
| H8 | trọng tài: ngữ nghĩa trên hướng +0,8% (−1,7 đến 2,5); trên mức thảo luận −0,3% (−0,5 đến 0,0) | reports/tables/s7_arbiter_test.md | \| +0.8% \| -1.7% đến +2.5% \| ;; \| -0.3% \| -0.5% đến -0.0% \| | |
| H9 | thêm ngữ nghĩa vào đếm 336 ngày: −0,3% (−1,2 đến 0,8) | reports/tables/s7_nested_test.md | -1.2% đến +0.8% | H8 trong bảng khai, không đạt |
| H10 | giảm độ lệch 3,2%, trong đó chỉ đếm dài hạn đã được 2,2% | reports/tables/s6_h2.md | \| 28 \| 0,032 \| 0,022 \| | H2 trong bảng khai; không quy cho ngữ nghĩa |
| H11 | narrative mới sinh: +8,0% bộ chính, +0,5% bộ hai | docs/07_disclosure.md | Đạt 8,0% với nhãn chính ;; (+0,5%, KTC chứa 0) | H6, H6b: thăm dò, không xác nhận |

## I. Ba case (máy chọn theo luật ghi trước)

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| I1 | đúng, 27/04/2026: 3% / 26% / 72%; 29 → 49,4 → 52; tuần 6, 10, 6, 8 rồi 4, 15, 18, 16; trọng tài 6 → 9, chưa rõ | reports/tables/s7_system.md | 3% / 26% / 72% \| 29 → 49.4 → 52 \| tăng \| 6 → 9, chưa rõ \| 6, 10, 6, 8 \| 4, 15, 18, 16 | |
| I2 | báo động giả, 02/03/2026: 10% / 42% / 48%; 64 → 78,1 → 51; tuần 23, 12, 17, 15 rồi 18, 16, 16, 9; trọng tài 10 → 3, giảm | reports/tables/s7_system.md | 10% / 42% / 48% \| 64 → 78.1 → 51 \| giảm \| 10 → 3, giảm \| 23, 12, 17, 15 \| 18, 16, 16, 9 | |
| I3 | bỏ sót, 02/02/2026: 28% / 67% / 5%; 5 → 3,7 → 10; tuần 3, 0, 2, 1 rồi 2, 4, 0, 4; trọng tài 7 → 15, tăng | reports/tables/s7_system.md | 28% / 67% / 5% \| 5 → 3.7 → 10 \| tăng \| 7 → 15, tăng \| 3, 0, 2, 1 \| 2, 4, 0, 4 | |

## K. Tham số thiết kế (không phải kết quả)

| Mã | Viết trong bài | Tệp nguồn | Chuỗi trong nguồn | Câu được phép nói |
|---|---|---|---|---|
| K1 | bán kính 0,55; nhập ở 0,65; độ phủ hai chiều 0,30; tổng log-odds từ 38 | docs/04_design.md | **Bán kính 0,55, nhập ở 0,65** ;; hai mô hình ≥ 38 ;; hai chiều ≥ 0,30 | |
| K2 | α = 0,2; chỉ chấm hướng khi n ≥ 3 | docs/09_forecast.md | α = 0,2 là chính ;; Chỉ chấm narrative có n ≥ 3 | |
| K3 | mức chung từ 26 thời điểm gần nhất; nửa đời 1–64 tuần | docs/09_forecast.md | 26 origin gần nhất đã chín ;; (nhiều nửa đời 1–64 tuần) | |
| K4 | nổi bật: K = 5, sàn người/thread 4/3 ở 7 ngày, 5/3 ở 14 và 28 ngày | docs/01_problem.md | **4/3** ở 7 ngày, **5/3** ở 14 và 28 ngày | |
| K6 | α = 0,1 làm 82% ca thành chưa rõ (train) | docs/09_forecast.md | ở 0,1 có 82% ca "chưa rõ" | Lý do chọn 0,2; đã thử 0,1; 0,2; 0,3 |
| K7 | chủ đề lập trình có 7.820 văn bản trong 06/2025, gấp nhiều lần giáo dục 818 | docs/01_problem.md | **7.820** ;; \| giáo dục \| 465 \| 818 \| | Đếm từ khóa, chưa qua bộ lọc |
| K8 | xáo thời điểm theo thread: số nhãn nổi bật thật chỉ bằng 0,8–1,2 lần (0,8 đến 1,2) số sinh ra do ngẫu nhiên | docs/05_design.md | Tỉ số thật nằm trong 0,8–1,2 | Train; phải nêu là điểm yếu của bài toán xếp hạng |
| K9 | nhãn trôi theo lượng bài: −0,06 ở 28 ngày, 0,38 ở 14 ngày | docs/DECISIONS.md | (−0,06 so với 0,38 ở 14) | Lý do lấy 28 ngày làm chính; chọn sau khi thấy số train |
| K5 | thử 31 tổ hợp đặc trưng ngữ nghĩa; 35 bộ trên train | docs/07_disclosure.md | S6 đã thử 35 bộ đặc trưng trên train | |

## Số phụ
Số không phải kết quả, được phép xuất hiện: mốc thời gian và năm; horizon 7, 14, 28 ngày; mức 95% và 80%; số thứ tự hình, bảng, mục, trang; số của bài báo khác (kèm trích dẫn, đối chiếu ở mục L); 56 ngày (cửa sổ chưa thử, QA câu 3); 70% (ví dụ giải thích xác suất 0,7, QA câu 9).

## L. Số lấy từ công trình khác (đã đọc toàn văn; ghi chú ở `docs/external/s9_reading_*.md`)

Bài chỉ trích một con số: 17 lĩnh vực có rò rỉ (Kapoor & Narayanan 2023, tóm tắt). Các công trình khác được dẫn bằng lời, không kèm số.
