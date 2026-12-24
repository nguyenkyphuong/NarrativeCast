# S2 — Dữ liệu

Chạy lại từ đầu: `make data` (chạy tiếp được nếu bị ngắt). Số liệu đầy đủ: `reports/tables/s2_data_quality.md`.

## 1. Nguồn và điều khoản

| Phần | Nguồn | Thời gian |
|---|---|---|
| Chính | [`open-index/hacker-news`](https://huggingface.co/datasets/open-index/hacker-news), revision `c54ced5`, giấy phép ghi trên thẻ: ODC-BY | 12/2022 – 21/08/2026 |
| Nối dài | [API chính thức của Hacker News](https://github.com/HackerNews/API) | 22/08 – 20/12/2026 |
| Vá lỗ | API chính thức | 4 dải id thiếu (mục 3) |

- Kho Hugging Face là bản sao của chính API này (qua ClickHouse), nên phần nối dài **không đổi nguồn**. Tài liệu API ghi "There is currently no rate limit".
- `configs/data_manifest.json` ghi revision, số dòng và mã băm từng file. File từ Hugging Face được đối chiếu SHA-256 lúc tải.
- 12/2022 chỉ là tháng đệm để tìm bài gốc của các bình luận đầu 2023.

**Vì sao nối tới 20/12/2026.** Tập test chỉ có khoảng 32 tuần là điểm yếu đã ghi ở S1. Nối thêm nâng lên **50 / 50 / 49 origin** cho h = 3 / 7 / 14. Quyết định này đưa ra khi chưa ai xem nội dung hay kết quả nào của 2026. Mốc dừng là 00:00 UTC thứ Hai 21/12/2026, và không kéo dài thêm nữa.

## 2. Đạo đức và quyền riêng tư

- Tên người dùng được băm HMAC-SHA256 **trước khi ghi đĩa**; khóa nằm ở `data/.author_key`, không commit.
- Liên kết, email và `@tên` trong nội dung được che.
- Không commit nội dung bài. Repo chỉ chứa id, nhãn chủ đề và số liệu gộp. Trích dẫn trong báo cáo phải được diễn đạt lại.
- Hạn chế: nội dung công khai vẫn có thể tìm ngược ra tác giả bằng công cụ tìm kiếm, nên đây là **giả danh**, không phải ẩn danh tuyệt đối.

## 3. Làm sạch, và những lỗi dữ liệu đã phát hiện

| Vấn đề | Quy mô | Xử lý |
|---|---|---|
| Dải id bị thiếu trong cả hai kho | 3 dải × 10.001 bài (28–29/03, 12–13/06, 20–21/11/2023) và 97 bài (22/12/2025) | Tải bù từ API chính thức |
| Hai khoảng trống id còn lại (255 và 322) | 15/03/2024 và 25/05/2026 | Không phải thiếu: là các lựa chọn của bài bình chọn (`pollopt`) |
| Hacker News đổi giờ đăng khi đẩy bài lại lên trang chủ | 39 bài lệch > 4 giờ (thêm khoảng 51 bài lệch 10 phút–4 giờ được giữ nguyên) | id tăng theo thứ tự tạo: bài lệch quá 4 giờ so với trung vị giờ của 20 id **liền trước** được trả về trung vị đó. Chỉ nhìn quá khứ. Ngưỡng thấp hơn sẽ kéo nhầm các bài đăng sau những lần HN sập về trước lúc sập (284 bài ở ngưỡng 10 phút) |
| Bình luận bị chuyển sang thread mở **sau** nó | 3.561 | Xóa liên kết ngay ở bảng đã làm sạch (`parent` = 0), vì lúc đăng chưa có thread đó; mọi khâu sau chỉ thấy cha có id nhỏ hơn con |
| Đoạn trích lời người khác (`> ...`) | – | Tách sang cột `quote`, để không gán lập trường của người bị trích cho người viết |
| Bản lặp nguyên văn của cùng tác giả | – | Giữ bản đầu tiên |

`score`, `descendants`, `kids` không bao giờ được tải. `dead`, `deleted` nằm riêng ở `data/audit/`, chỉ khâu kiểm toán đọc.


## 4. Lọc chủ đề "AI trong lập trình"

Định nghĩa nhãn: `docs/02_codebook_topic.md`. Bộ lọc chạy hai vòng, cả hai chỉ đọc **bài đó và các bài tổ tiên** (bài cha, tiêu đề bài gốc), không đọc bài trả lời đến sau.

1. **Vòng ứng viên (regex).** Bài có từ về AI và có từ về lập trình. Danh sách từ AI ban đầu chỉ gồm tên có trước 2023. Mỗi tháng nó tự mở rộng bằng thống kê của 3 tháng *trước*. Một từ được thêm khi có mặt ở ≥ 300 bài, và ≥ 40% số bài đó cũng chứa một từ AI gốc. Số đếm theo tháng bỏ các từ dưới 5 bài; tháng đệm 12/2022 cũng góp số đếm. Nhóm từ về lập trình gồm từ chung (code, programming, bug...) và từ kỹ thuật phổ thông có từ trước 2023 (tên ngôn ngữ, SQL, regex, API, bash...); nhóm sau được thêm ngày 23/12/2026 vì vòng từ khóa cũ để sót quá mức 10% đã ghi trước. Kết quả: 1.878.540 ứng viên (trước đó 1.401.254).
2. **Vòng phân loại.** Bốn thành phần chấm mỗi ứng viên: DeBERTa-v3-large, RoBERTa-large, MPNet (cả ba được tinh chỉnh) và TF-IDF + hồi quy logistic. Ba mô hình nền đều phát hành trước 2023. Mô hình được **cập nhật theo kỳ**: 04/2023, 07/2023, rồi mỗi 6 tháng. Từ 04/2023, tháng m được chấm bằng mô hình chỉ học nhãn của bài đăng trước kỳ chứa m; ba tháng khởi động 01–03/2023 dùng mô hình 04/2023 nên không được làm mốc dự báo. Hồi quy logistic học trên nhãn giữ lại của quá khứ (tách theo thread) ghép bốn điểm thành xác suất. Bài được giữ khi xác suất ≥ 0,5; ngưỡng này giống nhau ở mọi kỳ. Test tự động chứng minh việc xóa mọi nhãn sau một mốc không làm đổi dữ liệu học của các kỳ trước mốc đó.

Nhãn huấn luyện gồm 35.967 bài, do Codex, Gemini và Claude gán theo codebook. Đồng thuận trên các bài chung: Codex–Gemini κ = 0,90 (300 bài, đợt đầu) và 0,82 (200 bài, đợt cuối); Codex–Claude κ = 0,89 (350 bài). Repo chỉ chứa id và nhãn (`configs/topic_labels.csv`). Trọng số nhãn khi ghép điểm (`fit_weight`) được chỉnh để tổng mỗi ô kỳ × nhóm ứng viên bằng số ứng viên thật, vì các đợt nhãn cũ có khung chồng nhau.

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

**Vì sao ngưỡng 0,5.** Khi chọn ngưỡng (bộ ba thành phần), ngưỡng 0,5 / 0,6 / 0,7 cho precision 0,81 / 0,83 / 0,85 và recall 0,77 / 0,76 / 0,73, tức F1 gần như bằng nhau. Ngưỡng 0,5 đã được ghi trước, giữ nhiều bài nhất, và không được đổi sau khi thấy mẫu kiểm tra. `data/interim/topic_scores` lưu điểm từng bài, nên giai đoạn sau có thể thử độ nhạy với ngưỡng chặt hơn mà không phải lọc hay nhúng lại.

**Cổng G1: con số độc lập** (`reports/tables/s2_topic_filter.md`)

Mẫu eval5 được rút mới từ bộ lọc hiện tại: 400 bài được giữ và 800 bài bị loại, giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện hay mọi mẫu kiểm tra cũ. Ba họ mô hình (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ; nhãn cuối theo đa số.

| | Giá trị | KTC 95% |
|---|---|---|
| **Precision** | **0,865** | 0,828–0,895 (Wilson) |
| **Recall trong tập ứng viên** | **0,786** | 0,733–0,841 (bootstrap phân tầng) |
| Precision nếu chỉ theo từng bên (Claude / Gemini / Codex) | 0,86 / 0,82 / 0,90 | |
| κ Claude–Gemini / Claude–Codex / Gemini–Codex | 0,92 / 0,88 / 0,87 | |

Cổng (precision ≥ 0,80 và recall cao hơn bộ lọc đầu tiên) **đạt**.

**So với bản trước** (ba thành phần, mẫu eval4 gồm 900 bài): precision 0,890 (0,850–0,921), recall trong ứng viên 0,769 (0,718–0,824). Hai mẫu khác nhau và tập ứng viên mới rộng hơn 34%, nên hai cặp số này không so trực tiếp được; khoảng tin cậy của chúng chồng lên nhau.

Theo kỳ, precision là 0,80; 0,90; 0,83; 0,81; 0,90 và recall là 0,75; 0,83; 0,75; 0,78; 0,80 (từ 04/2023 đến 01/2025). Mỗi kỳ chỉ có 51–176 bài được giữ nên các số này còn dao động, nhưng recall không còn trôi theo thời gian như bộ lọc đầu.

**Người kiểm chứng** (đo trên hai bộ lọc trước, chưa lặp lại trên eval5). Trên mẫu eval3 của bộ lọc đầu, một người chấm mù 80 bài (`reports/tables/s2_human.md`): khớp đa số AI 75/80 bài, κ = 0,87 (KTC 95% 0,76–0,97). Trên mẫu eval4 của bản ba thành phần, cùng người đó chấm mù 80 bài khác (`reports/tables/s2_human_eval4.md`): khớp 72/80 bài, κ = 0,79 (KTC 95% 0,64–0,92). Precision của bộ lọc theo nhãn người là 45/50 = 0,90 (0,79–0,96), sát mức 0,890 tính theo nhãn AI trên eval4.

Tám bài lệch ở eval4: sáu bài người chọn đúng chủ đề còn đa số AI chọn ngoài, hai bài ngược lại. Năm trong tám bài được người chấm ghi "không chắc"; trên 66 bài chắc chắn, hai bên khớp 63 bài. Phần lớn là bài ở ranh giới, ví dụ câu đáp không nhắc AI trong một thread có bàn về AI. Người chấm chọn rộng hơn AI một chút, nên recall theo chuẩn của người có thể thấp hơn mức đo bằng nhãn AI; 30 bài bị loại là quá ít để ước lượng. Không nhãn, ngưỡng hay mô hình nào được sửa sau lượt chấm này.

**Bộ phân loại có học đúng khái niệm không?** (`reports/tables/s2_topic_check.md`). Thử trên 1.200 bài eval5, nhân trọng số về tập ứng viên; 1.199 bài thuộc thread chưa có trong nhãn quá khứ của mô hình chấm nó.

- *Không chỉ là từ khóa.* AUC 0,977 so với 0,667 của luật "có từ AI và từ lập trình". Che tên AI thì vẫn còn 0,964.
- *Có dùng ngữ cảnh và thứ tự từ.* AP giảm từ 0,912 xuống 0,801 khi bỏ bài cha và tiêu đề, xuống 0,808 khi xáo trộn thứ tự từ. Trên 593 bài không bị cắt (tính theo token), AP giảm từ 0,914 xuống 0,799.
- *Hơn hẳn baseline túi từ.* TF-IDF đứng riêng có AP 0,752; chênh lệch có KTC 95% +0,104 đến +0,217. **Đính chính:** một bản cũ của tài liệu này viết rằng không chứng minh được bộ lọc hơn TF-IDF; kết luận đó dựa trên mẫu 500 bài quá nhỏ.
- *Phân biệt cặp câu cùng từ khóa, khác nghĩa.* 12/12 cặp tự soạn được xếp đúng thứ tự và cả 24 câu nằm đúng phía ngưỡng (bản trước có 3/12 câu ngoài chủ đề qua ngưỡng). Đây là câu tự soạn, chỉ mang tính minh họa.
- *Lỗi còn lại.* Bài bị bỏ sót ngắn hơn hẳn (trung vị 138 so với 318 ký tự) và ít nhắc thẳng tới AI hơn (27% so với 71%). Tức là bộ lọc yếu nhất ở câu đáp ngắn dựa vào ngữ cảnh.

**Bài bị loại ngay ở vòng từ khóa** (`reports/tables/s2_outside.md`). 1.500 bài không phải ứng viên, rút mới theo bốn tầng, ba bên gán mù (κ 0,84 / 0,83 / 0,76). Ước lượng khoảng 17.000 bài đúng chủ đề bị sót trong 04/2023–06/2025, tức **13,2%** tổng số (KTC 9,1–30,8%); **recall của cả hai vòng khoảng 0,69** (KTC 0,54–0,73), không phải 0,79.

| | Trước khi nới (`s2_outside_v1.md`) | Sau khi nới |
|---|---|---|
| Sót ở vòng từ khóa | 14,5% (12,1–64,8%) | 13,2% (9,1–30,8%) |
| Phần sót có từ về AI (hai tầng) | khoảng 14.900 bài | khoảng 6.500 bài |
| Recall hai vòng | 0,66 (0,27–0,69) | 0,69 (0,54–0,73) |

Lần nới **không đưa mức sót xuống dưới 10%** như mong muốn, và hai khoảng tin cậy chồng lên nhau nên chưa thể nói tổng mức sót đã giảm. Phần sót có từ về AI giảm khoảng một nửa theo ước lượng điểm (10 và 1 bài trong 600, nay là 6 và 0). Phần còn lại chủ yếu là câu đáp ngắn chỉ hiểu được nhờ thread ("Cline", "một app tôi tự làm"), không có từ khóa nào để bắt. Muốn lấy nốt phải chấm bằng mô hình cả thread có bài được giữ (khoảng 1,1 triệu bài trong 27 tháng) để thêm chừng 17.000 bài; đã quyết định dừng ở đây (`docs/DECISIONS.md`). Độ rộng của KTC đến từ tầng "thread khác, không có từ về AI": 6,4 triệu bài, 0/600 bài đúng.

**Bước nhảy ở mốc đổi mô hình** (`reports/tables/s2_topic_boundary.md`). Tháng đầu mỗi kỳ được chấm thêm bằng mô hình kỳ trước; cả hai mô hình đều chỉ học nhãn trước tháng đó. Tỉ số (mô hình mới / mô hình cũ) là 0,94; 1,00; 1,07; 1,03; **1,13** (07/2025); 1,09. Bộ lọc đầu tiên có tỉ số từ 0,83 đến 1,65, bản ba thành phần từ 0,86 đến 1,22. Phần biến động do bộ lọc đã nhỏ hơn nhiều nhưng chưa mất, vì mô hình cũ chưa học cách gọi mới. Phương án còn lại là đóng băng mô hình, nhưng ở S2 đã thấy nó làm precision rơi xuống 0,77.

## 5. Tập dữ liệu cuối và chất lượng

`data/processed/topic.parquet`: chỉ bài được giữ, đã bỏ bản lặp của cùng tác giả. Cột `id, type, t, author, root, parent, root_title, text, quote`. Bảng đầy đủ theo tháng: `reports/tables/s2_data_quality.md`. Hình: `reports/figures/s2_volume.png`.

| Đại lượng | Giá trị |
|---|---|
| Bài có nội dung, 01/2023–20/12/2026 | 15.844.178 |
| Ứng viên / **tập cuối** | 1.878.540 / **432.030** |
| Tác giả / thread trong tập cuối | 73.978 / 68.663 |
| Ngày trống, toàn HN (trên 1.450 ngày) | **0** (ngày ít nhất: 5.304 bài) |
| Ngày không có bài đúng chủ đề | 0 (ngày ít nhất: 11 bài) |
| Dải > 300 id liên tiếp không có dữ liệu | 1: 322 id là lựa chọn của một bài bình chọn, không phải thiếu dữ liệu |
| id trùng / bài ≥ 40 ký tự trùng nguyên văn (khác tác giả) | 0 / 0,44% |
| Độ dài P5 / trung vị / P95 | 54 / 301 / 1.235 ký tự |
| 1% tác giả nhiều bài nhất chiếm | 24,2% số bài |
| Thread lớn nhất chiếm, mỗi tuần (trung vị / tối đa) | 12,1% / 45,2% |
| Tác giả khác nhau mỗi tuần (ít nhất / trung vị / nhiều nhất) | 15 / 881 / 4.117 |

Giai đoạn phát triển (đến 06/2025) có khoảng 57–326 bài đúng chủ đề mỗi ngày (trung bình tháng). Từ 07/2025 số bài tăng mạnh; một phần nhỏ là do bước nhảy bộ lọc nêu ở mục 4. Với 2026 chỉ có số đếm và kiểm tra đầy đủ. Chưa ai đọc nội dung sau 06/2025.

## 6. Giới hạn

- **Thiết kế bộ lọc được chọn trên giai đoạn phát triển.** Từng mô hình chỉ học nhãn quá khứ, nhưng nhóm từ kỹ thuật (đều có trước 2023), tổ hợp mô hình và ngưỡng 0,5 được chọn khi đã thấy kết quả 04/2023–06/2025. Vài nhãn học còn đến từ mẫu rút trên cả giai đoạn này. Vì vậy số đo dự báo trên giai đoạn phát triển có thể hơi lạc quan; số để kết luận là tập test từ 01/2026. Giai đoạn 07–12/2025 không tham gia chọn bộ lọc, nhưng sẽ được dùng để chọn siêu tham số dự báo.
- **Mất ngữ cảnh ở 87 bài** (33 bài thiếu bài cha, 54 bài thiếu tiêu đề, 2023–2025) vì tổ tiên nằm ngoài dải 450.000 id được tra. Quá ít để ảnh hưởng số đếm nên giữ nguyên.
- **Nhãn chủ đề do LLM gán.** Người kiểm hai mẫu, mỗi mẫu 80 bài, do cùng một người chấm, đọc bản dịch kèm bản gốc (mục 4). Ngoài ra có ba họ mô hình độc lập, đồng thuận κ 0,87–0,92, cùng codebook công khai.
- **Recall khoảng 0,79** trong tập ứng viên (KTC 0,73–0,84), khoảng 0,69 (KTC 0,54–0,73) nếu tính cả bài bị loại ở vòng từ khóa. Bài sót nghiêng về câu đáp ngắn, không nhắc thẳng tới AI. Mọi số đếm ở các giai đoạn sau là số đếm của *bài được lọc*, không phải toàn bộ thảo luận.
- **Khoảng 14% bài được giữ là lạc đề** (KTC 11–17%), nhiều hơn ở 04–06/2023 (khoảng 20%). Phần lớn là bài nói về AI và phần mềm nhưng không phải AI làm phần mềm.
- **Bộ lọc nhảy bậc ở mốc kỳ** (tỉ số 0,94–1,13). Các giai đoạn sau cần biết điều này khi đo tăng trưởng quanh 07/2023, 07/2025 và 01/2026.
- **Chất lượng bộ lọc sau 06/2025 chưa được đo**, vì không ai được đọc nội dung giai đoạn này trước khi khóa phương pháp. Sau khi khóa, một mẫu 2026 sẽ được chấm mù chỉ để báo cáo.
- **Thread lớn chi phối tuần**: có tuần một thread chiếm 45% số bài. 1% tác giả viết khoảng 24% số bài.
- **Kiểm duyệt sau khi đăng**: nội dung bài bị ẩn (`dead`, 2,7% toàn HN) đã bị nguồn thay bằng chuỗi giữ chỗ, nên gần như không có trong tập cuối (dưới 0,001%). Dữ liệu phản ánh HN *sau* kiểm duyệt. Nội dung có thể đã bị sửa hoặc xóa sau khi đăng, và kho không ghi lịch sử sửa.
- **Giờ đăng**: 39 bài bị đẩy lại lên trang chủ được trả về giờ gốc; khoảng 51 bài lệch dưới 4 giờ vẫn giữ giờ muộn hơn thật (an toàn về rò rỉ).
- **Không tái lập từng bit**: huấn luyện trên GPU không tất định tuyệt đối. Seed, phiên bản thư viện và revision mô hình nền đều đã khóa, nên kết quả chạy lại sẽ sai khác nhỏ.
- **Giả danh, không ẩn danh tuyệt đối** (mục 2).

## 7. Soát chéo

Codex (khác họ với Claude) soát toàn bộ code S2 để tìm rò rỉ: `docs/external/s2_leakage_codex.md`. Nó tìm ra 2 rò rỉ và 4 lỗi, tất cả đã được sửa, rồi toàn bộ S2 được chạy lại. Hai rò rỉ là: cột `parent` vẫn trỏ tới bài đăng sau, và bước sửa giờ dùng cửa sổ giữa. Bốn lỗi là: cache chỉ so id, ngưỡng cắt giữa các điểm bằng nhau, tổng thể rút mẫu G1 lệch với tổng thể dùng làm trọng số, và mẫu G1 không được kiểm tra với bộ lọc hiện tại. Mỗi bản sửa có test tương ứng trong `tests/test_data.py`.

Bộ lọc hiện tại được huấn luyện và chấm ngày 23–24/12/2026 trên hai GPU T4 của Kaggle bằng `scripts/s2_kaggle.sh` (bản trước chạy trên Colab), với đúng mã trong `src/`; id bài và id thread được thay bằng số thứ tự trước khi gửi. `make data` cho cùng quy trình ngay tại máy nhưng lâu hơn nhiều.

Codex cũng soát bộ lọc mới (`docs/external/s2_filter_review_codex.md`): không thấy rò rỉ tương lai, có 7 lỗi về độ chắc chắn của quy trình. Đã sửa: nhập điểm từ Colab nay đối chiếu mã băm văn bản từng bài (kiểm lại 1.401.254 bài của bản trước và 1.878.540 bài của bản này, 0 bài lệch); báo lỗi rõ khi thiếu trọng số hoặc thiếu bài; dấu vân tay TF-IDF gồm cả trọng số mẫu; dấu vân tay toàn bộ quyết định giữ/loại đi kèm mẫu kiểm tra; phép xáo từ cắt văn bản trước khi xáo. Không đổi: mã băm cấu hình nhúng không gồm cờ `no_float16`, vì các mô hình được chọn không dùng cờ này và kiểu số đã được ghi trong từng file JSON.
