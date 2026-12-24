# S4 — Thiết kế: phát hiện và theo dõi narrative

Viết trước khi có điểm nào (24/12/2026). Mọi thay đổi sau khi thấy điểm được ghi ở mục 9, không sửa lùi các mục trên.

## 1. Bài toán của giai đoạn này

Tại mỗi thứ Hai T, từ văn bản đăng trước T, dựng kho G_T gồm các narrative có tâm, bán kính, ngày sinh, bằng chứng; gán văn bản 28 ngày qua; sinh tập ứng viên C_T. Ba khó khăn đo được ở S1, S3:
- bài gần nhất trong không gian embedding chỉ cùng mệnh đề 37%, nên gán hết mọi bài thì G2 trượt;
- k-means cho ARI giữa hai seed 0,41–0,51, dưới cổng 0,60;
- số bài tăng hàng chục lần theo thời gian, nên tham số tính theo số cụm hoặc số bài cố định sẽ lệch.

## 2. Cách làm được chọn: kho theo mật độ, bán kính cố định

**Không gian.** z = chuẩn hóa(x − μ), với μ là trung bình vector của bài đăng trước 03/04/2023 (origin đầu tiên), đóng băng mãi. Trên một cửa sổ train, cosine trung vị của cặp ngẫu nhiên giảm từ 0,72 xuống 0,01, nên ngưỡng có nghĩa hơn. Không dùng gì sau origin đầu tiên.

**Lọc bài có khẳng định.** Nhiều bài chỉ hỏi, chia sẻ link hoặc đáp cụt; chúng tạo ra cụm "topic" chứ không phải narrative. Một bộ dò tuyến tính (hồi quy logistic trên z) đoán bài có tự nêu một mệnh đề có lập trường hay không. Nhãn học do LLM gán và **chỉ lấy từ bài quý 1/2023**, trước mọi origin, nên bộ dò sạch với mọi T. Đây là cùng nguyên tắc với bộ lọc chủ đề S2: LLM gán nhãn quá khứ để dạy một mô hình nhỏ; LLM không quyết định việc gán hay gộp narrative.

**Bước hằng tuần tại T**, trên bài có khẳng định trong [T−28 ngày, T):
1. *Gán*: bài vào tâm gần nhất nếu cosine ≥ ρ và hơn tâm thứ hai ít nhất δ; không thì "chưa khớp".
2. *Cập nhật*: tâm nhích một phần η về trung bình của các **tác giả** được gán (mỗi tác giả một phiếu). Tâm không được trôi xa tâm lúc sinh quá một giới hạn; quá giới hạn thì đứng yên, và ý mới sẽ tự sinh phần tử mới.
3. *Nhập*: hai phần tử nhập khi tâm đủ gần **và** độ phủ hai chiều ≥ 0,30 (BERTilda, arXiv 2608.18101).
4. *Sinh*: trên phần chưa khớp, tìm đỉnh mật độ tính bằng số tác giả khác nhau trong bán kính ρ, dời đỉnh theo mean-shift tới khi đứng yên. Đỉnh thành phần tử mới khi đủ số tác giả tối thiểu và ≥ 3 thread. Số tác giả tối thiểu = max(5, tỉ lệ cố định × số tác giả của cửa sổ), để không lệch khi dữ liệu dày lên.
5. *Tách*: phần tử mới có ≥ 30% bài từng thuộc phần tử cũ i ở tuần trước, và tâm gần i, được ghi là tách từ i.
6. *Ngủ*: không có bài nào trong 28 ngày. Phần tử ngủ vẫn nhận bài và tự thức.

Mọi bước tất định: cùng đầu vào thì cùng đầu ra; hòa thì phá bằng mã nhỏ hơn.

**Vì sao cách này có cơ hội qua cổng.** Bán kính cố định cho phép từ chối (G2). Đỉnh mật độ là tính chất của dữ liệu, không phải của điểm khởi tạo (G3). Bán kính không phụ thuộc số bài nên không trôi theo khối lượng.

## 3. Đối chứng và phương án đã loại

| Cách | Vai trò |
|---|---|
| A. Gom lại mỗi tuần bằng k-means rồi nối với tuần trước | Đối chứng; cách phổ biến trong tài liệu |
| B. k-means khởi động ấm (phép thử S1) | Đối chứng |
| B+. Như B, tâm đầu lấy từ đồng thuận nhiều seed | Thử đồng thuận (hướng của TriTopic, arXiv 2602.19079) |
| **C. Kho theo mật độ (mục 2)** | Phương án chính dự kiến |

Cả bốn dùng chung không gian, bộ lọc khẳng định và luật từ chối (ρ, δ); số cụm của A, B, B+ đặt bằng số phần tử đang hoạt động của C. Khác biệt đo được vì thế đến từ cách tìm và giữ tâm.

Ablation nối (trên A): chỉ độ tương đồng, so với thêm độ phủ hai chiều.

**Đã loại:** HDBSCAN từng tuần (không giữ danh tính, nhạy với mật độ thay đổi; bản trực tuyến ở arXiv 2601.20680 giải quyết tốc độ chứ không phải danh tính); LLM gán từng bài (đã loại ở S1); tinh chỉnh embedding hoặc học phép chiếu trên nhãn cặp (nhãn trải tới 06/2025, rò rỉ vào origin train); reranker trên 432 nghìn bài (chỉ xét lại nếu C trượt G2).

## 4. Sáu định nghĩa còn hở, chốt tại đây

1. **Mẫu chỉnh và mẫu nghiệm thu.** Chỉnh trên origin 02/10/2023, 03/06/2024, 31/03/2025. Nghiệm thu trên origin 03/07/2023, 05/02/2024, 07/10/2024, 06/01/2025, 02/06/2025. Trượt thì sửa trên origin chỉnh, rồi nghiệm thu lại bằng bộ origin dự phòng 04/09/2023, 01/04/2024, 05/08/2024, 02/12/2024, 05/05/2025; mọi lần nghiệm thu đều được báo cáo. Trượt cả hai thì ghi là trượt, không hạ ngưỡng. Validation (07–12/2025) được chấm đúng một lần sau khi khóa, chỉ để báo cáo; không ai đọc nội dung và kết quả không quay lại sửa phương pháp. "Khóa định nghĩa" ở `01_problem.md` §2 nghĩa là: định nghĩa narrative và cách gán khóa ở cuối S4, trên train; validation chỉ chọn siêu tham số dự báo.
2. **G2 có hai mẫu.** (a) *Bài–mệnh đề*: 250 lượt gán, rút đều trên mọi lượt gán của các origin nghiệm thu, một nửa từ [T−28, T), một nửa từ [T, T+14) vì đó là phần tạo nhãn; loại bài đã dùng để viết mệnh đề. Đúng = bài khẳng định mệnh đề; lẫn lập trường = bài khẳng định điều ngược lại. (b) *Phần tử kho*: tới 150 phần tử đang hoạt động, chấm narrative, topic, hay cụm lẫn.
3. **ARI (G3).** Tính trên cùng tập bài và chỉ trên bài **cả hai bên cùng gán**. Báo kèm tỉ lệ gán của từng bên và tỉ lệ bài cả hai cùng gán trên bài ít nhất một bên gán. Vì bỏ bài chưa khớp có thể làm đẹp số, báo thêm ARI khi coi "chưa khớp" là một cụm. Giữa hai tuần: bài trong [T−28, T−7), gán bằng G_{T−7} và G_T. Giữa hai seed: bài trong [T−28, T).
   **"Seed" của phương pháp tất định.** C không có khởi tạo ngẫu nhiên, nên ARI giữa hai seed sẽ bằng 1 một cách vô nghĩa. Vì vậy với *mọi* phương pháp, mỗi seed còn bỏ ngẫu nhiên 10% tác giả khỏi việc học kho suốt lịch sử; bài của họ vẫn được gán khi chấm. Cổng G3 tính trên phép thử này.
4. **Độ phủ.** Phát hiện độc lập trên [T, T+14) bằng cùng bộ dò đỉnh, lấy 10 cụm đứng đầu theo số tác giả. *Phủ của kho*: cụm có tâm cách một phần tử của G_T không quá bán kính. *Phủ của ứng viên*: phần tử đó thuộc C_T; phần tử đang nổi bị loại đúng thiết kế nên đếm riêng. Cụm không phủ: "hoàn toàn mới" nếu trong [T−28, T) số tác giả quanh tâm nó dưới ngưỡng sinh, ngược lại "bị bỏ sót".
5. **ID và lịch sử.** Nhập: ID già hơn sống tiếp, ID kia trỏ vào nó. Tách: phần tử cũ giữ ID, phần mới nhận ID mới. Lịch sử 28 ngày (và dài hơn) tại T được **gán lại** bằng kho đóng băng tại T, cùng cây thước với tương lai [T, T+h); không kế thừa số đếm cũ. Nhờ vậy tăng trưởng không bị lẫn với việc tâm đổi, và bài nằm trong hai cửa sổ tuần không bị đếm hai lần.
6. **G5 ở S4.** So kho, lượt gán, C_T giữa hai lần dựng: dữ liệu đủ, và dữ liệu bị xóa hoặc xáo trộn từ T trở đi với bảng đơn vị và cache vector dựng lại nhất quán. Phải trùng từng bit. Đặc trưng và dự đoán được kiểm ở S5–S6.

## 5. Chống rò rỉ tương lai

- Mọi thứ học được: μ và bộ dò khẳng định chỉ từ trước origin đầu; tâm chỉ từ bài trước T. Kho tại T được tính tiến tuần tự, không bao giờ quay lại.
- Dữ liệu vào chỉ đi qua `corpus_window(..., end=T)`.
- Siêu tham số (ρ, δ, η...) chọn trên origin chỉnh, nên kết quả trên train là hồi cứu; validation và test sạch.
- LLM viết mệnh đề chỉ từ bằng chứng trước T, và chỉ để hiển thị, chấm điểm. Kho không đọc lại mệnh đề.
- Embedding ra đời 06/2025 có thể biết ngôn ngữ của giai đoạn train; chạy lại kho với MiniLM (2021) để xem kết luận có đổi không.

## 6. Cách đánh giá

- **Mệnh đề**: Claude viết từ tối đa 12 bài gần tâm nhất, mỗi tác giả một bài.
- **Chấm**: Codex và Gemini chấm mù, độc lập; bất đồng thì một phiên Claude sạch phân xử. Báo κ. Claude cũng là bên viết mệnh đề, nên báo riêng số chỉ tính theo hai bên kia. Chuẩn bị trang chấm khoảng 100 mục cho người.
- **Độ bất định**: bootstrap theo narrative (không theo bài, vì các bài cùng narrative phụ thuộc nhau).
- **So bốn cách** trên origin chỉnh: ARI hai seed, ARI hai tuần, tỉ lệ gán, độ đúng mệnh đề, tỉ lệ narrative thật.
- **Luật chọn**: trong các cách đạt cả G2 và G3 trên origin chỉnh, lấy cách có tỉ lệ gán cao nhất. Tỉ lệ gán không có cổng, nhưng phải báo cáo.

## 7. Tự phản biện

| Phản biện | Trả lời |
|---|---|
| Ngưỡng cao thì precision đẹp nhưng bỏ phần lớn bài | Đúng, đó là đánh đổi. Báo tỉ lệ gán cạnh mọi con số. Số đếm là của "bài diễn đạt rõ mệnh đề", không phải mọi bài liên quan |
| Tất định rồi khoe ổn định | Vì thế seed phải bỏ 10% tác giả (mục 4.3) |
| ARI chỉ trên bài cùng được gán là tự làm đẹp | Báo thêm tỉ lệ cùng gán và ARI có cụm "chưa khớp" |
| Mệnh đề viết rộng thì bài nào cũng khớp | Mẫu (b) chấm riêng: quá rộng là topic, tính trượt |
| Bộ dò khẳng định học từ quý 1/2023 sẽ cũ dần | Đo trên bài của origin chỉnh; câu hỏi "có nêu mệnh đề không" ít đổi hơn từ vựng chủ đề |
| Nhãn bộ dò đến từ LLM | Cùng tiền lệ với S2, chỉ hỏi về bài quá khứ, không hỏi về diễn biến sau đó |
| Narrative đổi cách nói bị đếm thiếu | Tâm nhích dần, và phần tử mới được ghi là tách; vẫn là giới hạn |

## 8. Sản phẩm

`src/narrativecast/narratives/` (không gian, bộ dò, kho, đối chứng, chấm), `data/processed/registry/` (snapshot theo tuần), bảng `reports/tables/s4_*.md`, hình dòng thời gian, test G5.

## 9. Thay đổi sau khi thấy điểm

Mọi số ở mục này đo trên ba origin **chỉnh**, do Claude chấm; không phải kết quả nghiệm thu.

1. **Câu mệnh đề phải là một mệnh đề đơn.** Câu ghép ("hữu ích cho X nhưng hỏng ở Y") làm bài đúng ý cũng bị tính là không khớp: trên cùng các cặp, độ đúng (cosine ≥ 0,60) tăng từ 0,61 lên 0,69.
2. **Đã thử và không giúp:** siết bộ dò mệnh đề từ 0,5 lên 0,8 hoặc 0,9 (0,68 và 0,67); viết 5 câu rồi chọn câu được bằng chứng đỡ nhiều nhất (0,60); Qwen3-Reranker-0.6B zero-shot với câu trích từ bài người viết (AUC 0,54, thua cosine 0,64); đầu phân loại trên embedding học từ nhãn cặp S3 (AUC 0,67).
3. **Siết bán kính thì đúng hơn nhưng cạn dữ liệu.** Cosine ≥ 0,75 cho độ đúng 0,84, nhưng ở bán kính 0,70 chỉ còn 1, 1 và 5 narrative đủ 5 tác giả, 3 thread trong 7 ngày: S5 sẽ gần như không có nhãn dương.
4. **Thêm bộ kiểm khi gán (thay đổi lớn nhất).** Qwen3-8B, trọng số mở, đóng băng, phát hành 04/2025, đọc bài cùng câu mệnh đề và cho P(S), P(O), P(D) từ logit. Trên 1.068 cặp đã có nhãn: AUC 0,84, so với 0,65 của cosine; ngưỡng 0,5 giữ 63% số cặp với độ đúng 0,84 (Qwen3-4B kém hơn: 0,74, đo với thứ tự câu hỏi cũ).
   - *Vì sao không vi phạm lệnh cấm LLM ở `01_problem.md` §3.* Lệnh cấm có hai lý do. (a) LLM có thể biết tương lai: mô hình này ra đời trước validation và test, cùng lập luận với embedding Qwen3; trên train nó là hồi cứu, giống embedding. (b) Chi phí và khó tái lập: trọng số khóa theo revision, không lấy mẫu ngẫu nhiên, mỗi cặp chỉ chấm một lần.
   - *Câu mệnh đề dùng khi gán cũng do Qwen3-8B viết*, một lần lúc narrative sinh ra, từ bằng chứng đăng trước T. Claude, Codex, Gemini chỉ chấm nghiệm thu, không có đầu ra nào đi vào kho.
   - *Tâm vẫn thuần hình học.* Bộ kiểm chỉ quyết định bài nào được đếm, không dời tâm, nên phép thử ổn định và G5 của kho không phụ thuộc GPU.
5. **Chọn câu:** viết 6 câu ngắn, chọn câu có P(S) trung bình trên bằng chứng cao nhất sau khi trừ một nửa P(S) trung bình trên bài nền cùng tuần, để tránh câu quá chung.
6. **Mỗi bài xét tối đa 3 narrative trong bán kính**, lấy narrative có P(S) cao nhất. Điều kiện cách biệt δ chỉ còn dùng khi học tâm.
7. **Bán kính 0,55, nhập ở 0,65**, bộ dò mệnh đề 0,5: nền rộng nhất đã thử mà vẫn ổn định (ARI hai seed 0,77–0,86 trên origin chỉnh, đo trước bộ kiểm).

8. **Mô hình kiểm là Qwen3-14B (nén 4-bit), không phải 8B.** Mục 4 dựa trên câu do Claude viết. Với câu do 8B viết và bài thật, 8B quá dễ dãi: trên mẫu chỉnh thứ hai (200 bài, ba bên chấm) chỉ 0,61 bài đúng mệnh đề, và điểm của nó gần như không xếp hạng được (AUC 0,66). 14B trên cùng 200 bài: AUC 0,81. Vì vậy 8B viết và chọn câu, 14B quyết định bài nào được đếm. 14B cũng phát hành 04/2025.
   - Giới hạn: 14B được chọn trên các bài 8B đã cho qua; bài 8B từ chối mà 14B nhận chỉ được kiểm từ mẫu chỉnh thứ ba.
9. **Ngưỡng đặt trên log-odds**, vì P(S) dồn sát 1.
10. **Narrative đang hoạt động cần ít nhất 5 tác giả đã xác nhận trong 28 ngày.** Dưới mức này là "mầm": vẫn theo dõi, không vào C_T. Lý do: định nghĩa ở `01_problem.md` §3 đòi nhiều tác giả độc lập, và phần tử ít người phần lớn bị chấm là topic. Cái giá: narrative bật lên từ dưới 5 tác giả sẽ không nằm trong C_T; tỉ lệ bỏ sót phải được báo cáo.
11. **Bên chấm Gemini** dùng `gemini-4-hydrogen` (High, tắt tìm kiếm) qua AI Studio, vì hạn mức Antigravity đã hết. Nhãn cuối của mọi mẫu từ đây là đa số của Codex, Gemini, Claude, cả ba đều chấm mù mọi mục (thay cho "Claude chỉ phân xử" ở mục 6); mục không có hai phiếu giống nhau tính là không đạt.
12. **Hệ số phạt câu quá chung nâng từ 0,5 lên 1,0; ngưỡng 24,5.** Mẫu chỉnh thứ ba (200 bài mới, ngưỡng 23): đúng mệnh đề 0,80 (KTC 0,72–0,88), narrative thật 0,77 (34/44). Các mục trượt là câu quá chung ("LLMs are good for some tasks but not all"). Với hệ số 1, tiêu chí là hiệu giữa mức đỡ của bằng chứng và của bài bất kỳ. Hệ số 1,5 bắt đầu chọn câu lệch ý nên không dùng. Ngưỡng 24,5 cho 0,84 trên chính mẫu đó. Kiểm lại bằng mẫu chỉnh thứ tư trước khi nghiệm thu.
13. **Mẫu chỉnh thứ tư và khóa cấu hình (24/12/2026, trước khi rút mẫu nghiệm thu).** 200 bài, 37 phần tử kho, câu mới, ngưỡng 24,5. Codex 0,87, Claude 0,82 cho bài đúng mệnh đề; cả hai cùng ý đúng 0,775 (KTC 0,64–0,89), bất đồng 14%. Narrative thật: Codex 0,95, Claude 0,81, cùng ý 0,81. Trái lập trường 0,005. Nâng ngưỡng lên 25,5–26 đưa mức cùng ý lên 0,81–0,85 nhưng C_T ở mốc 2025-03-31 giảm từ 11 còn 5–3, nên giữ 24,5. Rủi ro đã biết: bài đúng mệnh đề không có nhiều lề. **Từ đây không đổi câu, hệ số phạt, ngưỡng, mức 5 tác giả**, trừ khi nghiệm thu trượt.
14. **Cách tính nhãn khi nghiệm thu (đặt trước).** Codex và Claude chấm mù toàn bộ; Gemini chấm mù riêng các mục hai bên bất đồng, và không được báo đó là mục bất đồng. Nhãn cuối giống hệt đa số ba bên, vì khi hai bên đã cùng ý thì phiếu thứ ba không đổi được kết quả. Mục chưa có hai phiếu giống nhau tính là không đạt, nên số của hai bên là cận dưới. Nếu cận dưới đã đạt cổng thì kết luận đạt; nếu chưa, phải chờ phiếu Gemini, không đổi sang bên chấm khác.
   - Cái giá: không còn tỉ lệ riêng và κ của Gemini trên mẫu nghiệm thu; κ ba bên lấy từ mẫu chỉnh thứ hai và thứ ba.
   - Lý do: AI Studio hết lượt miễn phí sau khoảng 40 lô; Gemini web (Neon) trả lời được 1 lô rồi từ chối các lô sau bằng câu mẫu.
   - Từ mẫu chỉnh thứ tư, phiếu Gemini lấy từ `gemini-4-neon` (High, tắt tìm kiếm) qua AI Studio, vì `gemini-4-hydrogen` hết lượt. Một lô 9 mục được Neon chấm hai lần (web và AI Studio): giống nhau 7/9.
   - Kết quả mẫu chỉnh thứ tư khi đủ phiếu: đúng mệnh đề 0,800 (KTC 0,68–0,91), narrative thật 0,892 (33/37; KTC 0,77–0,98), trái lập trường 0,005. Đúng mệnh đề nằm ngay trên ngưỡng, nên nghiệm thu có thể trượt; cấu hình vẫn giữ như đã khóa.
15. **Nghiệm thu lần 1: trượt** (`reports/tables/s4_accept1.md`). Đúng mệnh đề 0,784 (KTC 0,74–0,85; cần 0,80); narrative thật 0,885, đạt; trái lập trường 0, đạt; ARI hai tuần 0,95, đạt; **ARI hai seed 0,56 (cần 0,60), trượt**. ARI đo sau bộ kiểm, là cách khắt khe hơn và đã định trước. Nguyên nhân thấy được: ý "AI giúp tăng năng suất" bị mỗi kho chia thành các câu gần nghĩa theo một cách khác. Từ đây năm mốc này không còn dùng để nghiệm thu. Sửa trên mốc chỉnh, rồi nghiệm thu đúng một lần nữa trên năm mốc dự phòng.
16. **Sửa khâu sinh và chọn câu mệnh đề (sau nghiệm thu lần 1).**
   - Chẩn đoán trên 450 bài có nhãn (mẫu chỉnh thứ tư và mẫu nghiệm thu lần 1, nay chuyển thành dữ liệu chỉnh): 25 trong khoảng 90 lỗi thuộc một câu, "AI can't replace human judgment in software development", trong khi bài của nhóm đó nói "AI viết code tệ, tốn công sửa". Câu mô tả sai nhóm. 170/200 lượt gán chỉ có một narrative đạt ngưỡng, nên đổi luật chọn giữa các narrative gần như không sửa được gì. Điểm 8B và khoảng cách tới tâm không tách được đúng/sai (AUC 0,59 và 0,51).
   - Sửa: Qwen3-14B viết thêm 6 câu theo lời nhắc yêu cầu nêu đúng điều tác giả nói, không suy ra bài học chung. Ứng viên = 3 câu 8B tốt nhất + 6 câu 14B. Chọn câu bằng **đúng thước dùng để gán**: tỉ lệ bài bằng chứng được 14B cho qua ngưỡng trừ tỉ lệ bài nền được cho qua. Vẫn chỉ dùng bài trước lúc narrative sinh ra.
   - Đã loại: gộp narrative gần nghĩa (mất thông tin, dễ thành làm đẹp ARI), hai bộ kiểm cùng đồng ý (điểm 8B không thêm thông tin), đa nhãn (phải đổi phép đo G3). Phản biện độc lập của GPT-6.2 (`docs/external/s4_stability_codex.md`) cũng ưu tiên sửa khâu sinh câu.
17. **Gán theo narrative gần nhất, 14B và 32B cùng kiểm (sau mẫu chỉnh thứ năm).**
   - Câu mới một mình không sửa được: trên tám mốc chỉnh, ARI hai seed 0,52; đúng mệnh đề 0,684 khi tính mục chưa phân xử là sai (250 bài).
   - Chẩn đoán: bất ổn đến từ luật "trong ba narrative gần nhất, lấy cái 14B cho điểm cao nhất". Hai câu gần nghĩa được điểm sát nhau, nên khác vài phần mười log-odds là đổi nhãn. Cùng dữ liệu, chỉ xét narrative gần nhất cho ARI 0,86.
   - Sửa (a): hình học chọn narrative (tâm gần nhất trong bán kính 0,55); mô hình chỉ quyết định bài có được đếm hay không.
   - Sửa (b): Qwen3-32B (trọng số 04/2025, 4-bit) chấm lại các bài 14B cho log-odds ≥ 22. Đếm bài khi tổng log-odds hai mô hình ≥ 38. Trên 1.048 bài có nhãn, AUC của 14B 0,74, 32B 0,78, tổng 0,79. Ngưỡng 38 cho đúng mệnh đề 0,87 trên các lượt gán-gần-nhất của mẫu cũ, giữ 76% lượt gán so với 14B một mình.
   - Kiểm trên mẫu chỉnh thứ sáu (250 bài, 94 phần tử kho, rút sau khi đổi): đúng mệnh đề 0,836 và narrative thật 0,766 khi mọi mục bất đồng bị tính là sai; sau khi Gemini phân xử là 0,888 và ít nhất 0,83 (lúc khóa còn hai lô nhỏ chưa về); ARI hai seed 0,87 (thấp nhất 0,78), hai tuần 0,98.
   - **Cái giá, phải nêu trong báo cáo**: ARI chỉ tính trên bài cả hai seed cùng gán, chiếm khoảng 30% số bài ít nhất một seed gán; tính cả bài chưa khớp thì ARI 0,40. Tỉ lệ bài được gán còn khoảng 9%, và số narrative ứng viên giảm.
   - Đã loại: hạ ngưỡng 14B (không đổi ARI), giữ ba narrative gần nhất và lấy cái gần nhất đạt ngưỡng (ARI 0,66, ít lề), 32B một mình (AUC thấp hơn tổng, và tốn gấp nhiều lần vì phải chấm mọi bài).
18. **Luật nghiệm thu lần 2, đặt trước khi rút mẫu.** Chỉ chạy một lần, trên năm mốc dự phòng (mục 1). Mẫu 400 lượt gán (thay vì 250, để khoảng tin cậy hẹp hơn) và tới 150 phần tử kho. Cách tính nhãn như mục 14, ngưỡng cổng giữ nguyên. Cấu hình khóa tại commit chứa dòng này. Điểm GPU của năm mốc này đã được chấm trước, nhưng chưa ai xem câu, bài hay chỉ số nào của chúng.
19. **Khóa kho và phép thử trên validation (ghi trước khi rút mẫu).** Sau nghiệm thu, kho được dựng một lần tới 14/12/2026 và mã băm của luật, kho, câu, điểm nằm ở `configs/s4_lock.json`; `Registry(after_dev=True)` từ chối chạy nếu khác. Mẫu validation: năm mốc 07/07, 04/08, 08/09, 06/10, 10/11/2025, 250 lượt gán, tới 100 phần tử kho; Codex và Claude chấm mù, mục bất đồng tính là không đạt. Chạy đúng một lần, chỉ để báo cáo, kết quả không quay lại sửa phương pháp. Người thiết kế chỉ xem số tổng.
   - *Ngoại lệ so với `01_problem.md` §2, phải khai*: điểm của hai mô hình mở cho giai đoạn test đã được tính trước lần chấm khóa, vì thuê GPU một lần. Chưa có thống kê nào theo narrative của phần đó được xem; đã thấy tổng số lượt sinh (435), số còn sống ở mốc cuối (122), số lượt sinh sau 07/2025 (148, gộp cả phần test) và số bài cần chấm. Từ đây tới lần chấm khóa không được in thống kê nào của phần từ 01/2026.
