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

1. **Vòng ứng viên (regex).** Bài có từ về AI và có từ về lập trình. Danh sách từ AI ban đầu chỉ gồm tên có trước 2023. Mỗi tháng nó tự mở rộng bằng thống kê của 3 tháng *trước*. Một từ được thêm khi có mặt ở ≥ 300 bài, và ≥ 40% số bài đó cũng chứa một từ AI gốc. Số đếm theo tháng bỏ các từ dưới 5 bài; tháng đệm 12/2022 cũng góp số đếm. Nhờ vậy tên mô hình mới được nhận ra mà không cần biết tương lai. Kết quả là khoảng 1,21 triệu ứng viên trong 17,16 triệu bài.
2. **Vòng phân loại.** Hai bộ mã hóa câu được tinh chỉnh: MiniLM-L6 lọc trước, DistilRoBERTa quyết định. Mô hình được **cập nhật theo kỳ 6 tháng**: tháng m được chấm bằng mô hình học từ nhãn trước kỳ chứa m. Xác suất được hiệu chuẩn Platt theo kỳ và dùng chung một ngưỡng 0,764, chọn ở kỳ đầu cho precision 0,90. Có test chứng minh việc xóa mọi nhãn sau mốc không làm đổi mô hình của kỳ trước mốc.

Nhãn huấn luyện có 20.777 bài, do Codex và Gemini (Antigravity) gán theo codebook. Hai mô hình đồng thuận κ = 0,90 trên 300 bài chung. Repo chỉ chứa id và nhãn.

**Chất lượng trên tập giữ lại của từng kỳ** (nhãn trước kỳ, không dùng để học):

| Kỳ | 04/23 | 07/23 | 01/24 | 07/24 | 01/25 | 07/25 | 01/26 |
|---|---|---|---|---|---|---|---|
| Precision | 0,90 | 0,85 | 0,88 | 0,94 | 0,94 | 0,90 | 0,88 |
| Recall | 0,56 | 0,51 | 0,62 | 0,53 | 0,44 | 0,46 | 0,47 |
| AP | 0,84 | 0,83 | 0,86 | 0,83 | 0,78 | 0,81 | 0,81 |

**Cổng G1** (`reports/tables/s2_topic_filter.md`). Mẫu được rút mới: 200 bài được giữ và 300 bài bị loại, giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba họ mô hình (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ, và lấy theo đa số.

| | Giá trị | KTC 95% |
|---|---|---|
| **Precision** | **0,940** | 0,898–0,965 (Wilson) |
| Recall trong tập ứng viên | 0,463 | 0,399–0,547 (bootstrap phân tầng) |
| κ giữa các cặp người gán | 0,80 / 0,80 / 0,96 | |

Bài nằm ngoài tập ứng viên cũng bị bỏ sót, nhưng hiếm. Lấy 200 bài ngoài ứng viên trong các thread có bài được giữ, chỉ 1 bài đúng chủ đề.

**Vì sao chấp nhận recall khoảng 0,46.** Mục tiêu là theo dõi narrative, nên bài lạc đề làm bẩn cụm nặng hơn việc thiếu một nửa số bài đúng: các narrative lớn vẫn còn đủ bài. Recall được báo cáo như một giới hạn (mục 6). Ngưỡng không chỉnh lại sau khi thấy kết quả G1.

Tập cuối là `data/processed/topic.parquet`: chỉ bài được giữ, đã bỏ bản lặp; cột `id, type, t, author, root, parent, root_title, text, quote`.
