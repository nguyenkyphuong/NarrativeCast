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

**Lượt 1 thất bại** (`reports/tables/s6_trials.md`): 31 tổ hợp, không bộ nào có tiêu chí dương; chạy lại luật chọn theo thời gian cho ΔAP = −0,025 ở h = 28. Đếm cứng 336 ngày cũng không giúp.

**Chẩn đoán cần làm.** Hai cách giải thích khác nhau: (a) ngữ nghĩa không có tin; (b) có tin nhưng khoảng 160 nhãn dương không đủ để học thêm 2–12 hệ số. Tách bằng một bài toán phụ nhiều dữ liệu hơn: hồi quy Poisson số tác giả đã xác nhận trong [T, T+h) của **mọi** narrative trong kho (khoảng 9.000 hàng), so độ lệch (deviance) ngoài mẫu của TX với TX+S.

**Lượt 2: phần thêm ngữ nghĩa.** Nếu (b) đúng, tầng S là một cột duy nhất
δ_i(T) = log λ̂(T+X+S) − log λ̂(T+X),
với hai λ̂ là hai hồi quy Poisson cùng dữ liệu, cùng mức phạt, chỉ khác phần ngữ nghĩa. Vì trừ đi mô hình không có ngữ nghĩa, cột này không mang lợi ích của việc "học từ số đếm". Đối chứng phụ: thêm log λ̂(T+X) vào T+X.
