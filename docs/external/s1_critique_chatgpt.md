Nguồn: ChatGPT web, GPT-6.3 Astra (suy luận Cao), 2026-12-21. Prompt: prompts/outbox/s1_critique.md. Nội dung ngoài, đã được đối chiếu trong docs/DECISIONS.md.

# Phản biện thiết kế NarrativeCast

**Kết luận sơ bộ: Chưa nên khóa protocol để chạy test.** Ba vấn đề có thể làm mất giá trị khoa học của đồ án là tính hợp lệ của narrative, tính hợp lệ của nhãn và lực thống kê để kiểm chứng H1.

Kết quả pilot hiện chỉ chứng minh lịch sử tần suất có giá trị dự báo. Chưa có bằng chứng đáng kể về đóng góp của ngữ nghĩa.

## 1. Các lỗi nghiêm trọng nhất, xếp theo mức độ

### 1. Cụm ngữ nghĩa chưa chắc là narrative — Critical

Hai câu sau rất dễ nằm chung cụm.

- AI coding assistants improve developer productivity.
- AI coding assistants reduce developer productivity.

LLM đặt tên cụm thành một câu khẳng định có thể che giấu sự mâu thuẫn bên trong. Đây là hạn chế đã được nghiên cứu tại [EMNLP 2024](https://aclanthology.org/2024.emnlp-main.1171/). [ACL Anthology](https://aclanthology.org/2024.emnlp-main.1171/?utm_source=chatgpt.com)

**Sửa:** Định nghĩa narrative bằng đối tượng, mệnh đề và lập trường. Dùng mô hình kiểm tra quan hệ giữa văn bản và mệnh đề đại diện. Cho phép loại cụm không đạt.

**Kiểm tra:** Gán nhãn độc lập khoảng 500 cặp văn bản–narrative, phân tầng theo kích thước cụm và thời gian. Đo precision, recall, tỷ lệ lẫn lập trường, độ đồng thuận người chấm. Tự động chạy lại benchmark mỗi lần thay pipeline.

### 2. Nhãn chưa phản ánh chính xác “sắp nổi bật” — Critical

Vượt thị phần thứ K trong quá khứ không đảm bảo lọt Top-K tương lai. Một narrative có thể tăng mạnh nhưng vẫn đứng thứ 20 khi nhiều sự kiện lớn đồng thời xuất hiện.

**Sửa:** Tách hai biến cố.

- **Emergence:** Chưa thuộc Top-K hiện tại, lọt Top-K tương lai, đạt mức hỗ trợ tối thiểu.
- **Burst:** Tăng bất thường so với lịch sử của chính narrative.

Chọn Emergence làm nhãn chính nếu mục tiêu là dự báo thứ hạng nổi bật. Burst là phân tích bổ sung.

**Kiểm tra:** Lập bảng chéo hai nhãn, đo Jaccard, tỷ lệ bất đồng và đọc thủ công các trường hợp bất đồng.

### 3. Tâm đóng băng gây thiên lệch đo lường — Critical

Nearest-centroid luôn tìm được tâm gần nhất. Nếu không có ngưỡng từ chối, tỷ lệ unmatched bằng 0 một cách cơ học.

Ngoài ra, narrative thay đổi cách diễn đạt sẽ bị đếm thiếu. Narrative chung chung có thể hấp thụ nội dung mới. Đặc trưng cohesion có thể thắng đơn giản vì dự báo được khả năng văn bản tương lai được bộ gán nhãn nhận diện.

**Sửa:** Giữ tâm đóng băng để đảm bảo tính nhân quả, bổ sung ngưỡng cosine, khoảng cách giữa hai tâm gần nhất và kiểm tra mệnh đề. Xây dựng bộ đánh giá độc lập bằng người chấm.

**Kiểm tra:** Đo sai số gán theo cohesion, drift, kích thước và tuổi cụm. Kiểm tra H1 trên nhãn được xác minh độc lập.

### 4. Kiểm định nhị thức có thể tạo nhãn dương giả — Critical

Một story có thể sinh hàng trăm bình luận phụ thuộc nhau. Ba mươi bình luận cùng thread không tương đương 30 quan sát độc lập.

Thị phần nền cũng được ước lượng với sai số. Kiểm định hàng chục narrative mỗi tuần còn tạo vấn đề đa kiểm định.

**Sửa:** Bỏ điều kiện nhị thức khỏi nhãn chính. Đặt yêu cầu tối thiểu về số tác giả và thread độc lập. Với Burst, thử beta-binomial hoặc negative binomial có offset tổng lưu lượng, kiểm tra FDR nếu giữ diễn giải kiểm định.

**Kiểm tra:** Đo overdispersion, tỷ lệ đóng góp của thread lớn nhất và tỷ lệ nhãn đổi khi giới hạn mỗi tác giả/thread.

### 5. Rò rỉ thời gian vẫn chưa được kiểm soát đầy đủ — High

| Nguồn rò rỉ | Cách sửa và kiểm tra tự động |
|---|---|
| Nhãn train kéo sang validation/test | Assert \(T+h\leq\) mốc kết thúc split |
| PCA, chuẩn hóa, chọn đặc trưng toàn kỳ | Kiểm tra thời điểm fit của từng transformer |
| Calibration dùng nhãn chưa trưởng thành | Assert mọi nhãn hiệu chuẩn đã quan sát đủ horizon |
| Lọc cả thread vì comment tương lai chứa từ khóa | Chạy lại bộ lọc trên dữ liệu bị cắt tại T |
| LLM biết sự kiện tương lai | Khóa phiên bản, prompt, chỉ cho phép trích xuất thông tin có bằng chứng trong cụm |
| Văn bản bị sửa hoặc xóa | Kiểm tra snapshot và ghi rõ giới hạn backtest |

HN API cung cấp thời điểm tạo và thông tin cập nhật, nhưng timestamp tạo không chứng minh nội dung hiện tại giống nội dung tại T. [GitHub](https://github.com/HackerNews/API?utm_source=chatgpt.com)

Quy định embedding phát hành trước 2026 chỉ bảo vệ một phần giai đoạn test. Không đủ để tuyên bố mô phỏng triển khai thực tế từ 2023.

**Kiểm tra bắt buộc:** Thay đổi hoặc xóa toàn bộ dữ liệu sau T. Mọi ứng viên, đặc trưng và dự đoán tại T phải giữ nguyên.

### 6. Hungarian ép ghép sai danh tính narrative — High

Cụm có thể tách, nhập, biến mất hoặc xuất hiện mới. Ghép một-một tạo lịch sử giả, đặc biệt nguy hiểm với momentum và drift.

**Sửa:** Thêm ngưỡng từ chối, trạng thái birth/death, quan hệ split/merge và đối chiếu thành viên trong 21 ngày giao nhau.

**Kiểm tra:** Đo ID switch, tỷ lệ ghép yếu, độ ổn định qua nhiều seed và độ chính xác ghép trên mẫu gán tay.

### 7. Độ phủ narrative mới chưa thực sự đo được — High

Unmatched rate là tỷ lệ văn bản, không suy ra tỷ lệ narrative nổi bật bị bỏ sót.

**Sửa:** Chạy discovery độc lập trên cửa sổ tương lai chỉ để đánh giá, xác minh narrative nổi bật rồi đối chiếu với tập ứng viên tại T.

**Kiểm tra:** Báo cáo candidate recall, tỷ lệ narrative hoàn toàn mới và tỷ lệ đã tồn tại nhưng discovery bỏ sót.

## 2. Nhãn có phải hồi quy về trung bình hoặc nhiễu?

**Có nguy cơ rất lớn.** Loại Top-K theo 7 ngày gần nhất ưu tiên giữ lại những narrative vừa giảm ngẫu nhiên. Khi chúng phục hồi, mô hình có thể được thưởng vì dự báo hồi quy về trung bình.

Chạy ba thí nghiệm trên DEV trước khi khóa nhãn.

| Thí nghiệm | Mục đích |
|---|---|
| Mô phỏng multinomial với thị phần cố định, giữ tổng volume từng ngày | Đo số burst sinh ra hoàn toàn do ngẫu nhiên |
| Mô phỏng có overdispersion và phụ thuộc theo thread | Đánh giá nhiễu sát thực tế hơn |
| Baseline dự báo quay về trung bình 28–84 ngày | Xác định mức lợi ích từ mean reversion |

Phải chạy lại toàn bộ quy trình chọn ứng viên và tạo nhãn trên dữ liệu mô phỏng. So sánh prevalence, AP và Precision@5 với dữ liệu thật.

Nếu mô phỏng không có xu hướng vẫn tái tạo phần lớn kết quả pilot, cần thiết kế lại nhãn.

## 3. Cỡ mẫu test có đủ lực thống kê?

Giả sử dự báo mỗi thứ Hai và chỉ chấm các cửa sổ đủ dữ liệu.

| Horizon | Số origin | Origin cuối |
|---|---:|---|
| 3 ngày | 33 | 17/08/2026 |
| 7 ngày | 32 | 10/08/2026 |
| 14 ngày | 31 | 03/08/2026 |

Ngay cả khi có 60 ứng viên/tuần, h=7 tạo 1.920 dòng nhưng chỉ có 32 thời điểm dự báo. Các dòng dùng chung mẫu số, cạnh tranh thứ hạng và chịu cùng cú sốc sự kiện. Hai origin liên tiếp còn chia sẻ 75% cửa sổ đầu vào.

**Chưa đủ cơ sở kết luận test có power tốt.** Với chênh lệch pilot chỉ 0,002 AP, tôi đặc biệt nghi ngờ.

Cách ước lượng trước khi mở test:

1. Thu dự đoán rolling-origin ngoài mẫu trên DEV.
2. Bootstrap ghép cặp theo block 2, 4, 6 tuần, giữ nguyên toàn bộ ứng viên từng tuần.
3. Mô phỏng chuỗi dài 32 tuần với các mức cải thiện AP giả định 0,002–0,030.
4. Ước lượng tỷ lệ bác bỏ \(H_0\) qua 2.000 lần mô phỏng. Tìm MDE đạt power 80%.

Tính lại AP trên toàn mẫu bootstrap vì AP không cộng được theo tuần. Báo cáo độ nhạy theo độ dài block. Bootstrap không tạo thêm thông tin khi chỉ có vài block độc lập hiệu dụng. [Time-series bootstrap](https://bashtage.github.io/arch/bootstrap/timeseries-bootstraps.html). [arch 9.0.0](https://bashtage.github.io/arch/bootstrap/timeseries-bootstraps.html?utm_source=chatgpt.com)

Khóa một phép kiểm định chính h=7 với một cặp mô hình. Holm áp dụng cho nhóm giả thuyết phụ được xác định trước.

## 4. Baseline và đặc trưng nên thay đổi

| Thành phần | Quyết định |
|---|---|
| Logistic, LightGBM chỉ thời gian | Giữ, đối chứng chính |
| Mean reversion, EWMA nhiều cửa sổ | Bắt buộc thêm |
| Khoảng cách tới ngưỡng, thứ hạng hiện tại, tuổi cụm | Bắt buộc thêm vào đối chứng |
| Số tác giả, thread, entropy phân bố | Thêm baseline thời gian + xã hội |
| Poisson-Gamma | Giữ, kiểm tra overdispersion |
| BERTrend | Giữ dưới dạng adaptation, vì nguyên bản thiên về phát hiện xu hướng [arxiv.org](https://arxiv.org/abs/2411.05930?utm_source=chatgpt.com) |
| TabPFN | Tùy chọn |
| Chronos-2 | Hạ ưu tiên. Phân vị từng ngày không xác định phân phối tổng nhiều ngày và xác suất đồng thời thỏa mọi điều kiện nhãn [Hugging Face](https://huggingface.co/amazon/chronos-2?utm_source=chatgpt.com) |

### Đặc trưng ngữ nghĩa đáng đầu tư nhất

Xếp theo giả thuyết có triển vọng, chưa phải hiệu quả đã được chứng minh.

1. **Semantic diffusion:** Cùng mệnh đề xuất hiện trong nhiều ngữ cảnh và thread độc lập.
2. **Semantic neighborhood momentum:** Các narrative liên quan đang tăng trước narrative mục tiêu.
3. **Claim novelty:** Mức mới của mệnh đề so với kho lịch sử 90–180 ngày.
4. **Stance dynamics:** Tốc độ gia tăng phản biện và phân cực quanh mệnh đề.
5. **Centroid drift, cohesion:** Giữ để ablation, cảnh giác thiên lệch gán nhãn.

Tâm cụm PCA ưu tiên thấp vì dễ học nhận dạng chủ đề phổ biến trong train.

So sánh ba tầng **Time → Time + Social → Time + Social + Semantic** để cô lập đóng góp thực sự.

## 5. Mười câu hỏi vấn đáp khó nhất

| Câu hỏi | Ý trả lời cần đạt |
|---|---|
| 1. Làm sao chứng minh đây là narrative? | Benchmark mệnh đề và lập trường được gán nhãn độc lập. |
| 2. LLM có đang tự tạo narrative? | Mỗi mệnh đề phải có văn bản hỗ trợ, kiểm tra mâu thuẫn. |
| 3. Vì sao chọn 28 ngày? | Phân tích độ nhạy 14/28/56 ngày trên DEV. |
| 4. Nếu một thread tạo toàn bộ burst? | Đo concentration, yêu cầu hỗ trợ đa thread và tác giả. |
| 5. Nếu mô hình chỉ học hồi quy về trung bình? | So với mean-reversion baseline và null simulation. |
| 6. Nếu ngữ nghĩa thắng vì chính nó tạo nhãn? | Kiểm chứng trên nhãn độc lập và nhiều bộ gán. |
| 7. Narrative mới hoàn toàn thì dự báo thế nào? | Giới hạn dự báo ở ứng viên đã quan sát, công bố candidate recall. |
| 8. AP tăng nhưng Top-5 giảm thì sao? | Phân biệt chất lượng xếp hạng tổng thể và hiệu quả cảnh báo thực tế. |
| 9. Xác suất 0,7 có nghĩa gì? | Khoảng 70% dự báo tương tự phải xảy ra đúng biến cố trong horizon tương ứng. |
| 10. Nếu H1 không có ý nghĩa thống kê? | Báo cáo effect size, CI và MDE. Không đồng nhất thiếu bằng chứng với không có tác dụng. |

## 6. Điều kiện để tôi duyệt chạy test

- Xác minh chất lượng narrative và độ chính xác gán tương lai.
- Khóa định nghĩa nổi bật, K, ngưỡng hỗ trợ và quy tắc xử lý hòa hạng.
- Hoàn thành null simulation, kiểm tra leakage và power analysis.
- Lưu từng dự báo gồm `origin, narrative_id, claim, evidence, horizon, probability, rank, realized_share, y_true`.
- Khóa H1, comparator, calibration và cách tính chỉ số trước khi mở test.

**Nhận xét cuối:** Điểm yếu lớn nhất hiện nay nằm ở biến mục tiêu. Nếu chưa chứng minh được thứ mình dự báo thực sự là một narrative nổi bật, việc bổ sung mô hình mạnh hơn sẽ không giải quyết được vấn đề khoa học của đồ án.