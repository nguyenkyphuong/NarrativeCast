# S6 — Tầng ngữ nghĩa và lần chấm test

Viết trước khi có đặc trưng tầng S nào. Luật nhãn, horizon, ứng viên, bộ học và H1 giữ nguyên theo tag `s5-lock`, `s5-h1` (`05_design.md` §12–15). Mọi lựa chọn dưới đây chỉ dùng train (tới 30/06/2025).

## 1. Ý chính: narrative thưa ở số đếm, không thưa ở ngữ nghĩa

Số tác giả đã xác nhận A_i(T) của một ứng viên thường là 2–5. Đó là phép đo rất nhiễu của **cường độ nền** λ_i(T), thứ quyết định narrative có lọt nhóm nổi bật trong 28 ngày tới không. S5 cho thấy phần dự báo được chủ yếu là cường độ nền, và "quay về trung bình" gần ngang mô hình học.

Quanh mỗi narrative còn nhiều bài **gần nghĩa** chưa qua ngưỡng xác nhận (46% số bài, so với 8% được xác nhận). Giả thuyết của tầng S: các bài này mang thêm tin về λ_i. Ngữ nghĩa được dùng như **dụng cụ đo cường độ**, không phải như lời tiên tri từ nội dung.

## 2. Các họ đặc trưng (khai báo trước, mỗi họ tối đa 3 cột)

Ký hiệu: c_i tâm narrative theo kho T; bài p gần i khi c_i là tâm gần nhất và cosine ≥ 0,55; o_p log-odds của bộ kiểm 14B (đã khóa ở S4, đã có cho mọi bài gần).

| Họ | Cột | Ý |
|---|---|---|
| **S1 đếm mềm** | log số tác giả kỳ vọng Σ_a [1 − Π(1 − π(o_p))]; phần chênh so với số đếm cứng; đà của đếm mềm | π là xác suất được xác nhận khi biết o_p, khớp trên bài đăng trước T. Giữ lại tin bị mất khi cắt ngưỡng |
| **S2 khối gần nghĩa** | log số tác giả gần nghĩa; đà 14/14 ngày; tỉ lệ xác nhận / gần nghĩa (co về trung bình) | Mẫu lớn gấp nhiều lần, nên ít nhiễu đếm |
| **S3 lịch sử chiếu ngược** | log thị phần tác giả trong bán kính của c_i(T) ở [T−364, T−28), nhân số tác giả hiện nay; hiện tại trừ dài hạn; số khối 28 ngày có mặt | Đo quá khứ của **ý hiện tại** bằng một thước duy nhất, kể cả trước khi narrative được sinh. Đặc trưng `long` của tầng T chỉ có 84 ngày và bằng 0 trước lúc sinh |
| **S4 láng giềng** | trung bình có trọng số exp(κ·cos) của mức và của đà các narrative khác; mức của láng giềng gần nhất | Mượn thông tin giữa các ý gần nhau; đối thủ cùng chủ đề |
| **S5 hình học** | độ gắn kết quanh tâm; độ trôi so với tâm lúc sinh; độ mới (1 − cosine tới tâm khác gần nhất) | Nhóm được Zve và cs. 2026 báo là mạnh ở mức bài |

**Không dùng**: LLM dự báo xác suất (có thể đã biết tương lai, `01_literature.md` §5); embedding thô của câu làm đặc trưng (khoảng 160 nhãn dương cho hàng nghìn chiều).

Riêng S1 và S2 không cộng thêm nguồn dữ liệu mới: cùng các bài mà tầng T đã đếm, nhưng tầng T chỉ thấy phần đã qua ngưỡng.

## 3. Luật chọn (ghi trước khi chạy)

1. Chạy 5 họ riêng lẻ, rồi ghép tham lam: bắt đầu từ họ tốt nhất, thêm từng họ khi tiêu chí tăng ít nhất 0,005. Không sửa công thức một họ sau khi thấy điểm của nó; nếu phải sửa lỗi thì tính là một lần thử mới.
2. **Tiêu chí**: trung bình ΔAP (T+X+S trừ T+X) ở h = 28 và h = 14, logistic, cuốn chiếu, lưới 4 mức phạt chọn lồng. Dùng hai horizon vì riêng h = 28 chỉ có 108 nhãn dương. **Phủ quyết**: log-loss ở h = 28 không được kém T+X.
3. Báo **mọi** bộ đã thử. Để đo phần lạc quan do chọn, chạy thêm bản chọn lồng: tại mỗi T chọn bộ chỉ theo dự đoán đã chín trước T.
4. Không họ nào vượt tiêu chí thì vẫn khóa bộ tốt nhất và mở test; H1 khi đó gần như chắc chắn không đạt và được báo như vậy.

## 4. Lần chấm test

- Origin test từ 05/01/2026 có nhãn chín trước 21/12/2026. Bộ học cuốn chiếu, học mọi origin đã chín (train, validation, và phần test đã qua), cùng một quy trình cho mọi tầng. Mức phạt chọn trên train, giữ cố định.
- Trước khi chấm: ghi phiếu dự đoán (T, narrative, phương pháp, điểm, xác suất hiệu chuẩn) **chưa kèm nhãn**, lưu mã băm vào repo. Mã chấm từ chối chạy nếu băm lệch hoặc đã có kết quả.
- Báo: h = 28, 14, 7 với KTC khối 4 và 8 tuần; so với mức 28 ngày, quay về trung bình, logistic T, T+X, TabPFN; Holm cho các phép so phụ; biểu đồ hiệu chuẩn; tỉ lệ nền theo tháng.

## 5. Bộ gán độc lập

Ngữ nghĩa vừa tạo nhãn vừa làm đặc trưng, nên S có thể thắng chỉ vì đoán được thói quen của cùng một bộ đo. Bộ gán thứ hai dùng họ mô hình khác ở cả hai khâu: MiniLM (2021) chọn câu gần nhất, cross-encoder NLI họ DeBERTa kiểm bài có kéo theo câu không. Ngưỡng đặt trên các mẫu đã có nhãn ở S4 (train). Giữ nguyên dự đoán và tập ứng viên, chỉ thay nhãn tương lai. Còn phụ thuộc: câu mệnh đề vẫn do Qwen viết.

## 6. Tự phản biện

| Phản biện | Trả lời |
|---|---|
| S1, S2 chỉ là "đếm tốt hơn", không phải ngữ nghĩa | Đúng một phần, và đó là lời khẳng định được phép: biểu diễn ngữ nghĩa cho phép đo cường độ khi số đếm thưa. Không nói "nội dung báo trước tương lai" |
| Bộ kiểm 14B phát hành 04/2025, sau phần lớn train | Điểm trên train có thể đẹp hơn thực tế; test (2026) nằm sau ngày phát hành nên sạch. Vì vậy chỉ test trả lời H1 |
| Thử nhiều bộ trên 108 nhãn dương rồi chọn bộ tốt nhất | Công thức và luật ghi trước, đếm số lần thử, có bản chọn lồng |
| Test đông bài hơn train nhiều lần, cột đếm sẽ lệch thang | Cột dài hạn quy theo thị phần; các cột chênh là hiệu hai log. Tầng T và T+X chịu cùng độ lệch |
| MDE 0,06 trong khi tầng X chỉ thêm 0,001 | Có thể H1 không đạt vì thiếu lực. Tính lại MDE cho cặp thật trước khi mở test |
| Láng giềng và hình học dễ bắt nhiễu | Vì vậy mỗi họ ít cột, phạt L2, và phải qua cùng một tiêu chí |

## 7. Sửa sau phản biện, trước lần chạy đầu (`docs/external/s6_critique_codex.md`; **thay** phần tương ứng ở §2 và §3)

Lúc viết mục này chưa điểm nào của tầng S được tính.

| Họ | Cột cuối cùng |
|---|---|
| S1 | L(M) − L(A) với M = Σ_a max_p π(o_p); đà của M trừ đà của A. Dùng max vì bài của cùng một người không độc lập; bỏ cột L(M) vì gần phụ thuộc tuyến tính với `level` |
| S2 | L(B), B là số tác giả gần nghĩa **chưa** được xác nhận; đà 14/14 ngày của B. Bỏ tỉ lệ xác nhận vì suy ra được từ A và B |
| S3 | H = L(D₀ ΣN_b / ΣD_b); L(số tác giả gần nghĩa hiện tại) − H; tỉ lệ khối có mặt |
| S4 | mức và đà của láng giềng, trọng số mềm (κ = 10). Bỏ cột láng giềng gần nhất vì gần trùng |
| S5 | gắn kết (mỗi tác giả một phiếu); độ trôi so với lúc sinh; độ biệt lập (1 − cosine tới tâm khác gần nhất) |

L(x) = log(1 + x). π khớp lại ở từng T, chỉ trên bài trong [T−28, T) và câu của narrative đã có ở T; mỗi hàng dùng kho của chính origin đó.

**Luật chọn.** Tính cả 31 tổ hợp để công khai, nhưng chọn bằng đường tham lam ở §3. Bộ hợp lệ phải có ΔAP > 0 ở h = 28 và log-loss (sau hiệu chuẩn Platt) không kém T+X. Hòa thì lấy bộ ít cột hơn. Nếu đường tham lam dừng ở bộ không hợp lệ thì lấy bộ hợp lệ có tiêu chí cao nhất; không có bộ hợp lệ nào thì lấy bộ có tiêu chí cao nhất.
**Đo lạc quan.** Tại mỗi T chạy lại toàn bộ luật chọn chỉ với dự đoán đã chín trước T.
**Đối chứng tách nguyên nhân** (phụ, không dùng để chọn): T+X cộng đếm cứng 336 ngày; S3 chỉ chiếu ngược 84 ngày. Nếu đếm cứng 336 ngày cũng thắng như S3 thì lợi ích đến từ lịch sử dài, không từ ngữ nghĩa.
**Bộ gán độc lập** phải xếp hạng trên toàn kho tại T rồi mới lấy nhãn của ứng viên. Nó chỉ đo độ nhạy với cách gán bài, không chứng minh câu mệnh đề là đúng.

## 8. Kết quả lượt 1 và hướng lượt 2 (ghi trước khi chạy lượt 2)

**Lượt 1 thất bại** (`reports/tables/s6_trials.md`): 31 tổ hợp, không bộ nào có tiêu chí dương; chạy lại luật chọn theo thời gian cho ΔAP = −0,025 ở h = 28 (bảng lượt 1 ở commit `53833f6`; bản hiện tại gộp cả lượt 2). Đếm cứng 336 ngày cũng không giúp.

**Chẩn đoán cần làm.** Hai cách giải thích khác nhau: (a) ngữ nghĩa không có tin; (b) có tin nhưng khoảng 160 nhãn dương không đủ để học thêm 2–12 hệ số. Tách bằng một bài toán phụ nhiều dữ liệu hơn: hồi quy Poisson số tác giả đã xác nhận trong [T, T+h) của **mọi** narrative trong kho (khoảng 9.000 hàng), so độ lệch (deviance) ngoài mẫu của TX với TX+S.

**Lượt 2: phần thêm ngữ nghĩa.** Nếu (b) đúng, tầng S là một cột duy nhất
δ_i(T) = log λ̂(T+X+S) − log λ̂(T+X),
với hai λ̂ là hai hồi quy Poisson cùng dữ liệu, cùng mức phạt, chỉ khác phần ngữ nghĩa. Vì trừ đi mô hình không có ngữ nghĩa, cột này không mang lợi ích của việc "học từ số đếm". Đối chứng phụ: thêm log λ̂(T+X) vào T+X.

**Kết quả chẩn đoán** (train, cuốn chiếu, KTC khối 8 tuần): thêm S giảm độ lệch Poisson 6,0% (3,5–8,5) trên mọi narrative ở h = 28 và 3,8% (2,3–5,2) ở h = 14 khi mức phạt là 1,0; với mức phạt 0,1 là 4,4% (0,2–8,6). Trên riêng ứng viên thì chưa rõ (3,1%, KTC −1,1 đến 7,6; mức phạt 0,1: −1,6%). Phần thêm đến từ S3 và S5. Vậy ngữ nghĩa **có tin** về cường độ tương lai; điều chưa biết là tin đó có đổi được thứ hạng của ứng viên không. REST-TS ([2606.19413](https://arxiv.org/abs/2606.19413)) cũng khuyên cho nhánh văn bản học phần dư của mô hình số.

**Các biến thể lượt 2, khai trước khi chạy** (mỗi hồi quy Poisson tự chọn mức phạt trong {0,03; 0,1; 0,3; 1} theo độ lệch đã chín, cùng ngân sách cho hai vế; boosting một cấu hình vì chậm):
- V1: hồi quy Poisson, S = cả 5 họ. V2: V1 cộng 16 thành phần chính của tâm narrative (PCA học trên quý 1/2023). V3: boosting Poisson, S = cả 5 họ. V4: Poisson, chỉ S3 + S5 (chọn **sau** khi thấy chẩn đoán).
- Tiêu chí và luật chọn như §7, gộp chung với 31 bộ của lượt 1. Không có lượt 3 cho H1: sau lượt này khóa.

## 9. Kết quả lượt 2, giả thuyết phụ H2 và giao thức khóa (chốt trước khi mở test)

**Lượt 2** (`reports/tables/s6_trials.md`, 35 bộ): luật chọn ra **V3** (δ từ boosting Poisson, một cột). Trên train ΔAP = +0,007 ở h = 28 (KTC −0,020 đến 0,040) và −0,010 ở h = 14; tiêu chí −0,002. Chạy lại cả luật chọn theo thời gian: −0,009 (h = 28) và −0,033 (h = 14). **Trên train không có bằng chứng H1 đúng.** MDE của đúng cặp này là khoảng 0,057 AP, nên một cải thiện nhỏ cũng khó thấy. V3 được chọn sau khi xem 35 bộ trên cùng 108 nhãn dương; dự báo của tôi là H1 **không đạt**. Theo §3 vẫn khóa và mở test, không thử lượt 3.

**Đính chính §8.** Các số 4–6% ở phần chẩn đoán dùng một mức phạt cố định. Khi mỗi vế tự chọn mức phạt, hồi quy Poisson V1 chỉ giảm 1,8% ở h = 28 và KTC chứa 0. V3 giảm 4,1% (khối 4: 1,2–6,9; khối 8: 0,8–7,4), V2 giảm 6,2% (khối 8: 0,3–12,5) (`reports/tables/s6_train.md`).

**H2 (phụ, đặt sau khi thấy train, trước khi mở test).** Ngữ nghĩa giúp dự báo **cường độ**: độ lệch Poisson của số tác giả trong [T, T+28), trên **mọi** narrative trong kho, giảm khi thêm S (V3 so với boosting Poisson T+X). Đạt khi KTC 95% của tỉ lệ giảm nằm trên 0 ở cả khối 4 và 8 tuần. H2 không thay H1: H1 trượt thì ghi H1 trượt. Dùng V3 vì là mô hình của H1, dù V2 giảm nhiều hơn trên train.

**Thứ tự mở test**
1. Khóa: `configs/s6_lock.json` băm mã, cấu hình, mức phạt; commit, gắn tag `s6-lock`. Mã từ chối giai đoạn `test` khi chưa có khóa.
2. `final predict`, `final deep`: ghi phiếu không kèm nhãn; commit mã băm (`configs/s6_ticket.json`).
3. `verdict`: chấm một lần; từ chối nếu mã hay phiếu lệch, hoặc đã có `s6_test.md`.
4. Chấm lại H1 bằng bộ gán độc lập trên cùng phiếu.
Phép so phụ được liệt kê cứng trong `verdict.OTHERS`, khối 8 tuần, hiệu chỉnh Holm.

**Chạy thử chuỗi chấm** trên "test giả" 01–06/2025 (nằm trong train, chỉ để kiểm mã): đặc trưng, nhãn và λ̂ dựng lại trùng khớp bản train. Ở đoạn này ΔAP của H1 là +0,017 (khối 8: −0,022 đến 0,074), H2 giảm 1,8% (−2,8 đến 5,5%). Cả hai không đạt; không đổi gì theo kết quả này.

## 10. Tài liệu mới dùng ở S6

Danh sách 20 công trình do Antigravity tìm: `docs/external/s6_literature_agy.md`. Đã đối chiếu tên và tác giả của các bài dưới đây với API arXiv; mới đọc tóm tắt qua kênh ngoài, phải đọc bản gốc trước khi dùng làm luận cứ chính ở S9.

| Bài | Dùng để |
|---|---|
| Nguyen và cs. 2026, REST-TS, [2606.19413](https://arxiv.org/abs/2606.19413) | Cho nhánh ngữ nghĩa học phần dư của mô hình số: cơ sở của δ |
| Zhang và cs. 2025, [2506.21611](https://arxiv.org/abs/2506.21611) | Văn bản không luôn giúp dự báo; cần đủ dữ liệu và tin bổ sung |
| Kim và cs. 2024, [2411.06735](https://arxiv.org/abs/2411.06735) | Kết quả âm tương tự: mô hình đa phương thức không hơn chuỗi số |
| Bai và Chu 2025, [2511.12749](https://arxiv.org/abs/2511.12749) | Mượn thông tin có ích nhất khi lịch sử ngắn: cơ sở của S3, S4 |
| Egami và cs. 2023, [2306.04746](https://arxiv.org/abs/2306.04746); Linder và cs. 2026, [2604.21549](https://arxiv.org/abs/2604.21549) | Không cộng thô nhãn máy; phải hiệu chỉnh trước khi đếm mềm (S1) |

## 11. Sửa sau `leakage-auditor` (trước khi khóa)

Không thấy rò rỉ tương lai: cắt dữ liệu tại 5 origin rồi dựng lại, đặc trưng và λ̂ trùng bản đầy đủ. Các lỗi đã sửa:

1. **Nghiêm trọng**: mã chấm nằm ngoài bản khóa. Nay khóa băm toàn bộ `forecast/`, `narratives/`, `config.py`, `embed/encode.py` (trừ hai tệp chỉ vẽ hình và in bảng train).
2. Khóa được so với đúng nội dung dưới tag; phiếu không ghi đè được; nhãn test được băm cùng phiếu; `verdict` từ chối nếu bảng kết quả từng được commit; các lệnh S5 từ chối giai đoạn `test`.
3. Thêm test cắt dữ liệu rồi dựng lại cho cả chuỗi tầng S.
4. Thêm đối chứng C336 cho H2: T+X cộng đếm cứng 336 ngày. Nếu V3 không hơn C336 thì lợi ích là của lịch sử dài. Đây là phép so phụ, không đổi luật của H2.
5. Thêm phép so T+X+S với TabPFN (đã khai ở §4 nhưng thiếu trong mã).

## 12. Bộ gán thứ hai: bản chốt và cách đọc (ghi trước khi mở test; **thay** §5)

MiniLM chọn 2 câu gần nhất trong kho tại T; `microsoft/phi-4` (MIT, 12/2024, 4-bit) kiểm bằng lời nhắc của S4, ngưỡng log-odds 10,65 chọn trên mẫu tune.

| Đo trên train | AUC | Precision | Recall |
|---|---|---|---|
| tune, 967 cặp | 0,750 (0,666–0,831) | 0,883 | 0,722 |
| nghiệm thu, 595 cặp (đo một lần) | 0,733 | 0,920 | 0,791 |
| người chấm, 95 cặp | 0,837 | 0,973 | 0,809 |

Đã loại, AUC trên tune: DeBERTa zero-shot base 0,680 và large 0,740, NLI DeBERTa 0,606, Mistral-Nemo 0,655. Qwen3-14B của bộ chính: 0,757 trên cùng cặp, nhưng mẫu chỉ gồm cặp Qwen đã cho qua.

**Phép đo này yếu.** Với 402 cặp đúng, hai câu MiniLM chọn chỉ chứa narrative của bộ chính ở 18%. Mẫu có 78–94% là cặp đúng nên precision trên dữ liệu thật thấp hơn. Nhiễu kéo mọi hiệu ứng về 0. Vì vậy, chốt trước:
- H1 đạt trên nhãn chính **và** ΔAP dương trên nhãn thứ hai: ghi "không thấy dấu hiệu thắng ảo".
- H1 đạt trên nhãn chính, ΔAP không dương trên nhãn thứ hai: ghi "chưa loại được thắng ảo", và phải chấm thêm bản tâm Qwen + phi-4 trước khi khẳng định.
- H1 không đạt trên nhãn chính: kết luận là không đạt; nhãn thứ hai chỉ để báo cáo, không được dùng để cứu H1.

## 13. Kết quả test (chấm một lần, tag `s6-lock`)

Bảng: `reports/tables/s6_test.md`, `s6_h2.md`; hình: `reports/figures/s6_calibration.png`, `s6_h1.png`. 47 origin, 2.017 ứng viên, 75 nhãn dương ở h = 28 (nền 0,037).

**H1: không đạt.** ΔAP = −0,002 (khối 4: −0,015 đến 0,009; khối 8: −0,011 đến 0,012). KTC trên test hẹp hơn MDE dự tính (0,057) vì cột δ hầu như không đổi thứ hạng ứng viên. Vậy với phương án ngữ nghĩa này, test không ủng hộ cải thiện AP lớn hơn khoảng 0,012; KTC có thể hẹp hơn thực tế vì chỉ có khoảng 12 giai đoạn rời nhau. Kết quả không nói gì về phương án khác. Ở h = 14 và 7 cũng không khác 0 (0,000 và 0,002).

**H2: đạt tiêu chí, nhưng chưa quy được cho ngữ nghĩa.** Độ lệch ở h = 28 giảm 3,2% (khối 4: 1,0–5,4; khối 8: 1,3–5,0). Ở h = 14 giảm 1,3% nhưng KTC khối 4 chạm 0; ở h = 7 không khác 0. So với đối chứng đếm cứng 336 ngày (C336, khai ở §11):

| h | V3 so với T+X | C336 so với T+X | V3 so với C336 | KTC khối 8 |
|---|---|---|---|---|
| 28 | 3,2% | 2,2% | 1,0% | −0,9 đến 3,1 |
| 14 | 1,3% | 1,8% | −0,5% | −1,6 đến 0,6 |
| 7 | 0,3% | 0,7% | −0,4% | −1,3 đến 0,3 |

Chỉ thêm lịch sử đếm dài đã cho mức giảm cùng cỡ; ở h = 14 và 7 còn nhỉnh hơn V3. Phần V3 hơn đối chứng **không phân biệt được với 0**; KTC rộng nên cũng chưa loại trừ được một phần riêng tới khoảng 3% ở h = 28. Trên train thì V3 hơn đối chứng 3,6%, nên phần này không ổn định. H2 cũng chưa được chấm lại bằng bộ gán thứ hai, dù đặc trưng và số đếm đến từ cùng một bộ đo.

**Phải khai**: dòng đối chứng này được hứa ở §11 nhưng bị sót khỏi `verdict.py` lúc khóa. Nó được tính sau bằng `scripts/s6_after.py`, từ λ̂ đã niêm phong. Phép so đã khai trước; thời điểm tính là sau khi thấy H2.

**Các đối thủ khác, h = 28**
- Logistic T cao nhất (AP 0,245, gấp 6,6 lần tỉ lệ nền); T+X 0,238; T+X+S 0,236; TabPFN 0,227; quay về trung bình 0,216; mức 28 ngày 0,157.
- Sau Holm, chỉ có một phép so phụ còn ý nghĩa: T+X+S hơn "mức 28 ngày" 0,078 (p = 0,009). So với "quay về trung bình": +0,020, KTC −0,052 đến 0,055, **chưa phân biệt được**.
- Boosting T+X+S hơn boosting T+X 0,008 (p Holm = 0,14): không có ý nghĩa.
- Xác suất ở h = 28: Brier skill 0,117 (T), 0,119 (T+X), trong khi quay về trung bình là −0,007 và mức 28 ngày là −0,051, dù cùng một cách hiệu chuẩn. Ở h = 14 và 7, quay về trung bình có Brier skill dương (0,041 và 0,050), nên ở đó lợi thế này nhỏ hoặc không có.

## 14. Bổ sung sau lần soát cuối của `leakage-auditor`

Auditor tự viết mã tính lại và ra cùng H1, H2; bỏ hết nhãn chưa chín tại ba origin test thì điểm T+X và T+X+S không đổi. Không có lỗi nghiêm trọng. Phần phải khai:

1. **Độ nhạy đã khai ở S1 nhưng sót trong `verdict.py`**, tính bù từ phiếu đã niêm phong (`reports/tables/s6_sensitivity.md`). Khối 2 tuần: H1 vẫn không đạt (−0,017 đến 0,008). Nhãn chặt ở h = 28: 33 nhãn dương, ΔAP 0,001 (khối 8: −0,001 đến 0,003).
2. **Với nhãn chặt, mọi thứ yếu đi rõ**: AP của T+X ở h = 28 chỉ 0,045 so với nền 0,016 (khoảng 2,7 lần, trong khi nhãn chính là 6,4 lần). Mô hình chủ yếu nhận ra narrative vốn gần ngưỡng, không phải narrative sắp tăng mạnh. Đây là lý do không được nói "phát hiện sớm đà tăng".
3. Phiếu chỉ có điểm, không có xác suất như §4 hứa; xác suất tính lúc chấm bằng luật đã khóa. Tệp nhãn test nằm trên đĩa trước khi phiếu được niêm phong.
4. Bài test được gửi lên Kaggle để chấm phi-4 khoảng 3 phút **trước** commit khóa; điểm chưa hề được kéo về lúc đó.
5. Commit và tag chỉ nằm trên máy này, nên người ngoài chưa kiểm được mốc thời gian.
6. Trong `s6_second.md`, Brier skill dùng xác suất học từ nhãn chính nên không diễn giải được. Trên train, narrative của bộ chính nằm trong top-2 MiniLM ở 23,5% bài đã gán: đó gần như một phép đo khác.
