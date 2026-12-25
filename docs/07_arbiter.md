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
