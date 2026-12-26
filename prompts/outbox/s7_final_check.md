Bạn là phản biện khó tính, độc lập. Dưới đây là LUẬT (ghi trước), BẢNG KẾT QUẢ, BẢNG Q5 và BẢN PHÂN TÍCH. Việc: (1) liệt kê mọi con số trong bản phân tích mục 0 và 2 không khớp bảng; (2) mọi câu kết luận mạnh hơn hoặc yếu hơn mức luật và số liệu cho phép; (3) lời giải thích hồi quy về trung bình có hợp lý không, còn cách giải thích nào khác. Trả lời tiếng Việt, tối đa 500 từ, xếp theo mức nghiêm trọng, trích đúng câu sai. Không dùng công cụ, không sửa tệp.

=== LUẬT
# 07 — Phân xử nhãn hướng bằng trọng tài đọc mở (S7)

Ghi 25/12/2026, trước khi trọng tài đọc bài validation hay test nào. Mục 1–5 không sửa sau khi có số; thay đổi ghi ở mục 6.

## 1. Vì sao cần, và mốc nhiễu
Hai bộ gán đồng ý về hướng ở κ 0,11 (`s6b_ruler.md`). Nhưng nhãn hướng tự nó rất nhiễu: chia ngẫu nhiên tác giả của **cùng bộ gán chính** làm hai nửa (validation), hai nửa chỉ đồng ý κ 0,06, tương quan log thay đổi thị phần 0,27. Vậy κ thấp chưa chứng minh hai bộ đo hai thứ khác nhau. Trọng tài phải đếm được nhiều người hơn, và mọi mức đồng ý phải đọc cạnh mốc nhiễu.

## 2. Trọng tài
- **Đọc mở**: mô hình đọc bài cùng *toàn bộ* câu mệnh đề của kho và ghi mọi câu tác giả khẳng định (`07_codebook_read.md`). Không qua embedding nào, nên không có lợi thế sân nhà. Hai người đọc: Claude Opus 5.6 và GPT-6.2 Astra, khác họ với Qwen, MiniLM, phi. **Trọng tài chính = cặp cả hai cùng nêu**; từng người riêng là độ nhạy.
- **Mù**: bài của mọi cửa sổ xáo lẫn trong từng lô; mệnh đề xáo thứ tự ở mỗi lô; không cho biết ngày, nhãn hay dự báo.
- **Mẫu**: các origin cách nhau 28 ngày để cửa sổ không chồng: test 12 origin 05/01 → 09/11/2026; validation 5 origin 21/07 → 10/11/2025 (để thử mã và quy trình). Chọn 25% **tác giả** bằng hàm băm, cùng một tập cho mọi cửa sổ; đọc mọi bài có nêu mệnh đề của họ. Vẫn dùng chung bộ dò mệnh đề và câu mệnh đề với bộ gán chính.
- **Thử trên train** (479 bài): giữ 54% (Opus) và 65% (GPT) cặp đúng của mẫu nghiệm thu S4; cặp cả hai cùng nêu được chấm mù là đúng 40/40, chỉ Opus 24/40, chỉ GPT 27/40. Trên 240 bài ngẫu nhiên: cả hai cùng nêu 0,8 cặp mỗi bài, bộ gán chính 0,08. Haiku 5.5 và Gemini Neon bị loại vì chỉ giữ 17% và 2% cặp đúng.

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

## 6. Thay đổi và đính chính sau khi khóa
1. **Đính chính lý do loại Gemini** (25/12/2026, trước khi có bảng validation hay test nào). Mục 2 ghi Gemini Neon chỉ giữ 2% cặp đúng; con số đó tính khi Gemini mới xong 1/12 lô. Đủ 12 lô: giữ 39% cặp đúng, F1 với Opus 0,57, với GPT 0,54, tức là đọc được. Vẫn không dùng vì sót nhiều hơn Opus (54%) và GPT (65%) và chậm hơn khoảng bốn lần. Luật ở mục 3–5 không đổi.
2. **Đính chính mốc nhiễu ở mục 1**: κ 0,06 và tương quan 0,27 được đo trên mọi origin của tệp validation, tức gộp cả train. Chỉ validation: κ 0,05, Spearman 0,19 (`s7_noise.md`). Kết luận không đổi.
3. **Đổi người đọc vì hết hạn mức** (26/12/2026; lúc đổi chưa có bảng, nhãn hay tương quan nào của trọng tài trên validation hay test, chỉ biết số cặp trung bình mỗi bài). GPT-6.2 đọc được khoảng 50 lô mỗi 5 giờ, Opus khoảng 156, trong khi cần 1.058. **Trọng tài chính nay là Gemini Neon (medium) đọc một mình**, trên cùng các lô. Lý do chọn nó: trong mẫu chấm mù của mục 2, cả 34 cặp nó nêu đều đúng; trên 240 bài ngẫu nhiên không cặp nào của nó nằm ngoài những cặp Opus hoặc GPT nêu; 0,63 cặp mỗi bài. (Mẫu chấm rút từ cặp của Opus và GPT, nên 34/34 có thể hơi lạc quan.) Cặp Opus **và** Gemini cùng nêu, trên các lô Opus đọc được, là độ nhạy thay cho "từng người đọc riêng"; mốc "giữa hai người đọc" tính trên các lô chung. Nếu Gemini cũng hết hạn mức thì dùng các lô đã đọc: thứ tự bài trong lô đã xáo ngẫu nhiên nên phần đã đọc vẫn là mẫu ngẫu nhiên, trải đều mọi cửa sổ. Câu hỏi, tiêu chuẩn và cách đọc ở mục 3–5 giữ nguyên.
4. **Người đọc cuối cùng: Claude Opus 5.5 (mức low, qua Antigravity)** (26/12/2026 01:10; vẫn chưa có bảng, nhãn hay tương quan nào của trọng tài trên validation hay test). Gemini hết hạn mức sau 39 lô validation và 55 lô test, tức chưa tới 1 người mỗi mệnh đề mỗi cửa sổ, không đủ để chấm. Opus 5.5 có hạn mức riêng. Thử trên cùng 12 lô train: giữ 43% cặp đúng, 0,78 cặp mỗi bài; 41 cặp của nó có trong mẫu chấm mù thì 95% đúng (trọng số theo tầng); 14% cặp của nó không được Opus 5.6 hay GPT nêu. Vai trò như mục 3 ghi cho Gemini; **Gemini và Opus 5.5 cùng nêu**, trên bài cả hai đã đọc, là độ nhạy. Các lần đổi người đọc đều do hạn mức, nhưng phải khai là đã đổi hai lần.
   - *Luật dừng*: đọc test tới hết 854 lô hoặc tới 09:00 ngày 26/12, tùy cái nào đến trước, rồi chấm một lần bằng mọi lô đã có. Không nhìn bảng test trước lúc đó. Validation chỉ để thử mã.
5. **Người đọc chính quay lại Gemini 4 Neon như mục 3** (26/12/2026, sau 01:10). Opus 5.5 hết hạn mức sau 11 lô test, 72 giờ nữa mới mở. Gemini đọc tiếp qua Antigravity khi hạn mức mở lại và qua Google AI Studio trên web (cùng model nếu trang có; khác model hay mức suy nghĩ thì ghi thành người đọc riêng, không trộn vào). **Khác các lần đổi trước, lần này đã thấy một bảng validation**: lúc thử mã báo cáo, Opus 5.6 (108/204 lô) được cho đóng vai trọng tài chính, và Q2 trên validation là -5,9% (KTC theo origin -11,4 đến -0,0; theo narrative -16,0 đến +3,3), tức bất lợi cho hệ thống. Chưa thấy bảng, nhãn hay tương quan nào trên **test**. Lần đổi này do hạn mức, không do kết quả đó; bảng validation với Opus 5.6 vẫn phải báo trong bài. Luật dừng ở mục 4 giữ nguyên, thay Opus 5.5 bằng Gemini. Độ nhạy "cùng nêu" là Gemini và Opus 5.6.
6. **Đã lỡ thấy một phần kết quả test** (26/12/2026 01:22). `s7_system.py` (mục 7) được chạy thử khi trọng tài mới đọc 55/854 lô, và bảng của nó có dòng chấm bằng trọng tài: 31 lần hệ thống nói tăng hay giảm với p ≥ 0,3, trọng tài thấy đúng rõ 4 lần (nói tăng: 0/7). Số quá ít để kết luận nhưng là nhìn trước hạn ở mục 4. Từ đây không đổi gì trong luật, người đọc hay cách chấm; script đó không chạy lại cho tới lúc chấm.
7. **Sức phát hiện và cách đọc khi Q2 trượt** (26/12/2026 01:58, trước khi chấm test; sau khi GPT-6.2 soát mã, `docs/external/s7_review_code_codex.md`). Người soát chỉ ra rằng câu ở mục 5 "Q2 không đạt: hệ thống chỉ đoán được phép đo của chính nó" quá mạnh nếu phép chấm quá nhiễu. `s7_power.md` đo điều đó mà không dùng nhãn trọng tài: lấy nhãn bộ chính làm sự thật, giữ một phần tác giả, chấm lại. Trên test, Q2 đạt 100% / 95% / 25% số lần khi giữ 75% / 50% / 25% tác giả (n trung vị 6 / 4 / 2). Trên validation (5 origin): 60% / 10% / 2%.
   - Q1–Q3, cách tính và điều kiện "Đạt" **không đổi**. Cách đọc khi Q2 trượt, theo n trung vị của trọng tài trên các hàng hệ thống nói: **từ 4 trở lên**, giữ nguyên câu ở mục 5; **dưới 4**, viết "phép chấm không đủ sức, chưa phân định". Thay đổi này nới cho hệ thống và được ghi sau khi đã thấy validation âm (mục 5), nên phải khai.
   - Mức n này chỉ đúng nếu nhãn trọng tài nhiễu như nhãn bộ chính cùng cỡ; nhiễu hơn thì sức thấp hơn. Vì vậy báo kèm mức giảm quan sát được bên cạnh mức kỳ vọng ở cùng n.
   - Lô được chấm: mọi lô Gemini có lúc dừng; ghi danh sách vào `data/interim/s7/frozen_test.json`, hai báo cáo dùng chung danh sách này. Báo thêm: tỉ lệ bài đã đọc theo từng cửa sổ; Q1 chỉ trên narrative đã sống ở T−28 ngày; bootstrap khối hai origin kề nhau.
8. **Trọng tài gộp nhiều người đọc, chia theo lô** (26/12/2026 02:06, trước khi chấm test). AI Studio hết lượt Neon trong ngày sau 25 lô (cùng mức nêu với đường Antigravity: 0,61 và 0,62 cặp mỗi bài). Gemini web không dùng: lô đọc thử chỉ khớp 0,34 với chính Gemini qua Antigravity. Riêng Gemini tới giờ dừng chỉ có khoảng 180 lô, phép chấm gần như mù (mục 7).
   - *Lý do được gộp*: bài đã xáo ngẫu nhiên trước khi chia lô, nên người đọc nào đọc lô nào không liên quan tới thời gian hay narrative. Khác nhau về độ kỹ giữa người đọc thêm nhiễu vào n và c như nhau, không tạo hướng tăng hay giảm.
   - *Người đọc được nhận*: chỉ người đã qua mẫu thử train. Độ đúng (trọng số theo tầng) và phần cặp đúng giữ được: GPT-6.2 0,82 và 0,65; Opus 5.6 0,90 và 0,54; Opus 5.5 0,95 và 0,43; Gemini Neon 0,95 và 0,39.
   - *Mỗi lô dùng đúng một người đọc*; lô có nhiều người đọc thì lấy theo F1 trên train: GPT-6.2, Opus 5.6, Opus 5.5, Gemini Neon. Lô mới chỉ giao khi chưa ai đọc.
   - **Trọng tài chính = bản gộp này.** Độ nhạy: Gemini một mình; Gemini và Opus 5.6 cùng nêu trên bài chung. Q1–Q3, điều kiện "Đạt", giờ dừng 09:00 và cách đọc theo n trung vị ở mục 7 giữ nguyên. Đây là lần đổi người đọc thứ tư, vẫn do hạn mức, và là lần thứ hai sau khi thấy validation âm.
9. **Q4, thêm trước khi chấm test: dự báo *mức* có đúng theo trọng tài không?** (26/12/2026 02:13). Lý do: `s7_halves_val.md` (validation, chỉ bộ chính) cho thấy khi mốc n lấy từ nửa tác giả độc lập, lợi thế về hướng đổi từ +6,4% thành −4,7%, còn dự báo số tác giả tương lai giữ nguyên lợi thế (+11,6% so với trộn). Hướng so với số vừa đo thưởng cho việc đoán nhiễu của chính số đó; số tác giả tương lai thì không.
   - *Cách chấm*: mọi narrative còn sống ở 12 origin; dự báo m đã lưu (bản 2) của mỗi mô hình, mỗi origin quy về tổng số tác giả tương lai theo trọng tài; độ lệch Poisson với c của trọng tài. So đủ với giữ nguyên và với trộn. **Đạt** khi giảm dương và cả hai KTC (theo origin, theo narrative) trên 0. Báo kèm: chỉ hàng n ≥ 3 của bộ chính; bộ hai làm người chấm; bỏ ngữ nghĩa.
   - Q4 là câu hỏi **phụ, nghĩ ra sau** khi validation về hướng âm; Q2 vẫn là câu hỏi chính và phải báo trước Q4. Kết quả thử mã trên validation được phép xem trước.
10. **Đính chính về Gemini web, và điều kiện để dùng lại** (26/12/2026 02:32, trước khi chấm test). Mục 8 loại Gemini web vì chỉ khớp 0,34. Nguyên nhân là trang chạy chế độ "Tự động": ở trò chuyện tạm thời, trang tự bỏ lựa chọn Neon ngay khi gửi. Ở trò chuyện thường, chế độ "Neon, Trung bình" (cùng mức `medium` của Antigravity) được giữ.
   - *Cách đọc*: cùng prompt, cùng danh sách mệnh đề, mỗi lô 40 bài chia bốn phần 10 bài; kiểm chế độ trước và sau mỗi lượt, sai thì bỏ lượt.
   - *Điều kiện nhận*, ghi khi mới thấy 1 trong 12 phần (khớp 10/10 bài): trên 3 lô test Antigravity đã đọc (0052–0054, chỉ so cặp bài–mệnh đề, không xem hướng), F1 ≥ 0,60 và số cặp mỗi bài lệch không quá 25%. Đạt thì lô mới tính là của người đọc Gemini Neon trong bản gộp ở mục 8; trượt thì không dùng.
   - *Kết quả* (02:43): 120 bài, web nêu 89 cặp, Antigravity 75, chung 70; F1 0,85, số cặp lệch +19%. **Đạt**, được dùng.
11. **Sửa cách đọc sau khi `leakage-auditor` soát mã** (26/12/2026 07:11, trước khi khóa lô và chấm test). Không lỗi mã nào làm sai Q2, Q3; lô ngẫu nhiên theo ngày đăng (Kruskal p = 0,56).
   - **Q2 đạt không đủ để nói "hướng thật".** Trọng tài đọc lại bài của *chính các tác giả* đã nằm trong đầu vào, nên n của nó chung nhiễu chọn mẫu với đầu vào. Câu ở mục 5 thu lại thành: "hướng vẫn thấy khi người khác đọc lại cùng người viết; chưa chứng minh trên người viết khác".
   - **Q5, thêm trước khi chấm: hướng có còn khi mốc đo là người viết khác không?** `s7_halves.py test`: nhãn bộ chính, mô hình chỉ thấy nửa tác giả A, mốc n lấy từ nửa B. Còn nếu hơn hằng số trung bình dương ở cả hai ô "mốc B"; mất nếu âm. Trên validation: −5,7% và −4,7%, trong khi mốc A cho +6,4% và +7,1%. Chỉ là mô tả (khoảng là của các lần chia, không phải KTC).
   - **Q4 gọi đúng tên**: chia *tổng đã biết* của tuần cho các narrative (thị phần), không phải dự báo số người tuyệt đối. Nó được chọn sau khi thấy còn lợi thế trên validation. So sánh chính là với *trộn*, vì "giữ nguyên" yếu ở narrative nhỏ.
   - **n của trọng tài dễ cao hơn bộ chính** (nhiều cặp mỗi bài; GPT-6.2 góp khoảng nửa số cặp và có độ đúng thấp nhất, 0,82), nên ngưỡng n ≥ 4 ở mục 7 dễ đạt hơn lúc hiệu chỉnh. Thêm độ nhạy "bỏ GPT-6.2".
   - Q1 trong mã từng lọc thêm bộ hai n ≥ 3, luật không có: bỏ lọc, số có lọc báo kèm. "Hai người đọc cùng nêu" chỉ có 47 lô, báo nhưng không diễn giải.
   - Lúc khóa, danh sách lô và mã băm ghi vào `reports/tables/s7_frozen_test.txt` rồi commit trước khi chấm.

## 7. Phân tích lỗi của hệ thống S6b (ghi trước khi chạy, 25/12/2026)
Test, h = 28, α = 0,2, dự báo bản 2 đã lưu, nhãn bộ chính trừ khi ghi khác. Tổng test và nhóm V3 đã xem, nên chỉ mô tả.
- **Ở đâu**: giảm RPS so với trộn và so với tỉ lệ nền theo tuổi narrative (dưới 28 ngày, 28–84, từ 84) và theo n (3–4, 5–9, 10–19, từ 20). KTC khối 8.
- **Tin được khi nào**: hệ thống chỉ nói khi max(p tăng, p giảm) ≥ τ, τ = 0,3; 0,4; 0,5; 0,6. Báo số lần nói, tỉ lệ đúng rõ, tỉ lệ ngược hẳn, xác suất trung bình nó nêu; cạnh *trộn + đặc trưng*. Chấm cả bằng trọng tài trên các origin trọng tài có đọc.
- **Bất ngờ**: số người thật ngoài khoảng 95% của chính phân phối dự báo (nhị thức âm, r đã lưu); phần của chúng trong tổng CRPS.
- **Ba case, máy chọn**, chỉ trong 12 origin của trọng tài để có đủ ba phép đo, n ≥ 5: *đúng*: nhãn tăng, p tăng cao nhất; *báo động giả*: nhãn giảm, p tăng cao nhất; *bỏ sót*: nhãn tăng, p tăng thấp nhất. Trùng narrative thì lấy hàng kế.
=== BẢNG KẾT QUẢ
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

| Đối chiếu: cùng hàng, nhãn bộ chính (379 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | +17.5% | +13.0% đến +22.1% | +12.8% đến +22.4% |
| RPS, sửa tần suất: đủ so với trộn | +11.2% | +8.6% đến +13.7% | +7.7% đến +14.6% |
| RPS, sửa tần suất: trộn so với hằng số | +7.1% | +3.0% đến +11.3% | +3.0% đến +11.0% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +6.2% | +4.3% đến +8.0% | +3.7% đến +8.9% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +3.3% | +1.5% đến +4.9% | +0.9% đến +5.9% |
| RPS, để nguyên: đủ so với hằng số | +17.5% | +13.0% đến +22.1% | +12.8% đến +22.4% |
| RPS, để nguyên: đủ so với trộn | +11.2% | +8.6% đến +13.7% | +7.7% đến +14.6% |
| RPS, để nguyên: trộn so với hằng số | +7.1% | +3.0% đến +11.3% | +3.0% đến +11.0% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +6.2% | +4.3% đến +8.0% | +3.7% đến +8.9% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +3.3% | +1.5% đến +4.9% | +0.9% đến +5.9% |
| Spearman dự báo–Δ: đủ | 0.54 | 0.47 đến 0.61 | 0.46 đến 0.61 |
| Spearman dự báo–Δ: trộn | 0.33 | 0.24 đến 0.41 | 0.24 đến 0.42 |
| Spearman: đủ trừ trộn | +0.21 | +0.17 đến +0.25 | +0.15 đến +0.28 |
| AUC tăng | đủ 0.75; trộn 0.64 | | |
| AUC giảm | đủ 0.79; trộn 0.69 | | |

| Độ nhạy: n trọng tài ≥ 10 (182 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -0.2% | -7.8% đến +7.6% | -9.8% đến +8.6% |
| RPS, sửa tần suất: đủ so với trộn | +4.2% | -2.4% đến +9.8% | -0.9% đến +9.3% |
| RPS, sửa tần suất: trộn so với hằng số | -4.5% | -9.2% đến +1.0% | -12.9% đến +2.7% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +2.0% | -2.1% đến +5.5% | -1.2% đến +5.4% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +1.6% | -1.5% đến +4.3% | -1.2% đến +4.9% |
| RPS, để nguyên: đủ so với hằng số | -5.5% | -14.8% đến +2.4% | -19.3% đến +5.6% |
| RPS, để nguyên: đủ so với trộn | +3.6% | -4.3% đến +10.2% | -2.1% đến +9.4% |
| RPS, để nguyên: trộn so với hằng số | -9.4% | -14.2% đến -4.3% | -21.4% đến +0.1% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.7% | -3.5% đến +6.5% | -1.8% đến +5.4% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +1.2% | -2.9% đến +4.7% | -1.9% đến +4.5% |
| Spearman dự báo–Δ: đủ | 0.22 | 0.09 đến 0.34 | 0.07 đến 0.37 |
| Spearman dự báo–Δ: trộn | 0.05 | -0.06 đến 0.16 | -0.08 đến 0.18 |
| Spearman: đủ trừ trộn | +0.17 | +0.03 đến +0.30 | +0.06 đến +0.27 |
| AUC tăng | đủ 0.61; trộn 0.46 | | |
| AUC giảm | đủ 0.64; trộn 0.59 | | |

| Độ nhạy: bỏ GPT-6.2 (288 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -2.0% | -10.1% đến +6.0% | -10.1% đến +5.3% |
| RPS, sửa tần suất: đủ so với trộn | +2.7% | -1.6% đến +8.1% | -2.0% đến +7.3% |
| RPS, sửa tần suất: trộn so với hằng số | -4.9% | -11.0% đến -0.3% | -10.4% đến -0.4% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +1.1% | -1.6% đến +4.0% | -2.2% đến +4.0% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +0.8% | -1.2% đến +3.1% | -2.0% đến +3.2% |
| RPS, để nguyên: đủ so với hằng số | -19.0% | -35.9% đến -5.6% | -38.1% đến -4.9% |
| RPS, để nguyên: đủ so với trộn | +2.4% | -2.7% đến +7.8% | -3.3% đến +7.9% |
| RPS, để nguyên: trộn so với hằng số | -21.9% | -37.9% đến -10.2% | -39.0% đến -9.4% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.2% | -2.2% đến +4.5% | -2.4% đến +4.7% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +0.6% | -2.0% đến +2.8% | -2.3% đến +3.3% |
| Spearman dự báo–Δ: đủ | 0.12 | -0.01 đến 0.23 | 0.01 đến 0.23 |
| Spearman dự báo–Δ: trộn | 0.00 | -0.13 đến 0.13 | -0.11 đến 0.11 |
| Spearman: đủ trừ trộn | +0.12 | +0.04 đến +0.19 | +0.05 đến +0.19 |
| AUC tăng | đủ 0.53; trộn 0.44 | | |
| AUC giảm | đủ 0.56; trộn 0.50 | | |

| Độ nhạy: Gemini một mình (267 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -1.5% | -10.5% đến +7.7% | -9.2% đến +6.1% |
| RPS, sửa tần suất: đủ so với trộn | +1.4% | -5.0% đến +8.6% | -3.6% đến +6.1% |
| RPS, sửa tần suất: trộn so với hằng số | -2.9% | -6.4% đến +0.4% | -8.3% đến +2.1% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -0.2% | -4.1% đến +3.9% | -3.7% đến +3.0% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -0.2% | -3.0% đến +2.6% | -3.2% đến +2.6% |
| RPS, để nguyên: đủ so với hằng số | -19.5% | -35.8% đến -6.1% | -36.4% đến -6.5% |
| RPS, để nguyên: đủ so với trộn | -0.6% | -9.4% đến +8.1% | -6.7% đến +4.8% |
| RPS, để nguyên: trộn so với hằng số | -18.7% | -29.3% đến -10.1% | -33.8% đến -7.2% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | -0.6% | -5.9% đến +4.7% | -5.0% đến +3.1% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -0.9% | -4.2% đến +2.0% | -4.4% đến +2.1% |
| Spearman dự báo–Δ: đủ | 0.16 | 0.04 đến 0.26 | 0.05 đến 0.29 |
| Spearman dự báo–Δ: trộn | 0.04 | -0.07 đến 0.14 | -0.08 đến 0.16 |
| Spearman: đủ trừ trộn | +0.12 | +0.04 đến +0.21 | +0.05 đến +0.21 |
| AUC tăng | đủ 0.49; trộn 0.41 | | |
| AUC giảm | đủ 0.58; trộn 0.55 | | |

| Độ nhạy: Gemini và Opus 5.6 cùng nêu (36 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -24.4% | -106.9% đến -8.5% | -116.6% đến -6.5% |
| RPS, sửa tần suất: đủ so với trộn | -17.4% | -88.6% đến -3.7% | -149.3% đến -3.1% |
| RPS, sửa tần suất: trộn so với hằng số | -6.0% | -15.5% đến +3.6% | -15.5% đến +6.7% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -6.4% | -22.4% đến -1.5% | -25.2% đến -1.1% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +9.7% | -0.4% đến +32.0% | -0.6% đến +39.2% |
| RPS, để nguyên: đủ so với hằng số | -188.6% | -742.1% đến -69.6% | -2227.4% đến -55.5% |
| RPS, để nguyên: đủ so với trộn | -16.9% | -43.3% đến +1.8% | -50.6% đến +8.9% |
| RPS, để nguyên: trộn so với hằng số | -146.8% | -573.7% đến -51.7% | -2072.5% đến -26.7% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | -4.5% | -15.2% đến +4.4% | -17.3% đến +9.1% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +4.9% | +0.9% đến +8.8% | -1.9% đến +11.5% |
| Spearman dự báo–Δ: đủ | -0.14 | -0.39 đến 0.20 | -0.49 đến 0.25 |
| Spearman dự báo–Δ: trộn | -0.15 | -0.46 đến 0.28 | -0.44 đến 0.26 |
| Spearman: đủ trừ trộn | +0.01 | -0.26 đến +0.28 | -0.32 đến +0.21 |
| AUC giảm | đủ 0.26; trộn 0.51 | | |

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
2. **Lợi thế đó không đứng vững khi đổi người đo.** Trọng tài độc lập: −3,7% so với hằng số (KTC chứa 0). Đổi mốc sang nhóm người viết khác: −2,4% và −2,8%. Theo luật ghi trước, phải kết luận: **hệ thống chỉ đoán được hướng theo phép đo của chính nó; chưa chứng minh được là đoán được hướng thảo luận thật.**
3. **Phần còn lại là tín hiệu yếu**: thứ tự "cái nào dễ tăng hơn" tương quan 0,15 với trọng tài (0,04 đến 0,27), công thức trộn chỉ 0,01. Đủ để xếp hạng tham khảo, không đủ để tin từng lời "tăng".
4. **Chia thị phần tương lai** (khi biết tổng của tuần) bền hơn hướng nhưng cũng chưa đạt trọn tiêu chuẩn ở trọng tài (mục 2).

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

Hai bộ gán nhãn gần như không đồng ý về hướng (κ 0,11), nên S7 đo lại bằng hai cách. Luật và danh sách lô được commit trước khi chấm (`07_arbiter.md`, `s7_frozen_test.txt`).

**Cách 1: người đọc khác, cùng người viết.** Bốn LLM đọc 12.314 bài của một mẫu 25% tác giả ở 12 thời điểm, mù ngày và mù dự báo, mỗi lô một người đọc (`s7_arbiter_test.md`).

| Câu hỏi ghi trước (test, h = 28) | Kết quả | KTC theo thời điểm | KTC theo narrative | Đạt? |
|---|---|---|---|---|
| Q1. Trọng tài khớp bộ chính hơn bộ hai? (Spearman 0,30 và 0,09) | +0,21 | 0,11 đến 0,35 | 0,04 đến 0,36 | Khớp bộ chính hơn |
| **Q2 (chính). Hệ thống hơn hằng số?** | **−3,7%** | −10,5 đến 3,4 | −9,9 đến 2,4 | **Không** |
| Q3. Hơn công thức trộn? | +1,4% | −2,7 đến 5,4 | −1,8 đến 4,8 | Không |
| Q4 (phụ). Thị phần tương lai, mọi narrative, so với giữ nguyên | +17,6% | 14,6 đến 20,4 | 10,6 đến 24,4 | Có |
| Q4 (phụ). Như trên, so với trộn | +3,2% | 2,3 đến 4,0 | **−0,3** đến 7,2 | Không (sát ngưỡng) |

- **Không phải vì phép chấm quá thưa.** Trọng tài đếm được trung vị 7 người mỗi hàng. Ở cỡ đó, nếu hướng của bộ chính là thật, Q2 phải ra khoảng +15 đến +18% (`s7_power.md`). Trên cùng 379 hàng, nhãn bộ chính cho +17,5%.
- **Nhưng trọng tài cũng nhiễu**: hai nửa tác giả của chính nó chỉ tương quan 0,05 về hướng. Vậy kết quả này là *không xác nhận được*, không phải *chứng minh hướng không đoán được*.
- **Q1 yếu hơn vẻ ngoài**: chỉ xét hàng bộ hai có ít nhất 3 người thì còn 0,26 và 0,21.
- **Validation cũng âm**: Q2 −13,0% (−18,0 đến −8,8). Các độ nhạy định trước (bỏ GPT, Gemini một mình, n ≥ 10) đều không đạt.
- **Q4 ở narrative có từ 3 người**: hơn trộn 11,1% (cả hai KTC trên 0), nhưng **ngang với giữ nguyên thị phần** (−0,1%). Với bộ hai làm người chấm thì kém giữ nguyên 5,3%. Ở nhóm này công thức trộn là đối thủ yếu.

**Cách 2: cùng bộ gán, người viết khác.** Bản rút gọn của hệ thống (không ngữ nghĩa, chỉ logistic) học và dự báo từ nửa tác giả A; hướng được đo với mốc của A hoặc của B (`s7_halves_test.md`, trung bình 8 lần chia; khoảng là nhỏ nhất đến lớn nhất).

| Mốc so sánh | Hướng, hơn hằng số | Hướng, hơn trộn | Tương quan |
|---|---|---|---|
| Nhóm A, số hệ thống đã thấy | +10,0% và +10,7% | +7,2% và +7,3% | 0,42 và 0,44 |
| Nhóm B, người viết khác | **−2,8% và −2,4%** | +4,0% và +4,0% | 0,13 và 0,15 |

Thị phần tương lai thì giữ được khi chấm bằng nhóm B: hơn trộn 8,1%, hơn giữ nguyên 28,4% (từ 3 người: 13,2% và 21,2%).

**Cách giải thích hợp lý nhất: hồi quy về trung bình.** "Tăng" hay "giảm" được tính so với số *vừa đếm*. Số đó tình cờ cao thì lần sau dễ "giảm". Hệ thống học được điều này, và nó đúng về mặt thống kê, nhưng là đoán sai số của phép đếm chứ không phải đoán dư luận. Đổi sang mốc không chung sai số thì phần lợi mất. Đây là suy luận phù hợp với cả hai phép đo, chưa phải chứng minh nhân quả.

"Hằng số" ở cả hai cách là tỉ lệ tính từ chính nhãn đem chấm (ở cách 1 lấy từ các thời điểm khác), nên khó thắng hơn tỉ lệ nền ở mục 1.

**Bài học cho người làm sau**: nhãn "tăng/giảm so với hiện tại" lấy từ cùng số đếm với đầu vào sẽ thổi phồng kết quả. Nên chấm bằng mốc đo độc lập.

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
- **Theo trọng tài thì kém hẳn**: ngưỡng 0,5, nói "giảm" đúng rõ 40% (20 lần; giảm chiếm 17% số hàng), nói "tăng" đúng rõ 11% (9 lần; tăng chiếm 10%). Số lần ít, nhưng không có dấu hiệu nào cho thấy lời "tăng" đáng tin.
- Khi nói rõ tăng hay giảm mà sai, phần lớn là "chưa rõ" chứ không ngược hẳn (0–3%).
- **Đầu vào thiếu làm giảm chất lượng từ từ**: với công thức trộn, giữ 75% tác giả thì sai số tăng 5–8%, giữ 50% tăng 18–20%, giữ 25% tăng 48–52% (`s7_review_thin.txt`, train và validation, h = 28).

## 4. Sai ở đâu

- **Số người**: khoảng 95% chứa 98,2% số hàng, tức hơi rộng. 1,6% số hàng vượt lên trên khoảng chiếm 8% tổng sai số; 0,2% rơi xuống dưới chiếm 3%. Sai số chủ yếu là **nhiều sai lệch nhỏ**, không phải vài cú bùng nổ.
- **Bùng nổ thật hay lỗi gán?** (phân tích trên mô hình V3 cũ, `s7_errors.md`) Trong 114 hàng bùng lên, nhãn thứ hai lệch cùng chiều ở 75%. Mức nền là 38% trên mọi hàng; so với nhóm cùng cỡ thì 43% (`leakage-auditor` tính). Vậy phần lớn có bộ gán kia cùng thấy, khoảng một phần tư thì không.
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
| Đoán hướng, h = 28: đủ so với bỏ ngữ nghĩa | train +2,5%; validation +2,9%; test +2,9%; nhãn thứ hai +0,9% (KTC chạm 0) | `s6b_v2_*.md`, `s6b_second.md` |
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
