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
7. **Sức phát hiện và cách đọc khi Q2 trượt** (26/12/2026 02:00, trước khi chấm test; sau khi GPT-6.2 soát mã, `docs/external/s7_review_code_codex.md`). Người soát chỉ ra rằng câu ở mục 5 "Q2 không đạt: hệ thống chỉ đoán được phép đo của chính nó" quá mạnh nếu phép chấm quá nhiễu. `s7_power.md` đo điều đó mà không dùng nhãn trọng tài: lấy nhãn bộ chính làm sự thật, giữ một phần tác giả, chấm lại. Trên test, Q2 đạt 100% / 95% / 25% số lần khi giữ 75% / 50% / 25% tác giả (n trung vị 6 / 4 / 2). Trên validation (5 origin): 60% / 10% / 2%.
   - Q1–Q3, cách tính và điều kiện "Đạt" **không đổi**. Cách đọc khi Q2 trượt, theo n trung vị của trọng tài trên các hàng hệ thống nói: **từ 4 trở lên**, giữ nguyên câu ở mục 5; **dưới 4**, viết "phép chấm không đủ sức, chưa phân định". Thay đổi này nới cho hệ thống và được ghi sau khi đã thấy validation âm (mục 5), nên phải khai.
   - Mức n này chỉ đúng nếu nhãn trọng tài nhiễu như nhãn bộ chính cùng cỡ; nhiễu hơn thì sức thấp hơn. Vì vậy báo kèm mức giảm quan sát được bên cạnh mức kỳ vọng ở cùng n.
   - Lô được chấm: mọi lô Gemini có lúc dừng; ghi danh sách vào `data/interim/s7/frozen_test.json`, hai báo cáo dùng chung danh sách này. Báo thêm: tỉ lệ bài đã đọc theo từng cửa sổ; Q1 chỉ trên narrative đã sống ở T−28 ngày; bootstrap khối hai origin kề nhau.

## 7. Phân tích lỗi của hệ thống S6b (ghi trước khi chạy, 25/12/2026)
Test, h = 28, α = 0,2, dự báo bản 2 đã lưu, nhãn bộ chính trừ khi ghi khác. Tổng test và nhóm V3 đã xem, nên chỉ mô tả.
- **Ở đâu**: giảm RPS so với trộn và so với tỉ lệ nền theo tuổi narrative (dưới 28 ngày, 28–84, từ 84) và theo n (3–4, 5–9, 10–19, từ 20). KTC khối 8.
- **Tin được khi nào**: hệ thống chỉ nói khi max(p tăng, p giảm) ≥ τ, τ = 0,3; 0,4; 0,5; 0,6. Báo số lần nói, tỉ lệ đúng rõ, tỉ lệ ngược hẳn, xác suất trung bình nó nêu; cạnh *trộn + đặc trưng*. Chấm cả bằng trọng tài trên các origin trọng tài có đọc.
- **Bất ngờ**: số người thật ngoài khoảng 95% của chính phân phối dự báo (nhị thức âm, r đã lưu); phần của chúng trong tổng CRPS.
- **Ba case, máy chọn**, chỉ trong 12 origin của trọng tài để có đủ ba phép đo, n ≥ 5: *đúng*: nhãn tăng, p tăng cao nhất; *báo động giả*: nhãn giảm, p tăng cao nhất; *bỏ sót*: nhãn tăng, p tăng thấp nhất. Trùng narrative thì lấy hàng kế.
