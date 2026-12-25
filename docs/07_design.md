# S6b — Cải thiện dự báo và kiểm lại vai trò của ngữ nghĩa

Trạng thái: **bản thiết kế, chưa khóa; phần dự đoán ở §2 đã trượt validation.** Mọi con số thăm dò dưới đây đo trên train. Test 2026 của chủ đề AI viết phần mềm đã mở ở S6, nên không được dùng để chọn hay để xác nhận điều gì ở đây.

## 1. Nghiên cứu nói gì

Nguồn: `docs/external/s7_research/` (bốn báo cáo), `s7_deep_research_agy.md`, `s7_method_critique_codex.md`. Dấu ✔ là bài tôi đã đối chiếu tóm tắt gốc; các bài còn lại mới dựa vào báo cáo của agent.

1. **Kết quả âm của S6 không lạ.** Trên Time-MMD, thay văn bản bằng văn bản khác chỉ đổi MSE trung bình dưới 0,5%; phần lợi từng công bố đến từ một cột số đi kèm (2608.22321 ✔). Lợi ích của văn bản phụ thuộc điều kiện: mô hình số yếu, đủ dữ liệu, văn bản mang thông tin bổ sung (2506.21611 ✔).
2. **Phải đối chứng bằng số đếm của chính các văn bản đó.** Giá điện: tin tức giảm MAE 3,6%, riêng số đếm đã giảm 3,0%, phần thêm không có ý nghĩa; với thông báo vận hành, hai trong ba cách dùng LLM vẫn hơn số đếm 0,1–0,5% (2610.32379 ✔). Đây gần như là H2 của S6.
3. **Văn bản có ích nhất khi lịch sử không có hoặc không nói lên gì, hoặc khi nó mang thông tin từ bên ngoài.** Đặc trưng S1–S5 của ta tóm tắt lại chính các bài đã được đếm.
4. **Nhãn hiếm làm mất thông tin.** Học trên số đếm của mọi narrative rồi suy ra Top-K là hướng được cả báo cáo tài liệu lẫn Codex đề xuất độc lập. Chưa tìm được công trình nào đo trực tiếp trên bài toán giống của ta.
5. Mức lợi hợp lý cần kỳ vọng: vài phần trăm sai số. Không có cơ sở để hứa nhiều hơn.

## 2. Phần dự đoán

Với mỗi narrative i còn sống trong kho tại T: số tác giả tương lai theo phân phối nhị thức âm, trung bình λ̂ᵢ (mô hình cường độ đã có), độ phân tán ước lượng từ các kỳ đã chín trước T. Mô phỏng cả kho, đếm tỉ lệ lần i có ≥ 5 tác giả và nằm trong Top-5 (tính cả narrative đang nổi bật). Sau đó lấy **trung bình logit với logistic T, trọng số bằng nhau**.

Thăm dò trên train (h = 28: 1.409 hàng, 119 dương; h = 14: 1.493 hàng, 86 dương), không dùng ngữ nghĩa:

| AP | Quay về TB | Logistic T | Mô phỏng (T+X) | Trung bình |
|---|---|---|---|---|
| h = 28 | 0,199 | 0,222 | 0,245–0,250 | 0,236 |
| h = 14 | 0,205 | 0,205 | 0,239–0,247 | 0,225 |

Trung bình trừ logistic T: h = 28 là +0,014 (khối 4: −0,006 đến 0,041; khối 8: −0,004 đến 0,041); h = 14 là +0,020 (−0,003 đến 0,044; 0,000 đến 0,041). **Chưa có ý nghĩa.** Ở h = 28 nửa sau của train còn kém logistic T (0,213 so với 0,227).

Còn phải làm: điều kiện ≥ 3 thread (bản thăm dò bỏ qua); một hệ số chung cho biến động của cả tuần; mục tiêu tăng trưởng riêng cho nhãn chặt; đo hiệu chuẩn.

**Kết quả (25/12):** bản đủ luật nhãn hơn logistic T trên train, có ý nghĩa ở h = 28 và 14, nhưng **không lặp lại trên validation** (−0,019 ở h = 28). Chi tiết: `s6b_log.md`. Không mang sang test.

## 3. Phần ngữ nghĩa

Ngừng thêm biến thể hình học embedding. Tối đa **ba** tín hiệu, chốt định nghĩa trước khi đo:

- **E1. Sự kiện từ ngoài narrative**: số bài gốc (story) trên toàn Hacker News trong 14 ngày trước T, kể cả ngoài chủ đề, gần nghĩa với mệnh đề và dẫn tới một trang phát hành hay tin tức mới. Dữ liệu đã có sẵn ở `data/raw`.
- **E2. Sự kiện sắp tới**: LLM đọc bằng chứng đến T và trả lời có mốc nào nằm trong [T, T+28) hay không. Dùng mô hình có mốc kiến thức công bố; Llama 3.1/3.3 dừng ở 12/2023 nên train từ 01/2024 là sạch.
- **E3. Mượn mức của narrative gần nghĩa khi lịch sử ngắn**: co λ̂ᵢ về trung bình của láng giềng, càng ít lịch sử càng co nhiều.

Lý do cho E3: trên train, V3 giảm thêm độ lệch so với đếm 336 ngày 10,3% ở narrative 28–84 ngày tuổi (khối 8: 4,6–16,4) và 3,4% ở narrative từ 182 ngày (−0,3 đến 6,6). Đây là thăm dò, các KTC chồng nhau, và nhóm dưới 28 ngày không rõ (7,2%; −5,7 đến 22,4).

**Đối chứng bắt buộc** cho mọi tín hiệu: (a) số đếm của chính các văn bản đã dùng; (b) xáo văn bản giữa các narrative trong cùng tuần; (c) đếm cứng 336 ngày.

## 4. Xác nhận trên chủ đề chưa xem

- **Dữ liệu**: một chủ đề khác trên Hacker News, cùng giai đoạn, từ `data/raw` đã có. Chọn chủ đề chỉ theo số văn bản và số narrative đủ điều kiện, không xem nhãn hay kết quả dự báo. Chọn siêu tham số trên phần trước 2026; chấm phần 2026 một lần.
- **Giả thuyết chính (dự đoán), H3**: AP(trung bình) > AP(logistic T) ở h = 28.
- **Giả thuyết ngữ nghĩa, H4**: tín hiệu được chọn giảm độ lệch Poisson so với T+X cộng cả ba đối chứng, trên mọi narrative. Dùng số đếm vì có lực hơn AP.
- **Tiêu chuẩn**: KTC 95% trên 0 ở cả khối 4 và 8 tuần. Hai giả thuyết hiệu chỉnh Holm.
- **Đã loại**: Hacker News 2019–2022 (chủ đề gần như chưa có; mô hình đã biết giai đoạn đó); Reddit (chưa đọc được điều khoản); dữ liệu sau 21/12/2026 (8 tuần chỉ khoảng 13 nhãn dương, chỉ dùng để demo).
- **Giới hạn phải nói**: cùng nền tảng, cùng giai đoạn, nên đây là xác nhận sang chủ đề khác, chưa phải sang cộng đồng khác.

## 5. Tự phản biện

1. *Đổi phương pháp sau khi thua là dò kết quả.* Đúng nếu chấm lại trên test cũ. Vì vậy test cũ chỉ còn là thăm dò, và số của S6 giữ nguyên trong báo cáo.
2. *Chủ đề mới có thể quá thưa.* Phải đếm trước khi cam kết. Nếu không chủ đề nào đủ, H3 và H4 chỉ báo cáo ở mức thăm dò.
3. *Lực thấp.* Mức lợi khoảng 0,015–0,02 AP nằm dưới MDE của S6 (0,057 với cặp H1; cặp mới phải tính lại). Rất có thể H3 không đạt dù phương pháp tốt hơn thật. Tính MDE trước khi khóa; cân nhắc gộp nhiều chủ đề.
4. *Chi phí GPU* cho khâu LLM kiểm khớp. Đo trên mẫu nhỏ trước; thuê GPU thì phải hỏi người dùng.

## 6. Điều kiện dừng

Trên train, nếu tín hiệu ngữ nghĩa không hơn cả ba đối chứng thì **không** mang sang chủ đề mới; H4 khi đó được trả lời là "không" ở mức train. Báo cáo sẽ nói rõ ngữ nghĩa cần cho khâu phát hiện và theo dõi, và S7 đo phần đó bằng ablation.
