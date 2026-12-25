# S7 — Bậc thang hiểu nghĩa: từ đếm từ tới LLM

**Câu hỏi.** S6 cho thấy ngữ nghĩa không giúp thêm ở khâu dự báo. Vậy nó có thật sự cần cho khâu nhận ra "hai người đang nói cùng một luận điểm", tức nền của việc phát hiện và theo dõi narrative?

## 1. Thiết kế (ghi trước khi lấy nhãn, 25/12/2026)

- **Việc**: với mỗi bài neo, mỗi bậc chọn một bài khác tác giả, khác thread mà nó cho là cùng mệnh đề. Dùng lại 300 bài neo và 15.012 bài của vòng xác nhận hai (S3), nên không có gì được chỉnh trên tập này cho các bậc mới.
- **Các bậc**: ngẫu nhiên; TF-IDF (từ và cặp từ); BM25; MiniLM; Qwen3-Embedding 0.6B; 4B; LLM (Gemini đọc 10 bài đứng đầu của 4B, thứ tự xáo trộn, chọn một).
- **Chấm**: Claude và Codex, mù với bậc nào chọn, theo `03_codebook_pairs.md`. S chỉ tính khi cả hai cho S. Mọi cặp, cũ và mới, được trộn và chấm lại trong **cùng một lượt**, vì S@1 của hai lượt khác nhau không so được. Gemini không tham gia chấm vì nó là một bậc.
- **Chỉ số**: S@1, và O@1 (chọn nhầm bài trái lập trường). KTC 95% bootstrap theo bài neo.
- **Giả thuyết chính H5**: S@1 của 4B lớn hơn S@1 của bậc khớp từ **tốt hơn** trong hai bậc TF-IDF và BM25; đạt khi KTC của chênh lệch nằm trên 0.
- **Phụ**: LLM so với 4B; BM25 so với MiniLM. Hiệu chỉnh Holm.
- **Giới hạn biết trước**: LLM chỉ chọn trong 10 bài của 4B nên bị chặn trên bởi chất lượng danh sách đó. Người chấm là mô hình; độ khớp với người đã đo ở S3 (κ 0,70–0,75).

## 2. Vì sao ngữ nghĩa không giúp dự báo: hai cách giải thích

Ý của người dùng (25/12/2026): con người có thể dùng ngữ nghĩa để đoán, còn máy thì chưa giỏi việc đó. Vậy kết quả âm của S6 có hai cách đọc:

- **(a) Thông tin không có ở đó**: nội dung đến lúc T không nói thêm gì về tương lai ngoài lịch sử số đếm.
- **(b) Máy chưa khai thác được**: thông tin có, nhưng vector và các đặc trưng S1–S5 làm mất nó.

S6 không phân biệt được hai cách này. Phép thử: nâng dần năng lực hiểu ở **khâu dự báo** (khớp từ → embedding → LLM đọc trực tiếp bằng chứng), giữ nguyên phần số đếm. Nếu bậc hiểu tốt hơn dự báo tốt hơn thì nghiêng về (b); nếu mọi bậc đều không hơn số đếm thì nghiêng về (a). Không đo con người, nên không kết luận gì về khả năng dự đoán của con người.

LLM phải có mốc kiến thức **trước** giai đoạn được dự báo, nếu không nó có thể nhớ kết cục. Thiết kế chi tiết và tiêu chuẩn sẽ ghi trước khi chạy.
