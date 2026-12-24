# S2 — Dữ liệu

Chạy lại từ đầu: `make data` (chạy tiếp được nếu bị ngắt). Huấn luyện trên GPU không tất định từng bit; nếu bộ lọc chạy lại lệch bản đã chốt dù một quyết định, bước đánh giá cuối giữ bảng cũ và báo rõ, vì phải rút mẫu kiểm tra mới mới đo được. Số liệu đầy đủ: `reports/tables/s2_data_quality.md`.

**Thuật ngữ.** *Precision*: tỉ lệ bài được giữ thật sự đúng chủ đề. *Recall*: tỉ lệ bài đúng chủ đề được giữ lại. *AP* (average precision): chất lượng xếp hạng trên mọi ngưỡng, 1 là hoàn hảo. *AUC*: xác suất một bài đúng được xếp trên một bài sai. *κ* (Cohen's kappa): mức đồng thuận sau khi trừ phần trùng ngẫu nhiên. *KTC*: khoảng tin cậy 95%. *Origin*: một thời điểm T mà từ đó đưa ra dự báo. *G1*: cổng chất lượng dữ liệu, phải qua mới sang giai đoạn sau. *Kỳ*: khoảng thời gian dùng chung một mô hình lọc.

## 1. Nguồn và điều khoản

| Phần | Nguồn | Thời gian |
|---|---|---|
| Chính | [`open-index/hacker-news`](https://huggingface.co/datasets/open-index/hacker-news), revision `c54ced5`, giấy phép ghi trên thẻ: ODC-BY | 12/2022 – 21/08/2026 |
| Nối dài | [API chính thức của Hacker News](https://github.com/HackerNews/API) | 22/08 – 20/12/2026 |
| Vá lỗ | API chính thức | 4 dải id thiếu (mục 3) |

- Kho Hugging Face là bản sao của chính API này (qua ClickHouse), nên phần nối dài **không đổi nguồn**. Tài liệu API ghi "There is currently no rate limit".
- `configs/data_manifest.json` ghi revision, số dòng và mã băm từng file. File từ Hugging Face được đối chiếu SHA-256 lúc tải.
- 12/2022 là tháng đệm: để tìm bài gốc của các bình luận đầu 2023 và góp số đếm từ vựng cho các tháng đầu 2023.

**Vì sao nối tới 20/12/2026.** Tập test chỉ có khoảng 32 tuần là điểm yếu đã ghi ở S1. Nối thêm nâng lên **50 / 50 / 49 origin** cho h = 3 / 7 / 14. Quyết định này đưa ra khi chưa ai xem nội dung hay kết quả nào của 2026. Mốc dừng là 00:00 UTC thứ Hai 21/12/2026, và không kéo dài thêm nữa.

## 2. Đạo đức và quyền riêng tư

- Tên người dùng được băm HMAC-SHA256 **trước khi ghi đĩa**; khóa nằm ở `data/.author_key`, không commit.
- Liên kết, email và `@tên` trong nội dung được che.
- Không commit nội dung bài. Repo chỉ chứa id, nhãn chủ đề và số liệu gộp. Trích dẫn trong báo cáo phải được diễn đạt lại.
- **Văn bản có gửi ra dịch vụ ngoài** để gán nhãn và tính toán: các mô hình ngôn ngữ của OpenAI, Google, Anthropic (nhãn chủ đề, nhãn cặp) và máy thuê Google Colab, Kaggle (huấn luyện, chấm, nhúng). Chỉ gửi nội dung vốn đã công khai, sau khi che liên kết, email và `@tên`; không gửi tác giả, giờ đăng hay id thật cho bên gán nhãn; máy thuê nhận số thứ tự thay cho id (việc lọc có kèm giờ đăng, việc nhúng chỉ kèm tháng). Dataset trên Kaggle ở chế độ riêng tư. Phần gửi lên máy thuê gồm cả bài sau 06/2025, chỉ để mô hình xử lý tự động.
- Hạn chế: nội dung công khai vẫn có thể tìm ngược ra tác giả bằng công cụ tìm kiếm, nên đây là **giả danh**, không phải ẩn danh tuyệt đối.

## 3. Làm sạch, và những lỗi dữ liệu đã phát hiện

| Vấn đề | Quy mô | Xử lý |
|---|---|---|
| Dải id bị thiếu trong cả hai kho | 3 dải × 10.001 id (28–29/03, 12–13/06, 20–21/11/2023) và 97 id (22/12/2025) | Tải bù từ API chính thức |
| Hai khoảng trống id còn lại (254 và 321 id) | 15/03/2024 và 25/05/2026 | Không phải thiếu: là các lựa chọn của bài bình chọn (`pollopt`) |
| Hacker News đổi giờ đăng khi đẩy bài lại lên trang chủ | 39 bài lệch > 4 giờ (khoảng 51 bài có vẻ bị đẩy lại nhưng lệch dưới 4 giờ được giữ nguyên) | id tăng theo thứ tự tạo: bài lệch quá 4 giờ so với trung vị giờ của 20 id **liền trước** được trả về trung vị đó. Chỉ nhìn quá khứ. Ngưỡng thấp hơn sẽ kéo nhầm các bài đăng sau những lần HN sập về trước lúc sập (khoảng 284 bài nếu đặt ngưỡng 10 phút) |
| Bình luận bị chuyển sang thread mở **sau** nó | 3.561 | Xóa liên kết ngay ở bảng đã làm sạch (`parent` = 0), vì lúc đăng chưa có thread đó; mọi khâu sau chỉ thấy cha có id nhỏ hơn con |
| Đoạn trích lời người khác (`> ...`) | – | Tách sang cột `quote`, để không gán lập trường của người bị trích cho người viết |
| Bản lặp nguyên văn của cùng tác giả | – | Giữ bản đầu tiên |

`score`, `descendants`, `kids` không bao giờ được tải. `dead`, `deleted` nằm riêng ở `data/audit/`, chỉ khâu kiểm toán đọc.


## 4. Lọc chủ đề "AI trong lập trình"

Định nghĩa nhãn: `docs/02_codebook_topic.md`. Bộ lọc chạy hai vòng, cả hai chỉ đọc **bài đó và các bài tổ tiên** (bài cha, tiêu đề bài gốc), không đọc bài trả lời đến sau.

1. **Vòng ứng viên (regex).** Bài có từ về AI và có từ về lập trình. Danh sách từ AI ban đầu chỉ gồm tên có trước 2023. Mỗi tháng nó tự mở rộng bằng thống kê của 3 tháng *trước*. Một từ được thêm khi có mặt ở ≥ 300 bài, và ≥ 40% số bài đó cũng chứa một từ AI gốc. Số đếm theo tháng bỏ các từ dưới 5 bài; tháng đệm 12/2022 cũng góp số đếm. Nhóm từ về lập trình gồm từ chung (code, programming, bug...) và từ kỹ thuật phổ thông có từ trước 2023 (tên ngôn ngữ, SQL, regex, API, bash...); nhóm sau được thêm ngày 23/12/2026 vì vòng từ khóa cũ để sót quá mức 10% đã ghi trước. Kết quả: 1.878.540 ứng viên (trước đó 1.401.254).
2. **Vòng phân loại.** Bốn thành phần chấm mỗi ứng viên: DeBERTa-v3-large, RoBERTa-large, MPNet (cả ba được tinh chỉnh) và TF-IDF + hồi quy logistic. Ba mô hình nền đều phát hành trước 2023. Mô hình được **cập nhật theo kỳ**: 04/2023, 07/2023, rồi mỗi 6 tháng. Từ 04/2023, tháng m được chấm bằng mô hình chỉ học nhãn của bài đăng trước kỳ chứa m; ba tháng khởi động 01–03/2023 dùng mô hình 04/2023 nên không được làm mốc dự báo. Hồi quy logistic học trên nhãn giữ lại của quá khứ (tách theo thread) ghép bốn điểm thành xác suất. Bài được giữ khi xác suất ≥ 0,5; ngưỡng này giống nhau ở mọi kỳ. Test tự động chứng minh việc xóa mọi nhãn sau một mốc không làm đổi dữ liệu học của các kỳ trước mốc đó.

Nhãn huấn luyện gồm 35.967 bài, do Codex, Gemini và Claude gán theo codebook. Đồng thuận trên các bài chung: Codex–Gemini κ = 0,90 (300 bài, đợt đầu) và 0,82 (200 bài, đợt p6); Codex–Claude κ = 0,89 (350 bài, đợt p5) và 0,84 (500 bài, đợt cuối p7). Khung, tầng, seed và bên gán của từng đợt: `scripts/s2_label_batches/README.md`. Repo chỉ chứa id và nhãn (`configs/topic_labels.csv`). Trọng số nhãn khi ghép điểm (`fit_weight`) được chỉnh để tổng mỗi ô kỳ × nhóm ứng viên bằng số ứng viên thật, vì các đợt nhãn cũ có khung chồng nhau.

**Vì sao đổi bộ lọc.** Bộ lọc đầu tiên (MiniLM + DistilRoBERTa, 20.777 nhãn, ngưỡng 0,752) đạt precision 0,905 nhưng recall chỉ 0,384 (mẫu eval3), và recall trôi theo thời gian: 0,60 đầu 2024, 0,27 đầu 2025. Trôi như vậy làm méo chính tín hiệu tăng trưởng mà đề tài cần dự báo. Trước khi thử cách mới, luật chọn được ghi vào `docs/DECISIONS.md`. Khi đó chưa có kết quả dự báo nào.

**So các cách lọc** (học nhãn trước kỳ, chấm nhãn của kỳ kế tiếp; 4.827 bài 04/2023–06/2025; chênh AP so với bộ lọc đầu, bootstrap theo thread; `reports/tables/s2_filter_compare.md`):

| Cách lọc | AP | KTC 95% của chênh AP | Recall khi precision 0,85 / 0,90 |
|---|---|---|---|
| Bộ lọc đầu tiên | 0,791 | – | 0,51 / 0,40 |
| TF-IDF đứng riêng | 0,751 | −0,068 đến −0,013 | 0,48 / 0,30 |
| MiniLM, nhãn mới | 0,798 | −0,012 đến +0,027 | 0,53 / 0,40 |
| DistilRoBERTa, nhãn mới | 0,840 | +0,032 đến +0,067 | 0,67 / 0,56 |
| DeBERTa-v3-base | 0,853 | +0,040 đến +0,084 | 0,64 / 0,54 |
| MPNet | 0,867 | +0,055 đến +0,097 | 0,69 / 0,64 |
| RoBERTa-large | 0,882 | +0,063 đến +0,115 | 0,69 / 0,63 |
| DeBERTa-v3-large | 0,890 | +0,072 đến +0,125 | 0,77 / 0,70 |
| MPNet + RoBERTa-large + TF-IDF (bản trước) | 0,893 | +0,081 đến +0,124 | 0,73 / 0,69 |
| Bản trước + DeBERTa-v3-base | 0,896 | +0,084 đến +0,125 | 0,74 / 0,69 |
| **Bản trước + DeBERTa-v3-large (chọn)** | **0,904** | **+0,091 đến +0,133** | **0,76 / 0,69** |

DeBERTa-v3-large được thêm theo luật ghi trước khi có số: AP tăng ít nhất 0,01 và KTC của mức tăng không chứa 0. Mức tăng là 0,0103 (KTC +0,004 đến +0,017), tức chỉ vừa qua ngưỡng. Số ở bảng này hơi lạc quan với cách được chọn, vì nó là cách tốt nhất trong nhiều cách; con số để báo cáo là mẫu độc lập dưới đây.

**Vì sao ngưỡng 0,5.** Khi chọn ngưỡng (bộ ba thành phần), ngưỡng 0,5 / 0,6 / 0,7 cho precision 0,81 / 0,83 / 0,85 và recall 0,78 / 0,76 / 0,73, tức F1 gần như bằng nhau. Ngưỡng 0,5 được chọn sau khi xem kết quả của bộ lọc đầu trên eval3, ghi lại trước khi thử các cách lọc mới, giữ nhiều bài nhất, và không đổi sau khi thấy mẫu eval4 hay eval5. `data/interim/topic_scores` lưu điểm từng bài, nên giai đoạn sau có thể thử độ nhạy với ngưỡng chặt hơn mà không phải lọc hay nhúng lại.

**Cổng G1: con số độc lập** (`reports/tables/s2_topic_filter.md`)

Mẫu eval5 được rút mới từ bộ lọc hiện tại: 400 bài được giữ và 800 bài bị loại, giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện, eval3, eval4 và các mẫu ngoài ứng viên. Ba họ mô hình (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ; nhãn cuối theo đa số.

| | Giá trị | KTC 95% |
|---|---|---|
| **Precision** | **0,865** | 0,828–0,895 (Wilson) |
| **Recall trong tập ứng viên** | **0,786** | 0,733–0,841 (bootstrap phân tầng) |
| Precision nếu chỉ theo từng bên (Claude / Gemini / Codex) | 0,86 / 0,82 / 0,90 | |
| κ Claude–Gemini / Claude–Codex / Gemini–Codex | 0,92 / 0,88 / 0,87 | |

Cổng (precision ≥ 0,80 và recall cao hơn bộ lọc đầu tiên) **đạt**.

**So với bản trước** (ba thành phần, mẫu eval4 gồm 900 bài): precision 0,890 (0,850–0,921), recall trong ứng viên 0,769 (0,718–0,824). Hai mẫu khác nhau và tập ứng viên mới rộng hơn khoảng 44% trong giai đoạn đo (34% trên cả 48 tháng), nên hai cặp số này không so trực tiếp được; khoảng tin cậy của chúng chồng lên nhau.

Theo kỳ, precision là 0,80; 0,90; 0,83; 0,81; 0,90 và recall là 0,76; 0,84; 0,78; 0,73; 0,80 (từ 04/2023 đến 01/2025). Mỗi kỳ chỉ có 51–176 bài được giữ nên các số này còn dao động, nhưng recall các kỳ nằm trong 0,73–0,84 và không thấy xu hướng giảm như bộ lọc đầu.

**Người kiểm chứng** (đo trên hai bộ lọc trước, chưa lặp lại trên eval5). Trên mẫu eval3 của bộ lọc đầu, một người chấm mù 80 bài (`reports/tables/s2_human.md`): khớp đa số AI 75/80 bài, κ = 0,87 (KTC 95% 0,76–0,97). Trên mẫu eval4 của bản ba thành phần, cùng người đó chấm mù 80 bài khác (`reports/tables/s2_human_eval4.md`): khớp 72/80 bài, κ = 0,79 (KTC 95% 0,64–0,92). Precision của bộ lọc theo nhãn người là 45/50 = 0,90 (0,79–0,96), sát mức 0,890 tính theo nhãn AI trên eval4.

Tám bài lệch ở eval4: sáu bài người chọn đúng chủ đề còn đa số AI chọn ngoài, hai bài ngược lại. Năm trong tám bài được người chấm ghi "không chắc"; trên 66 bài chắc chắn, hai bên khớp 63 bài. Phần lớn là bài ở ranh giới, ví dụ câu đáp không nhắc AI trong một thread có bàn về AI. Người chấm chọn rộng hơn AI một chút, nên recall theo chuẩn của người có thể thấp hơn mức đo bằng nhãn AI; 30 bài bị loại là quá ít để ước lượng. Không nhãn, ngưỡng hay mô hình nào được sửa *dựa trên* lượt chấm này; bản bốn thành phần sau đó đến từ phép đo bài sót và bảng so ở trên.

**Bộ phân loại có học đúng khái niệm không?** (`reports/tables/s2_topic_check.md`). Thử trên 1.200 bài eval5, nhân trọng số về tập ứng viên; 1.199 bài thuộc thread chưa có trong nhãn quá khứ của mô hình chấm nó.

- *Không chỉ là từ khóa.* AUC 0,977 so với 0,667 của luật "có từ AI và từ lập trình". Che tên AI thì vẫn còn 0,964.
- *Có dùng ngữ cảnh và thứ tự từ.* AP giảm từ 0,912 xuống 0,801 khi bỏ bài cha và tiêu đề, xuống 0,808 khi xáo trộn thứ tự từ. Trên 593 bài không bị cắt (tính theo token), AP giảm từ 0,914 xuống 0,799.
- *Hơn hẳn baseline túi từ.* TF-IDF đứng riêng có AP 0,752; chênh lệch có KTC 95% +0,104 đến +0,217. **Đính chính:** một bản cũ của tài liệu này viết rằng không chứng minh được bộ lọc đầu tiên hơn TF-IDF; kết luận đó dựa trên mẫu 500 bài quá nhỏ (TF-IDF ở đây học mọi nhãn trong quá khứ của từng kỳ, nên khác chút ít với dòng TF-IDF ở bảng so).
- *Phân biệt cặp câu cùng từ khóa, khác nghĩa.* Cả bộ lọc và TF-IDF đều xếp đúng thứ tự 12/12 cặp; riêng bộ lọc còn đặt cả 24 câu đúng phía ngưỡng 0,5 (bản trước để 3/12 câu ngoài chủ đề qua ngưỡng). Đây là câu tự soạn, chỉ minh họa, không chứng minh bộ lọc hơn TF-IDF.
- *Lỗi còn lại.* Bài bị bỏ sót ngắn hơn hẳn (trung vị 138 so với 318 ký tự) và ít nhắc thẳng tới AI hơn (27% so với 71%). Có 37 bài như vậy trong mẫu, nên đây là mô tả, chưa phải recall theo độ dài.

**Bài bị loại ngay ở vòng từ khóa** (`reports/tables/s2_outside.md`). 1.500 bài không phải ứng viên, rút mới theo bốn tầng, ba bên gán mù (κ 0,84 / 0,83 / 0,76). Ước lượng khoảng 17.000 bài đúng chủ đề bị sót trong 04/2023–06/2025, tức **13,2%** tổng số (KTC 9,1–30,8%); **recall của cả hai vòng khoảng 0,69** (KTC 0,54–0,73), không phải 0,79.

| | Trước khi nới (`s2_outside_v1.md`) | Sau khi nới |
|---|---|---|
| Sót ở vòng từ khóa | 14,5% (12,1–64,8%) | 13,2% (9,1–30,8%) |
| Phần sót có từ về AI (hai tầng) | khoảng 14.900 bài | khoảng 6.500 bài |
| Recall hai vòng | 0,66 (0,27–0,69) | 0,69 (0,54–0,73) |

Sau lần nới, ước lượng điểm của mức sót **vẫn trên 10%** (cận dưới của KTC là 9,1%), và hai khoảng tin cậy chồng lên nhau nên chưa thể nói tổng mức sót đã giảm. Phần sót có từ về AI giảm khoảng một nửa theo ước lượng điểm (10 và 1 bài trong 600, nay là 6 và 0). 10 bài sót trong mẫu dài từ 5 đến 677 ký tự. Mỗi bài thiếu ít nhất một trong hai nhóm từ khóa (về AI, hoặc về lập trình), và thường phải đọc cả thread mới hiểu ("Cline", "một app tôi tự làm"). Cách rõ nhất để lấy thêm là chấm bằng mô hình mọi bài thuộc thread có bài được giữ (khoảng 1,1 triệu bài trong 27 tháng); cách đó thu hồi được bao nhiêu thì chưa đo. Đã quyết định dừng ở đây (`docs/DECISIONS.md`). Độ rộng của KTC đến từ tầng "thread khác, không có từ về AI": 6,4 triệu bài, 0/600 bài đúng. Tầng này góp 0 vào ước lượng điểm nhưng vẫn được cộng bất định, nên 13,2% nằm gần đầu dưới của KTC.

**Bước nhảy ở mốc đổi mô hình** (`reports/tables/s2_topic_boundary.md`). Tháng đầu mỗi kỳ được chấm thêm bằng mô hình kỳ trước; cả hai mô hình đều chỉ học nhãn trước tháng đó. Tỉ số (mô hình mới / mô hình cũ) là 0,94; 1,00; 1,07; 1,03; **1,13** (07/2025); 1,09. Bộ lọc đầu tiên có tỉ số từ 0,83 đến 1,65, bản ba thành phần từ 0,86 đến 1,22. Phần biến động do bộ lọc đã nhỏ hơn nhưng chưa mất; lý do có thể là mô hình cũ chưa học cách gọi mới. Phép đo này là số bài được giữ trong tháng, chưa đo ảnh hưởng lên từng narrative. Phương án còn lại là đóng băng mô hình, nhưng ở S2 đã thấy nó làm precision rơi xuống 0,77 (đo trên bộ lọc đầu tiên).

## 5. Tập dữ liệu cuối và chất lượng

`data/processed/topic.parquet`: chỉ bài được giữ, đã bỏ bản lặp của cùng tác giả. Cột `id, type, t, author, root, parent, root_title, text, quote`. Bảng đầy đủ theo tháng: `reports/tables/s2_data_quality.md`. Hình: `reports/figures/s2_volume.png`.

| Đại lượng | Giá trị |
|---|---|
| Bài có nội dung, 01/2023–20/12/2026 | 15.844.178 |
| Ứng viên / **tập cuối** | 1.878.540 / **432.030** |
| Tác giả / thread trong tập cuối | 73.978 / 68.663 |
| Ngày trống, toàn HN (trên 1.450 ngày) | **0** (ngày ít nhất: 5.304 bài) |
| Ngày không có bài đúng chủ đề | 0 (ngày ít nhất: 11 bài) |
| Dải > 300 id liên tiếp không có dữ liệu | 1: 321 id là lựa chọn của một bài bình chọn, không phải thiếu dữ liệu |
| id trùng / bài ≥ 40 ký tự trùng nguyên văn (khác tác giả) | 0 / 0,44% |
| Độ dài P5 / trung vị / P95 | 54 / 301 / 1.235 ký tự |
| 1% tác giả nhiều bài nhất chiếm | 24,2% số bài |
| Thread lớn nhất chiếm, mỗi tuần (trung vị / tối đa) | 12,1% / 45,2% |
| Tác giả khác nhau mỗi tuần (ít nhất / trung vị / nhiều nhất) | 242 / 898 / 4.117 (chỉ tính tuần đủ 7 ngày) |

Giai đoạn phát triển (đến 06/2025) có khoảng 57–326 bài đúng chủ đề mỗi ngày (trung bình tháng). Từ 07/2025 số bài tăng mạnh. Riêng bước từ tháng 6 sang tháng 7/2025, gần một nửa mức tăng là do đổi mô hình lọc (khoảng 1.500 trong 3.200 bài); trên đoạn dài tới 2026, phần do bộ lọc nhỏ hơn nhiều so với mức tăng thật. Chưa người nào đọc và chưa ai dùng nội dung sau 06/2025 để thiết kế. Mô hình ngôn ngữ có gán nhãn chủ đề một số bài 07–12/2025, chỉ để huấn luyện mô hình lọc kỳ 01/2026; bài 2026 chưa được gán nhãn, mới có số đếm và kiểm tra đầy đủ.

## 6. Giới hạn

- **Thiết kế bộ lọc được chọn trên giai đoạn phát triển.** Từng mô hình chỉ học nhãn quá khứ, nhưng nhóm từ kỹ thuật (đều có trước 2023), tổ hợp mô hình và ngưỡng 0,5 được chọn khi đã thấy kết quả 04/2023–06/2025. Vài nhãn học còn đến từ mẫu rút trên cả giai đoạn này. Vì vậy số đo dự báo trên giai đoạn phát triển có thể lạc quan (chưa đo được bao nhiêu); số để kết luận là tập test từ 01/2026. Giai đoạn 07–12/2025 không tham gia chọn bộ lọc, nhưng sẽ được dùng để chọn siêu tham số dự báo.
- **Mất ngữ cảnh ở 3.321 bài (0,8%)**: 1.966 bình luận có bài cha rỗng, 3.255 bình luận không có tiêu đề bài gốc (có thể trùng nhau). 1.900 bài thiếu cả hai, 1.421 bài còn một trong hai. Phần lớn bài cha và bài gốc này có trong kho nhưng nội dung rỗng (thường do bị xóa hoặc ẩn).
- **Nhãn chủ đề do LLM gán.** Người kiểm hai mẫu, mỗi mẫu 80 bài, do cùng một người chấm, đọc bản dịch kèm bản gốc (mục 4). Ngoài ra có ba họ mô hình độc lập, đồng thuận κ 0,87–0,92, cùng codebook công khai.
- **Recall khoảng 0,79** trong tập ứng viên (KTC 0,73–0,84), khoảng 0,69 (KTC 0,54–0,73) nếu tính cả bài bị loại ở vòng từ khóa. Bài sót nghiêng về câu đáp ngắn, không nhắc thẳng tới AI. Mọi số đếm ở các giai đoạn sau là số đếm của *bài được lọc*, không phải toàn bộ thảo luận.
- **Khoảng 14% bài được giữ là lạc đề** (KTC 11–17%); theo kỳ dao động 10–20%, cao nhất ở 04–06/2023 và 07–12/2024, mẫu mỗi kỳ nhỏ. Số này đo trên eval5 (04/2023–06/2025). Loại lạc đề hay gặp khi đọc thử là bài nói về AI và phần mềm nhưng không phải AI làm phần mềm; chưa đếm theo loại.
- **Bộ lọc nhảy bậc ở mốc kỳ** (tỉ số 0,94–1,13). Lệch nhiều nhất ở 07/2025 (+13%), rồi 01/2026 (+9%), 07/2024 (+7%) và 07/2023 (−6%). Các giai đoạn sau cần tính đến khi đo tăng trưởng quanh các mốc này.
- **Chất lượng bộ lọc sau 06/2025 chưa được đo**, vì nội dung giai đoạn này không được dùng để đánh giá trước khi khóa phương pháp. Sau khi khóa, một mẫu 2026 sẽ được chấm mù chỉ để báo cáo.
- **Thread lớn chi phối tuần**: có tuần một thread chiếm 45% số bài. 1% tác giả viết khoảng 24% số bài.
- **Kiểm duyệt sau khi đăng**: nội dung bài bị ẩn (`dead`, 2,7% toàn HN) đã bị nguồn thay bằng chuỗi giữ chỗ, nên gần như không có trong tập cuối (dưới 0,001%). Dữ liệu phản ánh HN *sau* kiểm duyệt. Nội dung có thể đã bị sửa hoặc xóa sau khi đăng, và kho không ghi lịch sử sửa.
- **Giờ đăng**: 39 bài bị đẩy lại lên trang chủ được trả về giờ gốc; khoảng 51 bài lệch dưới 4 giờ vẫn giữ giờ muộn hơn thật (an toàn về rò rỉ).
- **Không tái lập từng bit**: huấn luyện trên GPU không tất định tuyệt đối. Seed, phiên bản thư viện và revision mô hình nền đều đã khóa, nhưng kết quả chạy lại vẫn có thể khác; mức khác giữa các lần huấn luyện chưa được đo.
- **Quý 1/2023 được chấm một phần trong mẫu học.** Khoảng 23% ứng viên của quý này là nhãn học của mô hình 04/2023, nên quyết định ở đây khớp nhãn hơn các tháng sau (96–97% so với 87–88%). Quý này không làm mốc dự báo, nhưng cửa sổ nhìn lại của các origin đầu tháng 4/2023 có chạm vào nó; giai đoạn mô hình hóa nên thử bỏ các origin này.
- **Trọng số khi ghép điểm có dấu vết khung mẫu.** Vài đợt nhãn cũ được rút từ khung kéo dài qua mốc kỳ, nên tỉ lệ trọng số *giữa các đợt* phụ thuộc số ứng viên về sau (không phải nhãn hay nội dung về sau). Độ nhạy: bỏ đợt eval1 khỏi bước ghép thì số bài giữ đổi 0 đến +3,4% và tối đa 5,2% quyết định đổi; dùng trọng số đều thì tới +5,2% và 6,6%. Không đổi thiết kế theo phép thử này.
- **Tiêu đề bài gốc có thể đã được điều hành viên HN sửa sau khi đăng.** Kho chỉ có bản cuối, và tiêu đề được dùng làm ngữ cảnh cho mọi bình luận trong thread.
- **Bên gán nhãn là mô hình ngôn ngữ năm 2026**, có thể mang hiểu biết về sau khi đọc bài 2023. Codebook chỉ hỏi "bài có nói về việc dùng AI làm phần mềm không", không hỏi gì về diễn biến sau đó. Cả ba họ mô hình gán eval5 cũng từng gán nhãn học, và eval5 chưa có người kiểm.
- **Giả danh, không ẩn danh tuyệt đối** (mục 2).

## 7. Soát chéo

Codex (khác họ với Claude) soát toàn bộ code S2 để tìm rò rỉ: `docs/external/s2_leakage_codex.md`. Nó tìm ra 2 rò rỉ và 4 lỗi, tất cả đã được sửa, rồi toàn bộ S2 được chạy lại. Hai rò rỉ là: cột `parent` vẫn trỏ tới bài đăng sau, và bước sửa giờ dùng cửa sổ giữa. Bốn lỗi là: cache chỉ so id, ngưỡng cắt giữa các điểm bằng nhau, tổng thể rút mẫu G1 lệch với tổng thể dùng làm trọng số, và mẫu G1 không được kiểm tra với bộ lọc hiện tại. Phần lớn bản sửa có test trong `tests/test_data.py`; cache mô hình được kiểm bằng dấu vân tay chứ chưa có test riêng, còn bước chọn ngưỡng nay đã bỏ.

Bộ lọc hiện tại được huấn luyện và chấm ngày 23–24/12/2026 trên hai GPU T4 của Kaggle bằng `scripts/s2_kaggle.sh` (bản trước chạy trên Colab), với đúng mã trong `src/`; id bài và id thread được thay bằng số thứ tự trước khi gửi. `make data` cho cùng quy trình ngay tại máy nhưng lâu hơn nhiều.

Codex cũng soát bộ lọc bản trước (`docs/external/s2_filter_review_codex.md`): không thấy rò rỉ tương lai, nêu 7 lỗi về độ chắc chắn của quy trình; 6 lỗi đã sửa, 1 lỗi không ảnh hưởng kết quả (mã băm cấu hình nhúng không gồm cờ kiểu số). Từ đó, mỗi lần nhập điểm từ máy thuê đều đối chiếu mã băm văn bản từng bài: 1.401.254 bài ở bản trước, 1.878.540 bài ở bản này, 0 bài lệch.

Bộ lọc hiện tại được một subagent Claude có ngữ cảnh sạch soát lại bằng dữ liệu thật (24/12/2026): dựng lại tập học của cả 7 kỳ và khớp 28/28 dấu vân tay, không nhãn nào có giờ đăng từ mốc kỳ trở đi; tính lại điểm ghép của 1.878.540 ứng viên không lật quyết định nào; bảng từ vựng của 18 tháng được tính lại đều khớp; 0 bài trỏ tới bài cha đăng sau nó. Các điểm phụ nó nêu đã được ghi vào mục 6.
