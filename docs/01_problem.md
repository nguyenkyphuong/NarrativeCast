# S1 — Phát biểu bài toán

Nguồn trích theo `docs/01_literature.md`. Số liệu thử nghiệm: `reports/tables/s1_feasibility.md`.
Tham số đã khóa ở S4–S5 trên dữ liệu train, trước khi mở test. Luật ở §2, 4, 5, 8, 9 được **sửa ở S5** (lý do, số liệu và phương án đã loại: `05_design.md`).

## 0. Phạm vi: một cuộc tranh luận cụ thể

> **Tranh luận của cộng đồng Hacker News về việc dùng AI để viết phần mềm** (trợ lý và agent lập trình), từ 01/2023 đến 20/12/2026.

Không phải "AI" nói chung, cũng không phải "công nghệ". Ví dụ narrative: "AI giúp lập trình viên giỏi nhanh hơn", "code do AI sinh ra tạo nợ kỹ thuật", "AI làm mất việc của lập trình viên mới vào nghề", "dự án nguồn mở bị ngập đóng góp do AI viết".

**Câu hỏi nghiên cứu.** Vào mỗi thứ Hai, narrative nào trong cuộc tranh luận này, hiện chưa nổi bật, sẽ lọt vào nhóm nổi bật nhất trong 28 ngày tới (phụ: 7 và 14 ngày)? Biểu diễn ngữ nghĩa theo thời gian có giúp dự đoán tốt hơn chỉ dùng tần suất và tín hiệu xã hội không?

**Vì sao chủ đề này.** Hẹp nhưng đủ dày. Đếm trên cùng nguồn, văn bản nói về AI và:

| Chủ đề | 06/2024 | 06/2025 | 07/2026 |
|---|---|---|---|
| **viết phần mềm** | 3.231 | **7.820** | **12.534** |
| việc làm | 803 | 1.618 | 2.326 |
| bản quyền | 316 | 601 | 747 |
| giáo dục | 465 | 818 | 1.035 |
| năng lượng | 325 | 398 | 1.118 |

Đếm bằng từ khóa trên lời của tác giả, chưa qua bộ phân loại (`scripts/s1_probe/5_topic_volume.py`). Các chủ đề còn lại chỉ có khoảng 10–75 văn bản/ngày, quá mỏng khi chia cho hàng chục narrative và horizon 3 ngày. Số đếm 07/2026 thuộc giai đoạn test nhưng chỉ được dùng để biết chủ đề có đủ dày hay không; không nội dung, nhãn hay kết quả dự báo nào của giai đoạn này được xem. Ngoài ra, cộng đồng Hacker News chính là người trong cuộc của chủ đề này.

## 1. Dữ liệu vào

Văn bản d = (x, t, u, r): nội dung, thời điểm đăng (UTC), tác giả đã băm một chiều, thread gốc r. Gồm cả story và bình luận, vì lập luận nằm chủ yếu ở bình luận.

- **Lọc chủ đề**: hai vòng (`docs/02_data.md` §4). Vòng từ khóa đòi văn bản khớp cả nhóm từ "AI" và nhóm từ về phần mềm; danh sách ban đầu tổng quát, chỉ gồm từ có trước 2023, và nhóm "AI" tự mở rộng mỗi tháng từ thống kê của ba tháng trước. Vòng hai là bộ phân loại chỉ học nhãn trước kỳ. Danh sách soạn tay **không chứa** tên xuất hiện về sau ("vibe coding", "Claude Code"...), vì chọn từ khóa theo hiểu biết hiện tại là rò rỉ. Mỗi văn bản được xét theo chính nội dung của nó hoặc của tổ tiên đăng trước nó, không bao giờ theo phản hồi đăng sau.
- **Trường bị cấm**: `score`, `descendants`, `kids`, `dead`, `deleted`. Đây là giá trị tại lúc thu thập, không phải tại T.
- **Hạn chế**: nội dung, kể cả tiêu đề bài gốc, có thể đã bị sửa hoặc xóa sau khi đăng; kho dữ liệu không lưu lịch sử sửa.

## 2. Thời gian

- Origin T: 00:00 UTC mỗi thứ Hai. Hệ thống chỉ thấy văn bản có t < T.
- Cửa sổ quan sát W = 28 ngày (độ nhạy 14). Tiền lệ: DEEP cũng dùng 28 ngày.
- Horizon h ∈ {7, 14, 28} ngày; **h = 28 là chính** *(sửa ở S5)*. Cửa sổ tương lai là [T, T+h). Bỏ h = 3 vì chỉ có 48 nhãn dương trên train với sàn 3 người. Ở h = 28 số ca nổi lên không còn chạy theo lượng bài của cả chủ đề (tương quan −0,06, so với 0,38 ở h = 14). Việc chọn này làm sau khi đã thấy số liệu train, không phải đăng ký trước (`05_design.md` §13).

| Tập | Origin | Dùng để |
|---|---|---|
| Khởi động | 01–03/2023 | Khởi tạo kho narrative |
| Train | 04/2023 – 06/2025 | Học mô hình, thử thiết kế |
| Validation | 07/2025 – 12/2025 | Chấm một lần sau khi khóa (tag `s5-lock`); S6 không chọn gì theo nó |
| **Test (khóa)** | 05/01/2026 – 12/2026 | Chấm một lần: 50 / 49 / 47 origin cho h = 7 / 14 / 28 |

Được làm gì ở mỗi giai đoạn:

| | Khởi động, train (đến 06/2025) | Validation (07–12/2025) | Test (từ 01/2026) |
|---|---|---|---|
| Người thiết kế đọc nội dung, xem case | Có | Không, tới khi khóa định nghĩa và siêu tham số | Không, tới khi đã chấm test |
| Tính đặc trưng, nhãn bằng mã | Có | Có | Chỉ trong lần chấm khóa |
| Chọn tham số, ngưỡng, mô hình | Có | Không *(siết ở S5; trước đó cho chọn siêu tham số)* | Không |
| LLM viết câu mệnh đề, chấm chất lượng | Có | Có, chỉ từ bằng chứng đăng trước T; kết quả không quay lại sửa phương pháp | Như validation, sau khi khóa |
| Mô hình mở đóng băng, phát hành trước 07/2025, đặt câu và kiểm bài khi gán (§3) | Có (hồi cứu, như embedding) | Có, tính bằng mã | Điểm đã tính một lần sau khi khóa kho (`04_design.md` §9.19); không xem thống kê nào tới lần chấm khóa |
| LLM gán nhãn chủ đề cho bộ lọc | Có | Đã làm, chỉ để học mô hình lọc kỳ 2026-01 | Không; trừ mẫu chấm mù để báo cáo sau khi khóa |

Nhãn của origin T chỉ được dùng để train tại T' khi T + h ≤ T'. Origin có nhãn vắt qua ranh giới tập bị loại khi chọn thiết kế và siêu tham số ở tập trước; khi cuốn chiếu sang tập sau, nó được học kể từ lúc nhãn chín. Trong test, mô hình được cập nhật cuốn chiếu theo đúng luật này; thiết kế và siêu tham số giữ nguyên.

## 3. Narrative

**Định nghĩa.** Narrative là một **mệnh đề có lập trường** về đối tượng trong phạm vi, được **nhiều tác giả độc lập lặp lại** qua thời gian. Bộ ba: (đối tượng, mệnh đề, lập trường).

- "AI viết code" là **topic**. "Code do AI sinh ra làm tăng nợ kỹ thuật" là **narrative**. Ý ngược lại là narrative khác.
- Cơ sở: SemEval-2025 Task 10 coi narrative là tầng mịn hơn topic; Upravitelev và cs. (2026) coi là khuôn diễn giải lặp lại; Chua và cs. (2026) dùng cặp thực thể–đánh giá vì embedding chỉ bắt nghĩa bề mặt.

**Cách đo.** Tại T, kho narrative G_T gồm các phần tử i = (tâm ngữ nghĩa c_i, bán kính ρ_i, câu mệnh đề, văn bản làm bằng chứng, ngày sinh). Kho **bền vững**: tuần sau thừa hưởng tuần trước, cập nhật chậm, cho phép sinh, ngủ, tách, nhập. Khi **học tâm**, văn bản vào phần tử gần nhất nếu độ tương đồng đạt ρ và cách biệt đủ với tâm thứ hai. Khi **đếm**, chỉ xét phần tử có tâm gần nhất trong bán kính ρ; văn bản được đếm nếu hai mô hình kiểm (Qwen3-14B và 32B) cùng cho rằng nó khẳng định câu mệnh đề, theo tổng log-odds; nếu không thì là **"chưa khớp"** *(sửa ở S4, xem dưới)*.

**Vì sao kho bền vững.** Gom lại từ đầu mỗi tuần không đủ ổn định: ARI giữa hai seed chỉ 0,25–0,37 trong phép thử. Kho bền vững bản thử ở S1 đạt khoảng 0,92 giữa hai tuần nhưng chỉ 0,41–0,51 giữa hai seed. Bản cuối của S4 (mật độ, tất định) đạt 0,99 và 0,80 ở lần nghiệm thu 2, tính trên bài cả hai bên cùng gán; giữa hai seed phần cùng gán chỉ khoảng 0,32 (`reports/tables/s4_accept2.md`).

**LLM.** Các mô hình có thể đã biết tương lai (Claude, GPT, Gemini) chỉ được chấm chất lượng; đầu ra của chúng **không** vào kho, đặc trưng hay nhãn (Zhang & Stadie 2026).

**Ngoại lệ, thêm ở S4 sau khi thấy điểm trên origin chỉnh.** Một mô hình mở, đóng băng theo revision và phát hành **trước 07/2025** (Qwen3, 04/2025: bản 8B, 14B, 32B) được đặt câu mệnh đề lúc narrative sinh ra (8B và 14B viết, 14B chọn) và kiểm bài có khẳng định câu đó không (14B lọc trước, 32B chấm lại). Lý do: chỉ dùng khoảng cách embedding thì không tách được bài đúng mệnh đề (AUC khoảng 0,65, so với 0,8 trở lên của bộ kiểm). Mô hình ra đời trước validation và test nên không thể biết diễn biến ở hai tập đó. Trên train nó là hồi cứu, giống embedding Qwen3, nên kết quả train không được coi là bằng chứng dự báo. Hệ quả phải khai rõ: đầu ra của mô hình này **có** quyết định số đếm, tức có vào đặc trưng và nhãn. Chi tiết: `04_design.md` §9.

**Đã loại:** topic LDA hoặc từ khóa (không có lập trường); danh mục narrative soạn tay (thiên lệch nhìn lại); gom cụm toàn bộ dữ liệu một lần (rò rỉ); LLM thương mại gán từng văn bản (có thể biết tương lai, khó tái lập).

## 4. Mức nổi bật

**A_i(a, b)** = số **tác giả khác nhau** có ít nhất một văn bản thuộc narrative i trong [a, b).
Đếm tác giả thay vì bình luận để một thread dài hoặc một người nói nhiều không tạo ra "xu hướng".

Narrative **nổi bật** trong [a, b) nếu đồng thời:
1. có **ít hơn K = 5** narrative có nhiều tác giả hơn hẳn nó (độ nhạy K = 10);
2. đạt sàn (tác giả / thread) theo độ dài cửa sổ: **4/3** ở 7 ngày, **5/3** ở 14 và 28 ngày.

Narrative hòa nhau cùng được tính. Luật cũ phân xử hòa bằng mức quá khứ nên tặng điểm cho baseline "mức hiện tại".

**Đã loại:** điểm vote (không có mốc thời gian); số bình luận thô (phụ thuộc trong thread); ngưỡng tuyệt đối (số bài đúng chủ đề tăng nhiều lần theo năm: tới 20/12, năm 2026 gấp hơn 7 lần cả năm 2024; đây là số đếm gộp, không phải kết quả dự báo).

## 5. Ứng viên, nhãn và đầu ra

**Ứng viên** C_T = {i ∈ G_T : có ít nhất **2 tác giả** khẳng định trong 28 ngày qua và **chưa** nổi bật trong 28 ngày qua} *(sửa ở S5; mức 5 tác giả của S4 loại gần hết ứng viên)*. Phần tử 2–4 tác giả gọi là "mới nhú", từ 5 là "đang hoạt động". Loại narrative đang nổi bật để mô hình không được điểm nhờ đoán "cái đang nổi sẽ còn nổi". Dùng 28 ngày thay vì 7 ngày để không ưu tiên những narrative vừa tụt hạng ngẫu nhiên.

**Nhãn chính (emergence)**
y_i(T, h) = 1 nếu i ∈ C_T và i nổi bật trong [T, T+h); ngược lại 0.

**Nhãn phụ, khai báo trước**
- *Emergence chặt*: y = 1 và số tác giả ≥ 1,5 lần kỳ vọng khi thị phần không đổi, với kỳ vọng tính trên các cửa sổ cùng độ dài h. Loại trường hợp chỉ nhích hạng.
- *Burst*: tăng bất thường so với chính nó theo mô hình beta-binomial. Chỉ để phân tích.

**Đầu ra tại T:** với mỗi h, danh sách Top-5 ứng viên kèm câu mệnh đề, bằng chứng, xác suất p̂_i(T, h) đã hiệu chuẩn. Phiếu dự đoán được ghi file kèm mã băm trước khi tính nhãn, theo tinh thần *Sealed bets*.

**Kiểm chứng.** Tâm, bán kính, câu mệnh đề và bộ kiểm được **đóng băng tại T**; văn bản tương lai được gán bằng đúng luật đó rồi đếm. Vì vậy nhãn là phép tính xác định, không cần phán xét sau. Thiên lệch có thể có: narrative đổi cách diễn đạt bị đếm thiếu. Kiểm tra bằng bộ gán thứ hai (mô hình embedding khác) và mẫu gán nhãn độc lập.

**Đã loại:** hồi quy số lượng tương lai (không trực tiếp trả lời "có nổi bật không"); nhãn v1 "vượt ngưỡng cũ + kiểm định nhị thức": vượt ngưỡng cũ không đồng nghĩa lọt Top-K tương lai, và kiểm định giả định bình luận độc lập là sai.

## 6. Narrative chưa xuất hiện

Hệ thống **không** đoán nội dung của narrative chưa có văn bản nào; đoán như vậy không kiểm chứng được một cách công bằng. Thay vào đó:
- vùng "chưa khớp" sinh phần tử mới mỗi tuần; phần tử đạt 2 tác giả là ứng viên ngay;
- báo cáo **độ phủ ứng viên**: chạy phát hiện độc lập trên cửa sổ tương lai (chỉ để chấm), rồi tính tỉ lệ narrative nổi bật nằm ngoài G_T, tách "hoàn toàn mới" và "có từ trước nhưng bị bỏ sót".

## 7. Mô hình và so sánh

Mỗi dòng dữ liệu là (i, T); một bộ phân loại cho mỗi h. Ba tầng đặc trưng lồng nhau, **cùng bộ học và cùng ngân sách tinh chỉnh**:

| Tầng | Đặc trưng |
|---|---|
| **T** – thời gian | mức, đà, gia tốc, tuổi, thứ hạng, khoảng cách tới hạng K, độ biến động |
| **T+X** – thêm xã hội | tác giả mới, số thread, độ tập trung theo thread và tác giả |
| **T+X+S** – thêm ngữ nghĩa (*NarrativeCast*) | lan tỏa ngữ nghĩa qua các thread; đà của láng giềng ngữ nghĩa; độ mới so với kho cũ; biến động lập trường; độ trôi và độ gắn kết |

Bộ học: hồi quy logistic có phạt (dùng cho H1) và gradient boosting (phụ); chọn trên train.

**Baseline** (đơn giản đến mạnh): tỉ lệ nền → mức 28 ngày → mức h ngày gần nhất → đà → quay về trung bình / EWMA → Poisson–Gamma → điểm kiểu BERTrend → logistic tầng T → boosting tầng T → TabPFN tầng T → Chronos-2 zero-shot. Chronos-2 cho phân vị theo ngày, không cho phân phối đồng thời của thứ hạng, nên chỉ dùng tổng dự báo làm **điểm xếp hạng** rồi hiệu chuẩn.

## 8. Đánh giá

- **Chỉ số chính**: Average Precision ở h = 28, gộp mọi dòng test. Lý do: người dùng xem một danh sách ngắn, nên cần chính xác ở đầu danh sách. *Không* viện dẫn "dữ liệu lệch thì AUPRC tốt hơn", vì McDermott và cs. (2024) đã bác bỏ.
- **Phụ**: AUROC, Precision@5, Brier skill so với tỉ lệ nền, biểu đồ hiệu chuẩn; kết quả ở h = 7 và 14.
- **Giả thuyết chính H1**: AP(T+X+S) > AP(T+X) ở h = 28, bộ học logistic. Đạt khi KTC 95% của chênh ghép cặp nằm hẳn trên 0 ở cả khối 4 và 8 tuần (`05_design.md` §15). Chỉ một phép kiểm định chính. Luôn báo kèm chênh so với "quay về trung bình".
- **Đối chứng hiệu chuẩn**: mọi tầng và mọi baseline được hiệu chuẩn bằng cùng một quy trình, để cải thiện Brier không bị nhầm là công của ngữ nghĩa (Lin và cs. 2026).
- **Trôi tỉ lệ nền**: báo cáo số ca dương và tỉ lệ nền theo từng tháng của test.
- **Ablation khâu theo dõi**: nối bằng độ tương đồng đơn thuần so với độ tương đồng + độ phủ hai chiều (BERTilda).
- **Độ bất định**: bootstrap ghép cặp theo khối tuần (giữ nguyên mọi ứng viên của một tuần; khối 4 tuần, độ nhạy 2 và 8). Các so sánh phụ hiệu chỉnh Holm.
- **Lực thống kê**: test chỉ có 47 thời điểm ở h = 28, khoảng 12 giai đoạn không chồng nhau, dù có hàng nghìn dòng. S5 phải ước lượng mức chênh nhỏ nhất phát hiện được (MDE, lực 80%) trên dữ liệu phát triển và công bố **trước** khi mở test. Nếu H1 không đạt ý nghĩa, báo cáo khoảng tin cậy và MDE, không kết luận "không có tác dụng".

## 9. Cổng chất lượng: đủ tốt mới được dự báo

Không qua cổng thì sửa ở giai đoạn đó, không đi tiếp. Ngưỡng là lựa chọn của nhóm, đặt trước khi đo; mọi lần sửa ngưỡng phải ghi vào DECISIONS.md.

| Cổng | Điều kiện | Giai đoạn |
|---|---|---|
| **G1 Dữ liệu** | Không thiếu ngày nào; bộ lọc chủ đề có precision ≥ 0,80 và recall cao hơn bộ lọc đầu (đổi ở S3, trước khi đo; ngưỡng ban đầu là precision ≥ 0,85) | S2 |
| **G2 Narrative** | Văn bản khớp đúng mệnh đề ≥ 0,80; lẫn lập trường ≤ 0,15; ít nhất 80% phần tử của kho là narrative thật, không phải topic | S4 |
| **G3 Ổn định** | ARI giữa hai tuần ≥ 0,80 và giữa hai seed ≥ 0,60; tính trên bài cả hai bên cùng gán, mỗi seed bỏ ngẫu nhiên 10% tác giả (`04_design.md` §4.3) | S4 |
| **G4 Tín hiệu** *(bản đầu)* | Số nhãn dương ≥ 3 lần mô phỏng "thị phần không đổi"; tầng T hơn tỉ lệ nền. **Điều kiện đầu trượt** với mọi luật (tỉ số 0,9–1,1): số chỗ trong top K bị chặn nên cấy tăng thật gấp 6 lần cũng chỉ cho 1,1–2,5 | S5 |
| **G4 sửa** *(đặt trước validation)* | (a) ≥50 nhãn dương train mỗi h; (b) trên validation, logistic T hơn tỉ lệ nền ở h = 28, KTC 95% trên 0 với cả khối 4 và 8 tuần; (c) xáo nhãn trong tuần, p < 0,05 | S5 |
| **G5 Chống rò rỉ** | Xóa hoặc xáo trộn mọi dữ liệu từ T trở đi thì kho, đặc trưng và dự đoán tại T không đổi một bit | S4–S6 |

**Bằng chứng ban đầu (S1, luật cũ, chỉ để biết bài toán có tín hiệu):** trên narrative thô, K = 10, hồi quy logistic chỉ dùng tần suất đạt AP 0,33 / 0,35 / 0,43 ở h = 3 / 7 / 14, so với tỉ lệ nền 0,066 / 0,044 / 0,039. Bài toán có tín hiệu. Ba phép đo thô về ngữ nghĩa (độ gắn kết trước và sau, độ trôi) **chưa** cho thấy lợi ích; đó là câu hỏi mà đồ án phải trả lời, không phải điều được giả định.

## 10. Rủi ro đã biết

| Rủi ro | Xử lý |
|---|---|
| Ngữ nghĩa vừa tạo nhãn vừa làm đặc trưng, nên có thể thắng "ảo" | Chấm lại H1 bằng nhãn từ bộ gán độc lập |
| Embedding biết trước ngôn ngữ của giai đoạn train | Mô hình chính phát hành trước 01/01/2026; chạy lại với mô hình 2021 (MiniLM). Bảo đảm chỉ áp dụng cho test, không cho train |
| Hồi quy về trung bình | Baseline riêng, mô phỏng null |
| Hacker News không đại diện cho mọi lập trình viên | Giới hạn kết luận trong cộng đồng này |
| Test ngắn | Báo cáo MDE; S2 xem xét nối thêm dữ liệu 08–12/2026, quyết định trước khi xem kết quả |
