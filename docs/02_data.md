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
| Hacker News đổi giờ đăng khi đẩy bài lại lên trang chủ | @@REDATED@@ bài | id tăng theo thứ tự tạo: bài lệch quá 10 phút so với id lân cận được trả về giờ của chúng |
| Bình luận bị chuyển sang thread mở **sau** nó | @@MOVED@@ | Cắt liên kết, vì lúc đăng chưa có nó; dùng nó là rò rỉ |
| Đoạn trích lời người khác (`> ...`) | – | Tách sang cột `quote`, để không gán lập trường của người bị trích cho người viết |
| Bản lặp nguyên văn của cùng tác giả | – | Giữ bản đầu tiên |

`score`, `descendants`, `kids` không bao giờ được tải. `dead`, `deleted` nằm riêng ở `data/audit/`, chỉ khâu kiểm toán đọc.

