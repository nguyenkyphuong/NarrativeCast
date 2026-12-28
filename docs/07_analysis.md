# 07 — Phân tích kết quả (S7)

**Câu hỏi: hệ thống đoán hướng thảo luận của một chủ đề tốt tới đâu, và tin được khi nào?**

**Trả lời ngắn.** Trên test, khi biết tổng của kỳ, hệ thống chia **mức thảo luận sắp tới** tốt hơn giữ nguyên theo cả bốn cách chấm, nhưng ở đợt đăng ký trước đầu tiên bộ gán hai không xác nhận (mục 9); dự báo **tăng hay giảm** thì chưa được xác nhận.

| Chia thị phần 28 ngày tới, mọi narrative, test | So với giữ nguyên | So với trộn |
|---|---|---|
| Bộ gán chính | +32,9% (27,7 đến 37,9) | +14,7% (12,0 đến 17,1) |
| Bộ gán chính, người viết khác (bản rút gọn, khoảng của 8 lần chia) | +28,4% (25,7 đến 32,6) | +8,1% (6,6 đến 9,2) |
| Bộ gán hai | +11,3% (8,6 đến 14,2) | +5,8% (4,3 đến 6,9) |
| Trọng tài độc lập | +17,6% (14,6 đến 20,4) | +3,2% (2,3 đến 4,0) |

KTC theo thời điểm. Phải đọc kèm: đây là chia *tổng đã biết* của kỳ, không phải số người tuyệt đối; bảng được đưa lên đầu **sau khi** hướng trượt; so với trộn, KTC theo narrative của trọng tài chạm 0 (−0,3 đến 7,2); và với narrative từ 3 người, không thấy hơn giữ nguyên theo trọng tài (−0,1%) và bộ hai (−5,3%); KTC theo narrative của cả hai đều chứa 0. Q4 được chọn sau khi thấy lợi thế trên validation.

1. **Theo cách đếm của chính nó, hệ thống đoán hướng tốt hơn mọi đối thủ**: h = 28, test, sai số thấp hơn công thức trộn có hiệu chỉnh 11,5% (9,6 đến 13,0), thấp hơn tỉ lệ nền 16,3%.
2. **Lợi thế đó không đứng vững khi đổi người đo.** Trọng tài độc lập: −3,7% so với hằng số (KTC chứa 0). Đổi mốc sang nhóm người viết khác (bản rút gọn): −2,4% và −2,8% so với hằng số, dù vẫn hơn công thức trộn 4,0%. Theo luật ghi trước, phải kết luận: **hệ thống chỉ đoán được hướng theo phép đo của chính nó; chưa chứng minh được là đoán được hướng thảo luận thật.**
3. **Phần còn lại là tín hiệu yếu**: thứ tự "cái nào dễ tăng hơn" tương quan 0,15 với trọng tài (0,04 đến 0,27), công thức trộn chỉ 0,01; phần chênh +0,13 có cả hai KTC trên 0. Có thật trên mẫu chấm, nhưng nhỏ: không đủ để tin từng lời "tăng", và chưa nói gì về độ đúng của Top-K.
4. **Chia thị phần tương lai** (khi biết tổng của tuần) được trọng tài thấy trên test nhưng chưa đạt trọn tiêu chuẩn (mục 2), và ở đợt đăng ký trước 30/11 thì hai bộ gán không thống nhất (mục 9).

Mọi số trên test là **mô tả**: test 2026 đã bị xem cho các giả thuyết khác trước đó (`07_disclosure.md`).

## 1. Hệ thống so với các đối thủ, theo nhãn của bộ gán chính (`s6b_v2_test.md`)

Mỗi thứ Hai, với mỗi narrative có ít nhất 3 tác giả trong 28 ngày qua, hệ thống cho xác suất thị phần **giảm rõ / chưa rõ / tăng rõ**. Mỗi ô là phần sai số giảm được trên test, theo nhãn của bộ gán chính (KTC 95%, bootstrap khối 8 tuần).

| Đối thủ | h = 28 | h = 14 | h = 7 |
|---|---|---|---|
| Tỉ lệ nền (luôn nói cùng một xác suất) | +16,3% (11,7 đến 21,0) | +11,1% (8,5 đến 14,3) | +9,1% (7,4 đến 10,9) |
| Giữ nguyên thị phần | +19,7% (16,2 đến 23,4) | +13,8% (11,7 đến 16,2) | +7,7% (6,5 đến 8,9) |
| **Trộn có hiệu chỉnh** (đối thủ mạnh, định trước) | **+11,5% (9,6 đến 13,0)** | +5,2% (3,5 đến 6,6) | +2,4% (1,6 đến 3,2) |
| Trộn + đặc trưng thời gian | +5,5% (4,0 đến 7,0) | +2,0% (1,1 đến 3,0) | +1,4% (0,7 đến 1,9) |
| *Ablation:* cùng mô hình, bỏ ngữ nghĩa | +2,9% (2,0 đến 4,0) | +1,0% (0,3 đến 1,8) | +0,4% (0,1 đến 0,7) |

- Dự báo **số người** (CRPS, h = 28): hơn trộn 7,8% (6,4 đến 9,3), hơn giữ nguyên 12,1% (8,1 đến 16,5).
- Lợi ích không dựa vào vài narrative: 75% narrative được lợi so với trộn; bỏ 5 narrative lợi nhất còn +10,1% (`s6b_robust.md`).
- Lợi ích giảm dần khi horizon ngắn lại. Trên train ở h = 7 hệ thống không hơn trộn (−0,3%).

## 2. Hướng đo được có thật không: trọng tài độc lập

Hai bộ gán nhãn gần như không đồng ý về hướng (κ 0,12 đến 0,15 ở `s6b_ruler.md`, đã sửa ở S8; 0,09 trên các hàng trọng tài chấm), nên S7 đo lại bằng hai cách. Luật và danh sách lô được commit trước khi chấm (`07_arbiter.md`, `s7_frozen_test.txt`).

**Cách 1: người đọc khác, cùng người viết.** Ba LLM (GPT-6.2, Opus 5.6, Gemini Neon) đọc 308 trong 854 lô, tức 12.314 bài, khoảng 36% số bài của mẫu 25% tác giả, ở 12 thời điểm; mù ngày và mù dự báo, mỗi lô tính theo một người đọc (1.880 bài có thêm người đọc thứ hai, chỉ dùng cho độ nhạy) (`s7_arbiter_test.md`).

| Câu hỏi ghi trước (test, h = 28) | Kết quả | KTC theo thời điểm | KTC theo narrative | Đạt? |
|---|---|---|---|---|
| Q1. Trọng tài khớp bộ chính hơn bộ hai? (Spearman 0,30 và 0,09) | +0,21 | 0,11 đến 0,35 | 0,04 đến 0,36 | Khớp bộ chính hơn |
| **Q2 (chính). Hệ thống hơn hằng số?** | **−3,7%** | −10,5 đến 3,4 | −9,9 đến 2,4 | **Không** |
| Q3. Hơn công thức trộn? | +1,4% | −2,7 đến 5,4 | −1,8 đến 4,8 | Không |
| Q4 (phụ). Thị phần tương lai, mọi narrative, so với giữ nguyên | +17,6% | 14,6 đến 20,4 | 10,6 đến 24,4 | Có |
| Q4 (phụ). Như trên, so với trộn | +3,2% | 2,3 đến 4,0 | **−0,3** đến 7,2 | Không (sát ngưỡng) |

- **Theo luật ghi trước, phép chấm không bị coi là quá thưa.** Trọng tài đếm được trung vị 7 người mỗi hàng. Ở cỡ đó, nếu hướng của bộ chính là thật, mô phỏng cho Q2 trung bình khoảng +15 đến +18% (`s7_power.md`). Mức kỳ vọng này giả định trọng tài nhiễu ngang bộ chính; nhiễu hơn thì sức thấp hơn. Ngưỡng 4 người được ghi sau khi thấy validation âm. Trên cùng 379 hàng, nhãn bộ chính cho +17,5%.
- **Trọng tài cũng nhiễu**: hai nửa tác giả của chính nó chỉ tương quan 0,05 về hướng. Vậy kết quả này là *không xác nhận được*, không phải *chứng minh hướng không đoán được*.
- **Q1 yếu hơn vẻ ngoài**: chỉ xét hàng bộ hai có ít nhất 3 người thì còn 0,26 và 0,21.
- **Validation cũng âm**: Q2 −13,0% (−18,0 đến −8,8); với riêng Opus 5.6 là −5,9% (theo thời điểm −11,4 đến −0,0; theo narrative −16,0 đến 3,3). Các độ nhạy định trước (bỏ GPT, Gemini một mình, n ≥ 10) đều không đạt.
- **Q4 ở narrative có từ 3 người**: hơn trộn 11,1% (cả hai KTC trên 0), nhưng **không thấy hơn giữ nguyên thị phần** (−0,1%; theo narrative −8,1 đến 11,0). Với bộ hai làm người chấm thì −5,3% (theo thời điểm −9,6 đến −0,7; theo narrative −11,7 đến 3,2). Ở nhóm này công thức trộn là đối thủ yếu.

**Cách 2: cùng bộ gán, người viết khác.** Bản rút gọn của hệ thống (không ngữ nghĩa, chỉ logistic) học và dự báo từ nửa tác giả A; hướng được đo với mốc của A hoặc của B (`s7_halves_test.md`, trung bình 8 lần chia; khoảng là nhỏ nhất đến lớn nhất).

| Mốc so sánh | Hướng, hơn hằng số | Hướng, hơn trộn | Tương quan |
|---|---|---|---|
| Nhóm A, số hệ thống đã thấy | +10,0% và +10,7% | +7,2% và +7,3% | 0,42 và 0,44 |
| Nhóm B, người viết khác | **−2,8% và −2,4%** | +4,0% và +4,0% | 0,13 và 0,15 |

Thị phần tương lai thì giữ được khi chấm bằng nhóm B: hơn trộn 8,1%, hơn giữ nguyên 28,4% (từ 3 người: 13,2% và 21,2%).

**Cách giải thích hợp lý nhất: hồi quy về trung bình.** "Tăng" hay "giảm" được tính so với số *vừa đếm*. Số đó tình cờ cao thì lần sau dễ "giảm". Hệ thống học được điều này, và nó đúng về mặt thống kê, nhưng điểm có được từ đó là nhờ sai số của phép đếm, không phải nhờ thấy trước dư luận. Đổi sang mốc không chung sai số thì phần hơn hằng số mất, phần hơn công thức trộn còn khoảng một nửa. Đây là suy luận phù hợp với cả hai phép đo, chưa phải chứng minh, và chưa tách được bao nhiêu phần. Còn hai khả năng khác: nhóm B có xu hướng riêng, hoặc xác suất học theo mốc A kém hiệu chỉnh khi chấm bằng mốc B.

"Hằng số" ở cả hai cách là tỉ lệ tính từ chính nhãn đem chấm (biết trước đáp án chung), nên khó thắng hơn tỉ lệ nền ở mục 1.

**Bài học cho người làm sau**: nhãn "tăng/giảm so với hiện tại" lấy từ cùng số đếm với đầu vào có thể thổi phồng kết quả. Nên chấm bằng mốc đo độc lập.

### Đã thử đặt lại câu hỏi về hướng (thăm dò, chỉ train và validation)
Đổi mốc từ "số vừa đếm" sang "mức bình thường của chính narrative" (trung bình mũ 32 tuần), chấm bằng nửa tác giả khác (`scripts/explore/s7_{targets_dump,targets,normal,young}.py`):
- Gộp mọi tuổi, hệ thống hơn hằng số 4,3% và hơn trộn 4,5% (Brier). **Nhưng gần hết là nhờ narrative mới**: từ 32 tuần tuổi chỉ còn +0,8% (KTC chứa 0).
- Dưới 12 tuần tuổi, việc narrative *tắt dần hay trụ lại* đoán được: hơn hằng số 18,3% (10,1 đến 28,4 theo narrative; 34 narrative). Phần lớn đến từ tuổi và cỡ; hệ thống chỉ hơn trộn 2,5% và không rõ hơn giữ nguyên.
- 12 đến 32 tuần tuổi thì kém hằng số 20,3%. Kết luận: không dùng câu hỏi này thay câu hỏi chính, không mở test.

## 3. Tin được khi nào (`s7_system.md`, test, h = 28, nhãn bộ gán chính)

| Nhóm | Hàng | So với trộn | So với tỉ lệ nền |
|---|---|---|---|
| Tuổi dưới 28 ngày | 251 | +21,8% (12,3 đến 29,3) | +36,7% (25,1 đến 45,9) |
| Tuổi 28–84 ngày | 268 | +20,9% (17,1 đến 24,8) | +13,1% (7,4 đến 19,1) |
| Tuổi từ 84 ngày | 1.405 | +7,4% (5,8 đến 9,0) | +12,1% (8,6 đến 15,7) |
| 3–4 tác giả gần đây | 461 | +15,7% (11,4 đến 18,8) | +20,2% (16,0 đến 24,8) |
| Từ 20 tác giả | 290 | +5,0% (−0,5 đến 13,0) | +15,0% (−0,8 đến 32,5) |

- **Lợi nhiều nhất với narrative mới và nhỏ.** Một phần là do công thức trộn yếu ở đó, không chỉ do hệ thống giỏi.
- **Nói "giảm" đáng tin hơn nói "tăng".** Khi cho xác suất từ 0,5: "giảm" đúng rõ 78% (122 lần, nó nêu trung bình 63%), "tăng" đúng rõ 53% (45 lần, nêu 57%). Từ 0,6: 93% (55 lần) và 67% (12 lần).
- **Nhưng đối thủ cũng làm được gần như vậy.** Trộn + đặc trưng ở ngưỡng 0,5 đúng 78% khi nói giảm (67 lần) và 65% khi nói tăng (31 lần). Điểm hơn của hệ thống là **dám nói nhiều lần hơn với cùng độ đúng khi giảm**, không phải nói đúng hơn. Cho hai bên nói cùng số lần thì chênh 3–4 điểm, KTC chứa 0 (`s6b_calls_v2.md`).
- **Theo trọng tài thì kém hơn**: ngưỡng 0,5, nói "giảm" đúng rõ 40% (20 lần), gấp 2,4 lần tỉ lệ nền 17%; theo bộ chính là 78%, gấp 3,2 lần nền 24%. Nói "tăng" đúng rõ 11% (9 lần), ngang tỉ lệ nền 10%. Số lần ít, nhưng không có dấu hiệu nào cho thấy lời "tăng" đáng tin.
- Khi nói rõ tăng hay giảm mà sai, phần lớn là "chưa rõ" chứ không ngược hẳn (0–3%).
- **Đầu vào thiếu làm giảm chất lượng từ từ**: với công thức trộn, giữ 75% tác giả thì sai số tăng 5–8%, giữ 50% tăng 18–20%, giữ 25% tăng 48–52% (`s7_review_thin.txt`, train và validation, h = 28).

## 4. Sai ở đâu

- **Số người**: khoảng 95% chứa 98,2% số hàng, tức hơi rộng. 1,6% số hàng vượt lên trên khoảng chiếm 8% tổng sai số; 0,2% rơi xuống dưới chiếm 3%. Sai số chủ yếu là **nhiều sai lệch nhỏ**, không phải vài cú bùng nổ.
- **Bùng nổ thật hay lỗi gán?** (phân tích trên mô hình V3 cũ, `s7_errors.md`) Trong 114 hàng bùng lên, nhãn thứ hai lệch cùng chiều ở 75%. Mức nền là 38% trên mọi hàng; so với nhóm cùng cỡ thì 43% (số tính rời của `leakage-auditor`, chưa có bảng, đừng trích vào báo cáo). Vậy phần lớn có bộ gán kia cùng thấy, khoảng một phần tư thì không.
- **Hồi sinh từ im lặng không đoán được**: khi 28 ngày qua không có tác giả nào, V3 không hơn trộn (−1,4%, KTC −6,4 đến 3,3).

## 5. Ba case (máy chọn theo luật ghi trước, `07_arbiter.md` §7)

| | Đúng | Báo động giả | Bỏ sót |
|---|---|---|---|
| Chọn từ | 59 hàng | 92 hàng | 52 hàng |
| Ngày dự báo | 27/04/2026 | 02/03/2026 | 02/02/2026 |
| Narrative | AI tăng năng suất cho việc không cần sáng tạo | Mã AI sinh ra không đáng tin, hay lỗi | Mã AI sinh ra làm tăng gánh nặng bảo trì |
| P(giảm / chưa rõ / tăng) | 3 / 26 / **72%** | 10 / 42 / **48%** | 28 / 67 / **5%** |
| Số người: trước → dự báo → thật | 29 → 49,4 → 52 | 64 → 78,1 → 51 | 5 → 3,7 → 10 |
| Theo tuần, 4 trước \| 4 sau | 6, 10, 6, 8 \| 4, 15, 18, 16 | 23, 12, 17, 15 \| 18, 16, 16, 9 | 3, 0, 2, 1 \| 2, 4, 0, 4 |

- Trọng tài (mẫu 25% tác giả) thấy: ca đúng 6 → 9 người, *chưa rõ*; báo động giả 10 → 3, giảm; bỏ sót 7 → 15, tăng.
- **Đúng**: bốn tuần trước không có xu hướng rõ, tuần đầu sau ngày dự báo còn giảm, rồi mới tăng gấp đôi. Đoán bằng cách kéo dài đường tuần gần nhất sẽ sai.
- **Báo động giả**: narrative lớn, đang ở mức cao; hệ thống đoán lên thêm nhưng nó hạ dần.
- **Bỏ sót**: từ 5 lên 10 người. Với số đếm nhỏ như vậy, chênh vài người đã đổi nhãn, nên một phần "bỏ sót" chỉ là may rủi khi đếm.

## 6. Ngữ nghĩa giúp gì (ablation)

| Việc | Kết quả | Nguồn |
|---|---|---|
| Đọc: tìm đúng bài cùng mệnh đề (S@1) | BM25 0,203; embedding 4B 0,373; LLM 0,623 | `s7_ladder.md` |
| Đoán hướng, h = 28: đủ so với bỏ ngữ nghĩa | train +2,5%; validation +2,9%; test +2,9%; nhãn thứ hai +1,2% (0,1 đến 2,3) | `s6b_v2_*.md`, `s6b_second.md` |
| Thị phần tương lai, chấm bằng trọng tài: đủ so với bỏ ngữ nghĩa | mọi narrative −0,3%; từ 3 người +1,1% (0,7 đến 1,5) | `s7_arbiter_test.md` |
| Đoán hướng, chấm bằng trọng tài | +0,8% (KTC chứa 0) | `s7_arbiter_test.md` |
| Đếm người (V3 cũ), phần thêm của ngữ nghĩa | train +6,6%; validation +0,9%; test −0,3% (H8, không đạt) | `s7_nested*.md` |
| Xếp hạng Top-5 (H1, xác nhận) | ΔAP −0,002: không đạt | `s6_test.md` |

**Ngữ nghĩa cần thiết để *biết* người ta đang nói gì; để *đoán* họ sắp nói gì thì nó thêm rất ít so với đếm theo thời gian.** Chưa loại được lợi thế sân nhà: đặc trưng ngữ nghĩa và nhãn chính cùng qua embedding Qwen.

## 7. Giới hạn

1. Nhãn do máy tạo: precision 0,76, giữ khoảng 49% cặp đúng (450 cặp, `s7_audit.md`). Nhãn hướng rất nhiễu vì số người mỗi narrative nhỏ, và lợi thế về hướng không được trọng tài xác nhận (mục 2).
2. Trọng tài đọc 308 trong 854 lô, đổi người đọc bốn lần vì hết hạn mức, và dùng chung bộ dò mệnh đề với bộ chính.
3. Test không sạch. Bằng chứng sạch duy nhất sẽ là dự báo đăng ký trước, chín từ 28/12/2026 (`09_forecast.md` §11).
4. Một nền tảng (Hacker News), một chủ đề, tiếng Anh; chỉ narrative đã có trong kho, chưa dự báo narrative chưa xuất hiện.
5. TabPFN có ở cả hệ thống lẫn đối thủ, nên không phải lợi thế riêng.
6. Nội dung các bài trích dẫn mới được kiểm mã và tên, chưa đọc toàn văn (việc của S9).

## 8. Soát phần làm lấn của S6

`leakage-auditor` soát đủ danh sách: không có rò rỉ. Hai lỗi đã sửa: đếm "bất ngờ" bằng Poisson nên dư (249 cú bùng thành 114), và `second_counts` thiếu lọc cửa sổ tương lai. Lợi ích của V3 so với giữ nguyên khi không biết tổng tuần sửa từ 22,9% thành 18,1%. `s7_main.md` nay chỉ là bảng phụ.

## 9. Dự báo đăng ký trước: đợt 30/11/2026

### Chấm chính thức (28/12/2026, đủ 28 ngày)

Bảng: `reports/registered/chinh_thuc_2026-11-30.md`. Trong ngoặc là số sơ bộ.

| Hệ thống so với | Bộ gán chính | Bộ gán hai |
|---|---|---|
| Mức thảo luận, mọi narrative (119): giữ nguyên | +18,9% (+20,4%) | +0,3% (+0,5%) |
| Mức thảo luận, mọi narrative: trộn | +10,6% (+11,7%) | −0,4% (−0,8%) |
| Mức thảo luận, n ≥ 3 (39): giữ nguyên | +11,6% (+12,6%) | −1,7% (−1,9%) |
| Mức thảo luận, n ≥ 3: trộn | +16,5% (+20,2%) | +5,3% (+4,7%) |
| Hướng (39 và 32 narrative): trộn | −0,3% (+3,6%) | +2,8% (+3,3%) |
| Hướng: tỉ lệ nền | −2,5% (+1,1%) | −5,8% (−2,0%) |

- **Mức thảo luận**: trên mọi narrative, vẫn chỉ bộ chính thấy lợi thế. Theo luật 26/12, "cùng dấu" xét trên gộp ba origin nên chưa kết luận được.
- **Hướng kém tỉ lệ nền theo cả hai bộ gán**, và theo bộ chính thì không còn hơn trộn. Hai ngày cuối đủ đổi dấu hai số, cho thấy một đợt khoảng 40 narrative nhiễu tới mức nào. κ giữa hai bộ là 0,20. Con số +2,8% của bộ hai không vững: đổi cách tính tỉ lệ mốc là đổi dấu (`07_disclosure.md`, S10).
- Một origin, không kiểm định. 21/28 ngày đã nằm trong kho lúc đăng ký.

### Chấm sơ bộ (26/12/2026, thiếu 2 ngày)

Bảng: `reports/registered/so_bo_2026-11-30.md`; luật ghi trước: `2026-12-26_preliminary_scoring.md`. Dữ liệu tới hết 25/12/2026 UTC (26/28 ngày). **Kết quả chính thức là lần chấm sau 07:00 ngày 28/12; báo cả hai lần.**

| Hệ thống so với | Bộ gán chính | Bộ gán hai |
|---|---|---|
| Mức thảo luận, mọi narrative (119): giữ nguyên | +20,4% | +0,5% |
| Mức thảo luận, mọi narrative: trộn | +11,7% | −0,8% |
| Mức thảo luận, n ≥ 3 (39): giữ nguyên | +12,6% | −1,9% |
| Mức thảo luận, n ≥ 3: trộn | +20,2% | +4,7% |
| Hướng (39 và 32 narrative): trộn | +3,6% | +3,3% |
| Hướng: tỉ lệ nền | +1,1% | −2,0% |

- **Bộ gán hai không xác nhận mức thảo luận**: gần 0 so với cả hai đối thủ. Theo luật, hai bộ báo cạnh nhau, không chọn.
- Hướng hầu như không hơn tỉ lệ nền; hai bộ gán đồng ý ở κ 0,08.
- Một origin, không kiểm định, không gọi là chứng minh. 21/26 ngày đã nằm trong kho lúc đăng ký (dự báo không dùng). Origin sạch nhất là 14/12, chín ngày 11/01/2027.
- Kiểm phép đo: bộ lọc chủ đề học lại trùng 97,0% quyết định khóa trên 4.000 bài (giữ 946 so với 921; ngưỡng ghi trước 95%); 14B, 32B, phi-4 chấm lại cặp cũ đều tương quan 1,0000.
