# S7 — Bậc thang hiểu nghĩa: từ đếm từ tới con người

**Câu hỏi.** S6 cho thấy ngữ nghĩa không giúp thêm ở khâu dự báo. Vậy nó có thật sự cần cho khâu nhận ra "hai người đang nói cùng một luận điểm", tức nền của việc phát hiện và theo dõi narrative?

## 1. Thiết kế (ghi trước khi lấy nhãn, 25/12/2026)

- **Việc**: với mỗi bài neo, mỗi bậc chọn một bài khác tác giả, khác thread mà nó cho là cùng mệnh đề. Dùng lại 300 bài neo và 15.012 bài của vòng xác nhận hai (S3), nên không có gì được chỉnh trên tập này cho các bậc mới.
- **Các bậc**: ngẫu nhiên; TF-IDF (từ và cặp từ); BM25; MiniLM; Qwen3-Embedding 0.6B; 4B; LLM (Gemini đọc 10 bài đứng đầu của 4B, thứ tự xáo trộn, chọn một). Bậc con người thêm sau trên một mẫu nhỏ, cùng danh sách 10 bài như LLM.
- **Chấm**: Claude và Codex, mù với bậc nào chọn, theo `03_codebook_pairs.md`. S chỉ tính khi cả hai cho S. Mọi cặp, cũ và mới, được trộn và chấm lại trong **cùng một lượt**, vì S@1 của hai lượt khác nhau không so được. Gemini không tham gia chấm vì nó là một bậc.
- **Chỉ số**: S@1, và O@1 (chọn nhầm bài trái lập trường). KTC 95% bootstrap theo bài neo.
- **Giả thuyết chính H5**: S@1 của 4B lớn hơn S@1 của bậc khớp từ **tốt hơn** trong hai bậc TF-IDF và BM25; đạt khi KTC của chênh lệch nằm trên 0.
- **Phụ**: LLM so với 4B; BM25 so với MiniLM. Hiệu chỉnh Holm.
- **Giới hạn biết trước**: LLM chỉ chọn trong 10 bài của 4B nên bị chặn trên bởi chất lượng danh sách đó. Người chấm là mô hình; độ khớp với người đã đo ở S3 (κ 0,70–0,75).
