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

## 3. Kết quả (25/12/2026; `reports/tables/s7_ladder.md`, nhãn ở `configs/ladder_labels.csv`)

| Bậc | S@1 | KTC 95% |
|---|---|---|
| Ngẫu nhiên | 0,010 | 0,000 đến 0,023 |
| TF-IDF | 0,130 | 0,093 đến 0,170 |
| BM25 | 0,203 | 0,160 đến 0,250 |
| MiniLM | 0,223 | 0,177 đến 0,273 |
| Qwen3 0.6B | 0,307 | 0,253 đến 0,360 |
| Qwen3 4B | 0,373 | 0,317 đến 0,430 |
| LLM đọc 10 bài của 4B rồi chọn | 0,623 | 0,570 đến 0,680 |

- **H5 đạt**: 4B hơn BM25 (bậc khớp từ tốt hơn) 0,170 (0,103 đến 0,237).
- Phụ: LLM hơn 4B 0,250 (0,197 đến 0,307), vẫn có ý nghĩa sau Holm. MiniLM **không** hơn BM25 một cách rõ ràng (0,020; −0,037 đến 0,077): embedding nhỏ chưa đủ để thắng khớp từ.
- 4B chọn đúng một bài cùng mệnh đề ở 37% số lần, trong khi LLM tìm được bài như vậy ngay trong 10 bài đầu của chính 4B ở 62%. Vậy vector đưa đúng bài vào danh sách nhưng hay xếp sai thứ tự.

**Giới hạn.** Người chấm là hai LLM (Claude, Codex), khớp nhau 74,6% trên 661 cặp Claude không cho là D; độ khớp của nhãn AI với người ở S3 là κ 0,70–0,75. LLM chấm có thể thiên về lựa chọn của một LLM khác, dù khác họ. Bài neo thuộc 04/2023–06/2025, tức nằm trong tầm kiến thức của các mô hình.

## 4. LLM đọc trực tiếp rồi dự báo (ghi trước khi chạy, 25/12/2026)

- **Mô hình**: phi-4 (14B, mốc kiến thức 06/2024). Chỉ dùng origin từ 01/07/2024, nên nó không thể nhớ kết cục. Điểm là log-odds Yes/No, không sinh văn bản.
- **Đọc gì**: câu mệnh đề và tối đa 12 bài đã xác nhận trong 28 ngày trước T, mỗi người một bài, 350 ký tự. Không cho biết ngày tháng, số đếm hay thứ hạng.
- **Năm câu hỏi cố định** (`reading/table.py`): có tăng không; có sự kiện sắp tới không; có phải phản ứng với một sự kiện vừa rồi không; có gây tranh cãi không; có ảnh hưởng tới số đông lập trình viên không. Không đổi câu hỏi sau khi thấy điểm.
- **H7 (chính)**: thêm năm điểm này vào T+X + S3 (chiếu ngược) + đếm 336 ngày, cùng bộ học boosting, làm giảm độ lệch Poisson của số tác giả ở h = 28. So trên cùng các hàng, học cuốn chiếu từ 07/2024.
- **Phụ**: AP trên ứng viên khi thêm riêng câu "có tăng không" vào logistic T; nhãn chặt.
- **Đối chứng**: (a) xáo năm điểm giữa các narrative trong cùng tuần; (b) thêm số bài đã cho đọc, vì độ dài phần đọc lộ ra số người.
- **Trình tự**: xem train (07/2024–06/2025) và validation trước. Chỉ mở test nếu H7 dương ở cả hai; tiêu chuẩn trên test là KTC 95% trên 0 ở cả khối 4 và 8 tuần. Nếu mở thì đây là lần xem test thứ ba, phải khai.
- **Cách đọc**: đạt → máy đọc trực tiếp khai thác được thông tin mà vector bỏ sót. Không đạt → với mô hình cỡ này, nội dung không thêm gì đo được; không suy ra cho mô hình lớn hơn hay cho con người.

### Kết quả H7: không đạt, test không mở (25/12/2026; `reports/tables/s7_read.md`)

6.614 narrative-tuần đủ điểm. Mã phân tích đã thử trước bằng điểm ngẫu nhiên: chênh quanh 0.

- **h = 28, giảm độ lệch khi thêm năm điểm đọc**: train −1,8% (khối 4: −3,5 đến −0,1), validation −0,3% (−1,3 đến 0,9). Điều kiện ghi trước là dương ở cả hai, nên dừng, **không mở test**. h = 14 và 7 cũng quanh 0.
- **Ứng viên, h = 28**: riêng câu "có tăng không" cho AP 0,062 (train, tỉ lệ nền 0,046) và 0,050 (validation, nền 0,059), tức gần như đoán bừa. Thêm vào logistic T: 0,180 → 0,176 và 0,255 → 0,236.
- Câu "có tăng không" tương quan 0,50 với log số người: mô hình chủ yếu nói lại độ lớn hiện tại, thứ số đếm đã có.
- **Phạm vi kết luận**: phi-4 nén 4-bit, hỏi thẳng, không huấn luyện, đọc tối đa 12 bài trích 350 ký tự, không biết ngày tháng. Không suy ra cho mô hình lớn hơn, mô hình được huấn luyện cho việc này, hay con người. Validation đã được dùng nhiều lần.
