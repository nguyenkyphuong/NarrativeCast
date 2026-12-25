**Kết luận hẹp nhất mà dữ liệu ủng hộ:** ở horizon 28 ngày, thêm V3 vào logistic thời gian + xã hội làm AP từ 0,238 xuống 0,236. Khoảng tin cậy (KTC) 95% của chênh lệch là [−0,015; 0,009] với khối 4 tuần và [−0,011; 0,012] với khối 8 tuần. H1 không đạt. Đây là kết quả về **giá trị tăng thêm ở khâu dự báo** khi cả hai vế đều dùng kho narrative đã dựng bằng ngữ nghĩa. [Kết quả test](/Users/phuong/Projects/narrativecast/reports/tables/s6_test.md)

### 1. Vì sao ngữ nghĩa chưa cải thiện AP?

Xếp theo sức nặng của bằng chứng. Mọi chẩn đoán dưới đây chỉ dùng dự đoán cuốn chiếu ngoài mẫu trên train.

| Hạng | Giải thích và bằng chứng | Chẩn đoán rẻ |
|---|---|---|
| 1. Bài toán và nhãn | Vào Top‑5 là biến cố **tương đối**. Narrative sát hạng 5 có thể lọt vào khi đối thủ giảm. Với nhãn chính, TX đạt AP 0,238 trên nền 0,037. Khi còn yêu cầu số tác giả ≥1,5 lần kỳ vọng theo thị phần, AP còn 0,045 trên nền 0,016, chỉ 33 ca dương. Đây là dấu hiệu mô hình nhận ra vị trí gần ngưỡng tốt hơn đà tăng. | Chia theo khoảng cách tới hạng 5 tại \(T\). Trong từng nhóm, đo tỷ lệ lọt Top‑5 và tỷ lệ đồng thời đạt ngưỡng tăng. [Độ nhạy](/Users/phuong/Projects/narrativecast/reports/tables/s6_sensitivity.md) |
| 2. Đặc trưng | Đếm mềm, đếm tác giả gần nghĩa và chiếu ngược 336 ngày vẫn chủ yếu đo mức hoạt động. Trên toàn kho, V3 giảm deviance 3,2% so với TX, nhưng riêng đếm cứng 336 ngày đã giảm 2,2%. V3 hơn đối chứng này 1,0%, KTC khối 8 [−0,9%; 3,1%]. | Giữ cùng lịch sử 336 ngày và cùng bộ học ở hai vế. Đếm số lần thêm S đảo thứ tự đúng giữa một ca dương và một ca âm gần biên. [Đối chứng H2](/Users/phuong/Projects/narrativecast/reports/tables/s6_h2.md) |
| 3. Tập ứng viên | Phải có ≥2 tác giả trong 28 ngày và chưa nổi bật. Narrative chưa vào kho hoặc mới có một tác giả không được chấm. Ngay trên train, lợi ích dự báo số đếm rõ hơn trên toàn kho so với riêng ứng viên. | Trong kho đóng băng tại \(T\), đếm số narrative nổi bật tương lai đi từ ba nhóm: 0–1 tác giả, ứng viên hợp lệ, đã nổi bật. Báo riêng độ phủ của tập ứng viên. [Thiết kế S5](/Users/phuong/Projects/narrativecast/docs/05_design.md:169) |
| 4. Bộ học và mục tiêu | Logistic cuối chỉ nhận một số \(\delta=\log\hat\lambda_{TXS}-\log\hat\lambda_{TX}\). Sửa kỳ vọng số tác giả có thể giảm sai số đếm mà giữ nguyên thứ hạng, nhất là khi đối thủ cũng được sửa cùng chiều. | Theo từng tuần, đối chiếu mức giảm deviance với số ứng viên đổi chỗ trong năm vị trí dự báo đầu. [Mô hình cường độ](/Users/phuong/Projects/narrativecast/src/narrativecast/forecast/intensity.py) · [Mã mô hình cuối](/Users/phuong/Projects/narrativecast/src/narrativecast/forecast/final.py) |
| 5. Lực thống kê và chọn mô hình | Có 159 nhãn dương train, nhưng chỉ 108 ở phần so 35 bộ. V3 đạt ΔAP +0,007 trên train ở 28 ngày. Chạy lại **cả luật chọn** theo thời gian cho −0,009. Thiếu lực giải thích độ bất định, chưa chứng minh tồn tại lợi ích bị bỏ sót. | Bỏ lần lượt từng khối 8 tuần, ghi bộ được chọn và dấu ΔAP ở khối kế tiếp. [Các lượt thử](/Users/phuong/Projects/narrativecast/reports/tables/s6_trials.md) |

### 2. Bốn giả thuyết kiểm được

- **Lịch sử ngắn:** ở narrative sinh trong ≤28 ngày, mượn lịch sử của narrative gần nghĩa giảm deviance nhiều hơn ở nhóm lâu đời. Kiểm trực tiếp chênh lệch hiệu ứng giữa hai nhóm, cùng đối chứng đếm cứng.
- **Số lượng toàn kho:** thêm S vào mô hình đã có lịch sử 336 ngày làm giảm deviance số tác giả 28 ngày trên mọi narrative, kể cả hàng có số đếm bằng 0.
- **Phát hiện và theo dõi:** ghép theo embedding tăng F1 của quyết định “cùng mệnh đề qua hai tuần” so với ghép từ vựng. Chấm mù các cặp, gồm cả bài bị bỏ gán và các mệnh đề cùng chủ đề nhưng trái nghĩa.
- **Nguồn ngoài:** số bài báo gần nghĩa đã công bố và thu được trước \(T\) cải thiện dự báo tăng mạnh so với chỉ thêm tổng lượng tin cùng nguồn. Chọn nguồn, độ trễ và đối chứng trên train.

### 3. Học từ số đếm rồi suy ra xác suất Top‑K

Đề xuất hồi quy nhị thức âm phân cấp trên **toàn kho**, học trực tiếp số tác giả phân biệt \(A_i\) trong cả horizon. Dùng mức gần đây, lịch sử 336 ngày và đà làm \(x_i\); co hệ số riêng của narrative về trung bình:

\[
 A_i\sim NB(\mu_i,\phi),\quad
 \log\mu_i=\alpha+u_i+\beta^\top x_i+g_T,\quad u_i\sim N(0,\tau^2).
\]

\(g_T\) là biến động hoạt động chung của kỳ dự báo. Học bằng log-likelihood số đếm trên các kỳ đã chín. Học thêm xác suất đạt sàn ba thread bằng logistic có phạt, \(P(R_i\ge3\mid A_i,x_i)\).

Tại \(T\), mô phỏng đồng thời cả kho \(B\) lần, mỗi lần dùng chung một mẫu \(g_T\). Xác suất cho ứng viên \(i\) ở 28 ngày là

\[
\hat p_i=B^{-1}\sum_b \mathbf1\!\left[
 A_i^{(b)}\ge5,\ R_i^{(b)}\ge3,\
 \sum_{j\in\mathrm{kho}(T)}\mathbf1(A_j^{(b)}>A_i^{(b)})<5\right].
\]

Công thức giữ đúng luật hòa và tính cả đối thủ đang nổi bật. Chỉ lọc ứng viên khi xuất dự báo.

### 4. Xác nhận sau khi test đã mở

Thu Hacker News **từ 2027 trở đi**. Trước tuần đầu, khóa mã, ngày kết thúc, quy tắc cập nhật và một giả thuyết chính: mô hình đếm trên vượt logistic T về AP gộp ở 28 ngày. Niêm phong xác suất mỗi tuần trước khi nhãn chín. Đạt khi cả hai KTC ghép cặp theo khối 4 và 8 tuần có cận dưới trên 0. Các giả thuyết ngữ nghĩa ở mục 2 là phụ.

Trên train, cặp H1 cũ có MDE 0,055–0,057 ở lực 80% cho 47 tuần. Theo xấp xỉ \(1/\sqrt n\), phát hiện ΔAP 0,03 cần khoảng \(47(0,056/0,03)^2\approx164\) tuần. Đây là mốc lập kế hoạch. Trước khi khóa, mô phỏng lại **đúng cặp mới** trên train, lấy nguyên khối tuần cùng mọi narrative, kiểm tỷ lệ báo nhầm và lực của tiêu chuẩn hai KTC. [Ước lượng lực gốc](/Users/phuong/Projects/narrativecast/reports/tables/s6_train.md)

### 5. Những việc sẽ thành dò kết quả

Không dùng 2026 để chọn horizon, ngưỡng tăng, nhóm tuổi, bộ gán, mô hình hay độ dài khối. Không nâng H2 thành bằng chứng riêng cho ngữ nghĩa, chọn các case thắng để cứu H1, chia ngẫu nhiên các tuần chồng lấn, hoặc xem dần test mới rồi dừng khi KTC vừa vượt 0.