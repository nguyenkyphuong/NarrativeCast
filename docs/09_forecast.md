# 09 — Mô hình dự báo hướng thảo luận (S6b)

## 1. Hệ thống trả lời câu gì
Mỗi thứ Hai T, với mọi narrative còn sống trong kho, dự báo cho h ∈ {28, 14, 7} ngày tới:
1. **phân phối** số tác giả trong [T, T+h) (từ đó có khoảng dự báo và xác suất vào Top-5);
2. **hướng** của thị phần: xác suất *giảm rõ / chưa rõ / tăng rõ*.

**Nhãn hướng có tính nhiễu đếm.** n là số tác giả 28 ngày trước T, c là số tác giả trong [T, T+h), N và C là tổng của hai cửa sổ trên các narrative còn sống. Nếu thị phần không đổi thì c | n + c ~ Nhị thức(n + c, C/(N + C)). *Tăng rõ* khi P(X ≥ c) ≤ α, *giảm rõ* khi P(X ≤ c) ≤ α, còn lại là *chưa rõ*. α = 0,2 là chính, 0,3 là độ nhạy. Chỉ chấm narrative có n ≥ 3. Thị phần tính trong các narrative đã biết tại T; narrative sinh sau T không được tính (giới hạn phải nêu).
- α được chọn trên train sau khi thử 0,1; 0,2; 0,3: ở 0,1 có 82% ca "chưa rõ".
- Hai cửa sổ có tác giả trùng nhau, nên nhị thức chỉ là quy ước cắt nhãn, không phải kiểm định đúng mức α.
- Đã loại: "tăng so với mức đang đo" (`s6b_pitfalls.md`), vì hồi quy về trung bình tự tạo điểm.

## 2. Mô hình
1. **Mức chung**: tổng tương lai / tổng hiện tại trên 26 origin gần nhất đã chín, co về h/28.
2. **Chia phần**: trung bình hình học của công thức trộn, Poisson tuyến tính (nhiều nửa đời 1–64 tuần), boosting, boosting trên nền công thức trộn, và boosting có thêm S1–S5.
3. **Phân phối**: nhị thức âm, phương sai m + a·m^(2−b); a, b chọn trên dự báo đã chín.
4. **Hướng**: trung bình của (a) xác suất suy từ phân phối và (b) logistic ba lớp học từ (a), log n và đặc trưng.

Mọi thứ học cuốn chiếu: tại T chỉ dùng origin có T' + h ≤ T.

## 3. Đối thủ
- *Tỉ lệ nền* (tần suất ba lớp đã chín); *giữ nguyên*; *trộn* mức gần và mức dài hạn, trọng số chọn trên nhãn đã chín.
- **Trộn có hiệu chỉnh (đối thủ chính)**: công thức trộn đi qua đúng bước 3 và 4 như mô hình, chỉ không có đặc trưng. Đây là hồi quy về trung bình cộng hiệu chỉnh xác suất.

## 4. Tiêu chuẩn, ghi trước khi mở validation (25/12/2026)
Thước đo: RPS cho hướng, CRPS cho số tác giả. KTC bootstrap khối 8 tuần (kèm khối 4).
- **P1 (chính)**: hướng, h = 28, α = 0,2, mô hình so với trộn có hiệu chỉnh. Đạt khi chênh dương ở validation, và dương ở test với KTC khối 4 và 8 trên 0.
- **P2**: CRPS, h = 28, mô hình so với trộn (cùng bước phân phối). Cùng luật.
- **Ablation ngữ nghĩa, lồng nhau**: bỏ thành viên và cột S1–S5, giữ mọi thứ khác. "Giúp ổn định" chỉ khi dương ở cả train, validation, test và ở nhãn thứ hai.
- h = 14 và 7 là phụ. Không đổi cấu hình sau khi mở validation; trượt thì báo trượt.
- Validation và test **đều đã bị xem** cho giả thuyết khác (`07_disclosure.md`), nên kết quả là mô tả. Bằng chứng sạch duy nhất là dự báo đăng ký trước cho các ngày chưa xảy ra.

## 5. Số trên train (đã dùng để chọn thiết kế, không phải bằng chứng)
Nguồn: `reports/tables/s6b_train.md`, khớp lại mọi tuần. Hướng, α = 0,2, KTC khối 8. Lượt thăm dò trước đó khớp lại mỗi 4 tuần nên lệch vài phần mười điểm phần trăm.

| h | Không ngữ nghĩa so với trộn có hiệu chỉnh | Đủ so với trộn có hiệu chỉnh | Đủ so với tỉ lệ nền |
|---|---|---|---|
| 28 | +2,0% (0,9 đến 3,2) | +3,9% (2,3 đến 5,7) | +11,6% (7,7 đến 16,4) |
| 14 | +1,1% (0,0 đến 2,3) | +2,1% (0,6 đến 3,7) | +7,2% (4,3 đến 11,3) |
| 7 | −0,5% (−1,2 đến 0,0) | −0,3% (−1,1 đến 0,3) | +2,8% (−0,2 đến 5,1) |

- Trong 11,6% ở h = 28, riêng công thức trộn đã cho 8,0%. Không trình bày 11,6% như công của mô hình.
- Khi đối thủ chưa được hiệu chỉnh, lợi ích ở h = 28 là 5,5% và ở h = 7 là 6,3%: ở h = 7 phần hơn chỉ là hiệu chỉnh xác suất.
- Đã thử trên train: 6 mô hình điểm (3 horizon), 3 cách đặt mức, 3 mức α, 2 bộ học hướng.

## 6. Bổ sung sau `leakage-auditor`, trước khi mở validation (25/12/2026)
- Không thấy rò rỉ: cắt hoặc xáo mọi bài từ một origin trở đi, dự báo tới origin đó không đổi (đo trên train thật).
- **Phép phụ mới**: đối thủ *trộn + đặc trưng*, tức phân phối của công thức trộn, đầu học hướng được thấy mọi đặc trưng đếm. P1, P2 giữ nguyên.
- Giả dược (xáo S1–S5 trong tuần, một seed) không giúp ở train: −0,2% (−0,7 đến 0,2) ở h = 28, nên lợi ích của ngữ nghĩa trên train không phải do thêm thành viên.
- Validation ở h = 28 chỉ có khoảng 22 origin, chưa tới 3 khối 8 tuần: chỉ đọc dấu và độ lớn, KTC không đáng tin.

Tra cứu phương pháp: `docs/external/s6b_forecast_methods_agy.md`. Đã kiểm 24 mã arXiv/DOI trong đó (25/12/2026): đều có thật, đúng tên bài và tác giả đầu. **Nội dung từng bài thì chưa đọc**; S9 phải mở bài gốc trước khi trích. Bài dùng thẳng cho thiết kế: Wang và cs. 2024 ([2304.03092](https://arxiv.org/abs/2304.03092), tổ hợp dự báo phân phối cho chuỗi thưa), Davis và cs. 2026 ([10.64898/2026.08.31.26361843](https://doi.org/10.64898/2026.08.31.26361843), chấm xu hướng theo hạng mục), Ng và cs. 2022 ([2210.05847](https://arxiv.org/abs/2210.05847), baseline "giữ nguyên" rất mạnh trên mạng xã hội), Karumuri và cs. 2026 ([2610.35628](https://arxiv.org/abs/2610.35628), dự báo trên mạng narrative).

## 7. Kết quả validation (mở một lần, 25/12/2026, mã c6b105f)
Bảng: `reports/tables/s6b_val.md`. Hướng, h = 28: mô hình hơn trộn có hiệu chỉnh +7,3%, hơn trộn + đặc trưng +5,7%, hơn không ngữ nghĩa +2,6%. CRPS số người: +6,3% so với trộn. P1, P2 đạt phần validation (chênh dương). Chỉ 22 tuần.
`reports/tables/s6b_calls.md` (nghĩ ra sau khi mở, mô tả): hai cách đọc, phải nêu cả hai. (a) *Cho mỗi mô hình chọn đúng k ca nó tin nhất, k bằng số ca thật của cả giai đoạn*: "tăng" 36%, đối thủ mạnh nhất 28%; "giảm" 53% so với 47%. Đây là precision@k để so mô hình; lúc chạy thật không biết k. (b) *Khi hệ thống thật sự nói, tức lớp đó có xác suất cao nhất*: "tăng" 1/4, "giảm" 31/43. **Đoán tăng là chỗ yếu nhất.**

## 8. Hai hướng ngoài khung cũ (luật ghi trước khi thử; chỉ train)
- **E1, tín hiệu sớm**: thread còn đang sống lúc T, tác giả mới, người từng quay lại, bùng nổ theo ngày, bài mở thread mới.
- **E2, đếm bớt sót**: dùng cả bài gần nghĩa chưa được xác nhận làm đầu vào ở nhiều thang thời gian. Nhãn không đổi.
- Mỗi hướng thử cả ở phần chia (thêm thành viên boosting) lẫn ở đầu học hướng. So với bản đã khóa, RPS hướng, α = 0,2.
- **Nhận** khi ở h = 28 giảm dương với KTC khối 8 trên 0, và ở h = 14 không âm. Không đạt thì bỏ. Mọi biến thể đã thử đều ghi lại.
- Validation đã dùng: bản nhận được chỉ được chấm lại ở đó như phép mô tả lần hai.
- **Kiểm thêm, ghi trước khi chạy**: giả dược cho E1+E2 (xáo cột trong tuần, 3 seed). Nếu bản thật không hơn giả dược với KTC khối 8 trên 0 ở h = 28 thì không nhận, dù đạt luật trên.
- **E3, đầu học khác loại**: boosting phân lớp và TabPFN, thay hoặc thêm vào logistic; cùng luật nhận.
- **Trần (nhìn trộm, chỉ để chẩn đoán)**: cho đầu học thấy số tác giả trong cửa sổ ngay sau horizon.

### Kết quả E1–E3 trên train (25/12/2026)
`scripts/s6b_{early,ceiling,peek,tabpfn}.py`, khớp lại mỗi 4 tuần (TabPFN mỗi 8). RPS hướng so với bản khóa, KTC khối 8.

| Thử | h = 28 | h = 14 | Quyết định |
|---|---|---|---|
| E1+E2, cả hai chỗ (tốt nhất trong 9 cách ghép) | +0,8% (0,0 đến 1,7) | +0,4% (−0,2 đến 0,9) | **Bỏ**: so với giả dược +0,6% (−0,2 đến 1,4) |
| Boosting phân lớp, thêm | +0,3% (−0,4 đến 1,0) | +0,6% (0,1 đến 1,2) | Bỏ |
| **TabPFN, thêm** (trung bình đều ba nguồn) | **+1,7% (0,7 đến 3,2)** | **+0,9% (0,3 đến 1,8)** | **Nhận** |
| TabPFN, thay logistic | +2,2% (0,5 đến 4,1) | +0,7% (−0,3 đến 1,6) | Cũng đạt luật. Chọn "thêm" vì KTC ở h = 14 trên 0; đây là lựa chọn sau khi thấy số, giữa hai biến thể cùng đạt |

**Nhìn trộm**: biết trước số tác giả của cửa sổ [T+h, T+2h) chỉ giảm thêm 2,3% (0,6 đến 4,1) ở h = 28; biết chính đáp án thì 68% (phép đo có tác dụng). So với đầu logistic cùng bộ cột thì là 3,1%; đặt trong mô hình đủ cột thì 0,8%. Chỉ được viết: *biết thêm số đếm của cửa sổ sau, đầu logistic chỉ khá hơn 1–3%*. Điều này gợi ý nhiều biến động là ngắn hạn, nhưng không chứng minh, vì phần còn lại lẫn cả nhiễu đếm và mẫu chỉ có 814 hàng, 54 tuần. Không phải trần: tín hiệu ngoài dữ liệu này vẫn có thể giúp.

TabPFN giúp cả đối thủ (trộn + đặc trưng cũng khá hơn 1,5% ở h = 28), nên không phải lợi thế riêng của mô hình đủ.

## 9. Bản 2 và luật chấm test (ghi trước khi chạy bản 2 trên validation và test)
- Bản 2 = bản 1 cộng TabPFN v2 vào đầu học hướng của **mọi** mô hình, kể cả trộn, trộn + đặc trưng và bản không ngữ nghĩa. Phần số người không đổi.
- Validation chấm lại là lần xem thứ hai, chỉ mô tả, không đổi gì sau đó.
- **P1 trên test dùng bản 2**, cùng đối thủ và tiêu chuẩn ở §4. Bản 1 báo kèm. Test mở một lần, chỉ khi `configs/s6b_lock.json` trùng tag `s6b-lock`; khóa phủ mã, cấu hình, thư viện và bảng đầu vào.
- `top5` trong tệp đăng ký là xác suất *nổi bật*, bỏ qua sàn 3 thread; cột `candidate` cho biết narrative có đang chưa nổi bật hay không.
- **Nhãn thứ hai trên test** (ghi trước): chỉ có số tác giả tương lai. Tổng của bộ thứ hai được quy về mức chung qua C, rồi cắt nhãn hướng như §1 với n của bộ chính. Hai cây thước khác nhau nên nhãn này nhiễu hơn; chỉ dùng cho phép ablation và để xem dấu của P1.
- **Hiệu chỉnh**: xác suất nói ra so với tần suất thật, chia năm nhóm bằng nhau; độ phủ khoảng 80% của số người.
- **Đăng ký trước**: dự báo của ba origin cuối (30/11, 07/12, 14/12/2026) có h = 28 chưa chín được ghi ra tệp kèm mã băm và commit. Phần ngày đã nằm trong dữ liệu (tới 20/12) không được gọi là "chưa ai thấy".
