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

1. **Vòng ứng viên (regex).** Bài có từ về AI và có từ về lập trình. Danh sách từ AI ban đầu chỉ gồm tên có trước 2023. Mỗi tháng nó tự mở rộng bằng thống kê của 3 tháng *trước*. Một từ được thêm khi có mặt ở ≥ 300 bài, và ≥ 40% số bài đó cũng chứa một từ AI gốc. Số đếm theo tháng bỏ các từ dưới 5 bài; tháng đệm 12/2022 cũng góp số đếm. Kết quả: 1.401.254 ứng viên.
2. **Vòng phân loại.** Hai bộ mã hóa câu phát hành năm 2021 được tinh chỉnh: MiniLM-L6 lọc trước, DistilRoBERTa quyết định. Mô hình được **cập nhật theo kỳ**: 04/2023, 07/2023, rồi mỗi 6 tháng. Tháng m được chấm bằng mô hình chỉ học nhãn của bài đăng trước kỳ chứa m. Xác suất được hiệu chuẩn Platt riêng cho từng kỳ. Mọi kỳ dùng chung một ngưỡng 0,752, chọn ở kỳ đầu cho precision 0,90. Test tự động chứng minh việc xóa mọi nhãn sau một mốc không làm đổi mô hình của các kỳ trước mốc đó.

Nhãn huấn luyện gồm 20.777 bài, do Codex và Gemini (Antigravity) gán theo codebook. Hai bên đồng thuận κ = 0,90 trên 300 bài chung. Repo chỉ chứa id và nhãn (`configs/topic_labels.csv`).

**Chẩn đoán trên nhãn giữ lại của từng kỳ.** Đây chỉ là chẩn đoán: cùng bộ nhãn này được dùng để hiệu chuẩn, nên các con số có thể lạc quan.

| Kỳ | 04/23 | 07/23 | 01/24 | 07/24 | 01/25 | 07/25 | 01/26 |
|---|---|---|---|---|---|---|---|
| Precision | 0,90 | 0,86 | 0,88 | 0,92 | 0,94 | 0,90 | 0,87 |
| Recall | 0,57 | 0,52 | 0,63 | 0,57 | 0,43 | 0,50 | 0,48 |
| AP | 0,84 | 0,82 | 0,86 | 0,83 | 0,78 | 0,81 | 0,81 |

**Cổng G1: con số độc lập** (`reports/tables/s2_topic_filter.md`)

Mẫu rút mới từ bộ lọc cuối: 200 bài được giữ và 300 bài bị loại, giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba họ mô hình (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ; nhãn cuối theo đa số.

| | Giá trị | KTC 95% |
|---|---|---|
| **Precision** | **0,905** | 0,856–0,938 (Wilson); cận dưới > 0,85, **G1 đạt** |
| Recall trong tập ứng viên | 0,384 | 0,334–0,446 (bootstrap phân tầng) |
| Precision nếu chỉ theo từng bên (Claude / Gemini / Codex) | 0,88 / 0,88 / 0,93 | |
| κ giữa các cặp người gán | 0,86 / 0,84 / 0,93 | |

**Người kiểm chứng.** Một người chấm mù 80 bài của mẫu này (40 bài được giữ, 40 bài bị loại, rút ngẫu nhiên), không thấy nhãn AI hay quyết định của bộ lọc (`reports/tables/s2_human.md`). Người và đa số AI khớp 75/80 bài (94%), κ = 0,87 (KTC 95% 0,76–0,97). Theo người, 38/40 bài được giữ là đúng chủ đề: precision 0,95 (KTC 0,83–0,99), phù hợp với 0,905 đo bằng AI. Năm bài lệch chia hai chiều (3 bài người cho là đúng, 2 bài người cho là ngoài), không thấy lệch hệ thống. Nhãn của người được giữ nguyên và không dùng để chỉnh bộ lọc.

**Bộ phân loại có học đúng khái niệm không?** (`reports/tables/s2_topic_check.md`, chạy bằng `python -m narrativecast.data.topic_check`). Thử trên 500 bài eval3, nhân trọng số về tập ứng viên; 498 bài thuộc thread chưa có trong nhãn quá khứ của mô hình chấm nó.

- *Không chỉ là từ khóa.* AUC 0,898 so với 0,650 của luật "có từ AI và từ lập trình". Trong nhóm bài có đủ cả hai loại từ, nơi luật từ khóa vô dụng (0,5), AUC là 0,940. Che tên AI thì vẫn còn 0,864.
- *Có dùng ngữ cảnh và thứ tự từ, nhưng mức vừa phải.* Bỏ bài cha và tiêu đề: 0,842. Xáo trộn thứ tự từ: 0,849.
- *Không chứng minh được là hơn baseline đơn giản.* TF-IDF + hồi quy logistic học cùng nguồn nhãn đạt AUC 0,894; chênh lệch có KTC 95% −0,033 đến +0,043 (AP: −0,031 đến +0,094). Phần lớn tín hiệu của bài toán này nằm ở từ và cụm từ. Giữ bộ lọc hiện tại vì nó đã đạt G1 và đổi thì phải làm lại S2–S3 mà không có lợi ích đo được.
- *Lỗi chính là quá thận trọng.* Trên 12 cặp câu tự soạn cùng từ khóa khác nghĩa, câu đúng chủ đề luôn được điểm cao hơn (12/12, TF-IDF cũng vậy) và không câu lạc đề nào qua ngưỡng, nhưng nhiều câu đúng cũng không qua. Bài bị bỏ sót thường ngắn hơn (trung vị 236 so với 366 ký tự) và ít nhắc thẳng tới AI hơn (53% so với 78%). Recall thấp nhất ở kỳ 01/2025 (0,27).

Lần đo trước đó, trên bộ lọc trước khi sửa rò rỉ, ra precision 0,940 và recall 0,463 (eval2, có trong lịch sử git). Mẫu đó không được dùng lại vì nó được rút từ bộ lọc cũ.

Bài nằm ngoài tập ứng viên cũng bị bỏ sót, nhưng hiếm. Trong 200 bài ngoài ứng viên lấy từ các thread có bài được giữ, chỉ 1 bài đúng chủ đề.

**Vì sao chấp nhận recall khoảng 0,4.** Mục tiêu là theo dõi narrative, nên bài lạc đề làm bẩn cụm nặng hơn việc thiếu một nửa số bài đúng: các narrative lớn vẫn còn nhiều bài. Recall được ghi thành giới hạn (mục 6). Ngưỡng không được chỉnh lại sau khi thấy kết quả G1.

**Bước nhảy ở mốc đổi mô hình** (`reports/tables/s2_topic_boundary.md`). Tháng đầu mỗi kỳ được chấm thêm bằng mô hình kỳ trước; cả hai mô hình đều chỉ học nhãn trước tháng đó. Tỉ số (mô hình mới / mô hình cũ) là 0,83; 1,29; 0,93; 0,85; **1,65** (07/2025); 1,23. Nghĩa là một phần biến động số bài ở mốc kỳ đến từ bộ lọc chứ không từ thảo luận. Nguyên nhân hợp lý nhất: mô hình cũ chưa học cách gọi mới (ví dụ tên công cụ ra đời trong kỳ trước). Đây là cái giá của việc cập nhật theo thời gian. Phương án còn lại là đóng băng mô hình, nhưng ở S2 đã thấy nó làm precision rơi xuống 0,77.

## 5. Tập dữ liệu cuối và chất lượng

`data/processed/topic.parquet`: chỉ bài được giữ, đã bỏ bản lặp của cùng tác giả. Cột `id, type, t, author, root, parent, root_title, text, quote`. Bảng đầy đủ theo tháng: `reports/tables/s2_data_quality.md`. Hình: `reports/figures/s2_volume.png`.

| Đại lượng | Giá trị |
|---|---|
| Bài có nội dung, 01/2023–20/12/2026 | 15.844.178 |
| Ứng viên / **tập cuối** | 1.401.254 / **189.691** |
| Tác giả / thread trong tập cuối | 46.791 / 38.033 |
| Ngày trống, toàn HN (trên 1.450 ngày) | **0** (ngày ít nhất: 5.304 bài) |
| Ngày không có bài đúng chủ đề | 0 (ngày ít nhất: 3 bài) |
| Dải > 300 id liên tiếp không có dữ liệu | 1: 322 id là lựa chọn của một bài bình chọn, không phải thiếu dữ liệu |
| id trùng / bài ≥ 40 ký tự trùng nguyên văn (khác tác giả) | 0 / 0,70% |
| Độ dài P5 / trung vị / P95 | 55 / 323 / 1.257 ký tự |
| 1% tác giả nhiều bài nhất chiếm | 19,7% số bài |
| Thread lớn nhất chiếm, mỗi tuần (trung vị / tối đa) | 15,0% / 57,0% |
| Tác giả khác nhau mỗi tuần (ít nhất / trung vị / nhiều nhất) | 7 / 468 / 2.348 |

Giai đoạn phát triển (đến 06/2025) có khoảng 25–110 bài đúng chủ đề mỗi ngày. Từ 07/2025 số bài tăng mạnh; một phần là do bước nhảy bộ lọc nêu ở mục 4. Với 2026 chỉ có số đếm và kiểm tra đầy đủ. Chưa ai đọc nội dung sau 06/2025.

## 6. Giới hạn

- **Nhãn chủ đề do LLM gán.** Người chỉ kiểm 80 bài, do một người chấm, đọc bản dịch kèm bản gốc (mục 4). Ngoài ra có ba họ mô hình độc lập, đồng thuận κ 0,84–0,93, cùng codebook công khai.
- **Recall khoảng 0,38** trong tập ứng viên (KTC 0,33–0,45). Narrative nhỏ có thể bị thiếu bài; mọi số đếm ở các giai đoạn sau là số đếm của *bài được lọc*, không phải toàn bộ thảo luận.
- **Bộ lọc nhảy bậc ở mốc kỳ** (tỉ số 0,83–1,65). Các giai đoạn sau cần biết điều này khi đo tăng trưởng quanh 01/2024, 07/2025 và 01/2026.
- **Thread lớn chi phối tuần**: có tuần một thread chiếm 57% số bài. 1% tác giả viết khoảng 20% số bài.
- **Kiểm duyệt sau khi đăng**: nội dung bài bị ẩn (`dead`, 2,7% toàn HN) đã bị nguồn thay bằng chuỗi giữ chỗ, nên gần như không có trong tập cuối (0,001%). Dữ liệu phản ánh HN *sau* kiểm duyệt. Nội dung có thể đã bị sửa hoặc xóa sau khi đăng, và kho không ghi lịch sử sửa.
- **Giờ đăng**: 39 bài bị đẩy lại lên trang chủ được trả về giờ gốc; khoảng 51 bài lệch dưới 4 giờ vẫn giữ giờ muộn hơn thật (an toàn về rò rỉ).
- **Không tái lập từng bit**: huấn luyện trên GPU Apple (MPS) không tất định tuyệt đối. Seed, phiên bản thư viện và revision mô hình nền đều đã khóa, nên kết quả chạy lại sẽ sai khác nhỏ.
- **Giả danh, không ẩn danh tuyệt đối** (mục 2).

## 7. Soát chéo

Codex (khác họ với Claude) soát toàn bộ code S2 để tìm rò rỉ: `docs/external/s2_leakage_codex.md`. Nó tìm ra 2 rò rỉ và 4 lỗi, tất cả đã được sửa, rồi toàn bộ S2 được chạy lại. Hai rò rỉ là: cột `parent` vẫn trỏ tới bài đăng sau, và bước sửa giờ dùng cửa sổ giữa. Bốn lỗi là: cache chỉ so id, ngưỡng cắt giữa các điểm bằng nhau, tổng thể rút mẫu G1 lệch với tổng thể dùng làm trọng số, và mẫu G1 không được kiểm tra với bộ lọc hiện tại. Mỗi bản sửa có test tương ứng trong `tests/test_data.py`.
