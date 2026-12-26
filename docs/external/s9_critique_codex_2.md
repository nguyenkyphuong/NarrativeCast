### 1. Bảy lỗi vòng một

| Lỗi | Kết quả kiểm lại |
|---|---|
| 1. Hai bài toán Top‑5 | **Sửa một phần.** Câu 8 đã tách đúng hai bài toán, nhưng câu 4 vẫn viết “Với bài toán xếp hạng Top-5, narrative còn phải xuất hiện ở ít nhất 3 thread.” Điều kiện ba thread chỉ áp dụng cho H1. Top‑5 toàn kho có sàn số người nhưng bỏ điều kiện thread. [QA.md:19](reports/QA.md:19) · [Quy ước Top‑5](docs/09_forecast.md:86) |
| 2. Gọi ba đợt dự báo là bằng chứng sạch | **Slide và lời nói đã sửa đúng**, có ngày công khai 25/12 và phân biệt phần đã có trong kho. Mở đầu báo cáo vẫn dễ gây hiểu nhầm với cụm “một bộ dự báo đã công khai trước khi biết kết quả”. Nên đổi riêng cụm đó thành “đã công khai trước khi cả ba kỳ kết thúc”. [report.tex:36](reports/paper/report.tex:36) · [slides.tex:209](reports/slides/slides.tex:209) |
| 3. Điểm trọng tài −3,7% | **Đã sửa đúng.** Câu 11 phân biệt xác suất đã lưu (−11,3%) và sau hiệu chỉnh tần suất (−3,7%). [QA.md:47](reports/QA.md:47) |
| 4. Ví dụ từ 5 lên 7 người | **Đã sửa đúng.** Báo cáo đã thêm điều kiện “nếu tổng hai kỳ bằng nhau”. [report.tex:79](reports/paper/report.tex:79) |
| 5. Quy nguyên nhân cho nhiễu đếm | **Câu 5 đã sửa đúng**, nhưng câu 11 vẫn viết “Em coi việc tìm ra vì sao nó sai là phần đáng giá nhất, vì rất nhiều bài toán cũng gán nhãn kiểu "tăng so với hiện tại".” Phép chia tác giả cho thấy kết luận đổi khi đổi mốc đo. Nguyên nhân vẫn là giả thuyết. [QA.md:23](reports/QA.md:23) · [QA.md:47](reports/QA.md:47) |
| 6. Khẳng định ngữ nghĩa là bắt buộc | **Chưa sửa hết.** Tóm tắt vẫn viết “Biểu diễn ngữ nghĩa cần thiết để tìm ra narrative, còn khi dự báo thì chỉ thêm được rất ít.” Phép thử chỉ cho thấy embedding tìm đúng nhiều hơn BM25 trên 300 bài đã dùng khi chọn mô hình. Thân bài có nói rõ việc dùng lại mẫu, câu 14 của QA còn thiếu. [report.tex:25](reports/paper/report.tex:25) · [QA.md:59](reports/QA.md:59) · [07_disclosure.md:29](docs/07_disclosure.md:29) |
| 7. Diễn giải mức hơn 11,5% | **Đã sửa đúng trong lời nói.** Trang 9 nói rõ đây là mức giảm sai số của xác suất. [loi_noi.md:21](reports/slides/loi_noi.md:21) |

Ba câu hỏi bổ sung đã được trả lời đúng ở QA 15–17. Trong ba đề nghị trình bày, hai kết quả Top‑5 đã lên đầu phần kết quả và slide đã có trục ngày. Ca 27/04 còn thiếu bước **cho xem dự báo trước khi bật thực tế**. Lời nói đi thẳng tới “Ở dòng được chọn, hệ thống đoán 49 người và thực tế là 52.” Ảnh đã bật kết quả, dù có đủ hai xác suất để giải thích ngay trên ca này: 72% tăng và 96% vào Top‑5, thực tế hạng 2. [loi_noi.md:17](reports/slides/loi_noi.md:17) · [Ảnh trên slide](reports/figures/s8_demo_thuc_te.png)

### 2. Lỗi do cách sửa và ý lặp

- **Ghép chỉ số của hai mô hình.** “Mô hình xếp hạng tốt nhất đạt average precision 0,245, trong khi chọn ngẫu nhiên được 0,037, và trung bình khoảng một trong năm ý nó xếp đầu là đúng (precision@5 từ 0,20 đến 0,21).” Mô hình đạt AP 0,245 có P@5 **đúng 0,20**. Bản có ngữ nghĩa đạt AP **0,236**, P@5 **0,21**. Con số 0,037 trong bảng là tỉ lệ nền. [report.tex:159](reports/paper/report.tex:159) · [Bảng H1](reports/tables/s6_test.md:26)
- **Lời chuyển trang sai với phép thử kế tiếp.** “Rồi em giữ nguyên bản dự báo đó và đổi người chấm.” Điều này đúng với trọng tài. Riêng phép chia tác giả ở trang kế tiếp dùng bản rút gọn học lại trên nhóm A. Chỉ khi so hai mốc A và B *trong phép thử đó* mới giữ nguyên dự báo. [loi_noi.md:21](reports/slides/loi_noi.md:21) · [Bảng chia tác giả](reports/tables/s7_halves_test.md:3)
- **QA 10 và 14 lặp cùng bằng chứng.** Câu 10 có “khớp từ khóa chỉ tìm đúng bài cùng ý 0,203, embedding 0,373”. Câu 14 nhắc lại “nếu chỉ khớp từ khóa thì tìm đúng bài cùng ý 20,3% số lần, dùng embedding thì 37,3%”. Giữ cặp số ở câu 14. Câu 10 đã có câu trả lời riêng về hệ thống và phép kiểm mốc đo. [QA.md:43](reports/QA.md:43) · [QA.md:59](reports/QA.md:59)

### 3. Hai câu nên nói tự nhiên hơn

- “Nên câu trả lời thật là một phần điểm về hướng nhiều khả năng đến từ đó, em chưa tách được bao nhiêu.” → “Em nghĩ nhiễu đếm có góp phần, nhưng em chưa đo được phần đó lớn bao nhiêu.” [QA.md:23](reports/QA.md:23)
- “Nếu chỉ nhớ một điều, em mong là điều này: khi nhãn là "tăng hay giảm so với hiện tại", hãy đo cái "hiện tại" đó thêm một lần bằng nguồn mà mô hình không thấy.” → “Lúc em đếm lại mốc hiện tại trên nhóm tác giả còn lại, mô hình mất lợi thế so với dự báo hằng số.” [loi_noi.md:33](reports/slides/loi_noi.md:33)