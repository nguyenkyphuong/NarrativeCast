### 1. Lập luận "đếm thiếu là điểm nghẽn" và lỗ hổng tính trần

**"Đếm thiếu" chưa phải điểm nghẽn chính:**
- *Tín hiệu yếu, không chỉ thiếu đếm:* Ở $h=28$, trần là 0,87 nhưng mô hình ngữ nghĩa đạt 0,71 (sát 0,70 không ngữ nghĩa, 0,67 hồi quy trung bình). Nghiêm trọng hơn, lợi ích ngữ nghĩa (giảm 8% sai số ở nhãn chính) rớt còn 0,5% ở nhãn thứ hai — dấu hiệu mô hình học **sai số bộ gán chính**, không phải động lực thật.
- *FP và chồng lấn hại hơn bỏ sót đều:* Poisson thinning giữ cấu trúc $\lambda_t\mapsto p\lambda_t$ (giảm SNR theo $\sqrt{p}$), còn 25% FP gây chệch suy luận hạ nguồn ([Egami et al., 2023](https://arxiv.org/abs/2306.04746)). Ngoài ra, 31/62 ca sót (21 gần narrative khác bị loại + 10 gán nhầm) cho thấy **200 narrative chồng lấn**, không chỉ thiếu recall.

**Lỗ hổng tính trần:**
- *Bỏ qua quá phân tán:* Người dùng tụ nhóm theo chủ đề nóng nên $\text{Var}(Y)\gg\mathbb{E}[Y]$. Trần Poisson thổi phồng khả năng dự báo và làm méo tỉ lệ "phần giải thích được" ở bước (0).
- *Trần oracle lẫn sốc ngoại sinh:* Giả định biết trước $\lambda_{t+h}$ bỏ qua tin tức mới trong 7–28 ngày; ngoại suy "gấp đôi tác giả $\to$ 0,93" giả định nhân đôi tín hiệu sạch mà không tăng FP.

### 2. Khi nào nâng độ phủ làm tệ đi và đo gì sớm, rẻ nhất?

**Nâng độ phủ (top-$K$ + nới bán kính) làm tệ đi khi:**
- *FP phình mạnh và nhiễu chéo:* Xét $K$ ứng viên trên 200 narrative mất cân bằng làm FP nhân nhanh; bài chung chung bị gán chéo, tạo tương quan giả giữa chuỗi lân cận.
- *Sai số phụ thuộc trạng thái:* Khi narrative bùng nổ hoặc đổi từ vựng, nới ngưỡng kéo đề cập thoáng qua, làm loãng tín hiệu dẫn dắt và tăng khớp định kiến LLM 14B.
- *Quá khớp ngưỡng:* Chỉnh bán kính/$K$ trên mẫu nhỏ dễ thiên vị narrative lớn, hỏng đuôi dài (trung vị 6 tác giả).

**Đo sớm, rẻ nhất (mẫu phân tầng 20–30 narrative $\times$ vài tuần trước khi chạy lại 40 tháng):**
1. Đo *Precision–Recall* tách "ngoài bán kính" vs "top-2..$K$" và *tỷ lệ gán chéo*; dừng nếu tương quan với đếm chuẩn (hoặc $\text{Precision}^2\times\text{Recall}$) không tăng.
2. So *Precision/Recall* giữa tuần bùng nổ và tuần yên ắng để phát hiện sai số biến thiên theo thời gian.
3. Kiểm tra lại lợi ích ngữ nghĩa trên lát cắt này bằng **bộ gán độc lập**: nếu vẫn ~0%, nâng độ phủ không giải quyết gốc rễ.

### 3. Một hướng hiệu quả hơn cho cùng công sức

**Chọn đúng một cách:** Chuyển sang **ước lượng tần suất hiệu chỉnh sai số đo (Quantification / DSL–PPI)** dùng **bộ phân loại đa nhãn xác suất mềm** chưng cất từ mẫu chấm tay phân tầng, thay vì chạy lại LLM 14B gán cứng top-$K$ trên 40 tháng ([Egami et al., 2023](https://arxiv.org/abs/2306.04746); [Igiraneza et al., 2025](https://arxiv.org/abs/2507.06061)).

**Lý do:** Cùng ngân sách nhưng xử lý ba gốc rễ: (i) đa nhãn mềm gỡ 31/62 ca cạnh tranh đơn nhãn, giảm phương sai ở trung vị 6 tác giả; (ii) dồn công sức vào mẫu chấm tay theo thời gian để khử thiên lệch tổng hợp, thoát lệ thuộc precision 75% của LLM 14B; (iii) chạy nhanh để kiểm định độ nhạy.

### 4. Đánh giá dự báo đúng khi nhãn tương lai có sai số đo

- **Thước đo cho đếm quá phân tán:** Bỏ AUC hướng (thưởng hồi quy trung bình như thinning 0,64$\to$0,68 chỉ ra), nhưng **không dùng Poisson deviance hay trần Poisson**. Dùng quy tắc chấm điểm nghiêm ngặt như **Negative Binomial log-score** hoặc **discrete CRPS chuẩn hóa thang đo** ([Bolin & Wallin, 2023](https://doi.org/10.1214/22-STS864); [Waghmare & Ziegel, 2025](https://arxiv.org/abs/2504.01781)). Nếu chấm hướng/Top-$K$, so với **nền làm mượt nhiều tuần** thay vì $y_t$ thô.
- **Khử sai số đo ở nhãn tương lai:** Chấm trên nhãn nhiễu bộ chính thưởng mô hình bắt chước lỗi bộ gán ([Ferro, 2017](https://doi.org/10.1002/qj.3115), bài nền tảng). Dùng **Prediction-Powered Inference** ([Angelopoulos et al., 2023](https://doi.org/10.1126/science.adi6000)) với mẫu chấm tay ở validation/test để ước lượng hiệu điểm không chệch kèm khoảng tin cậy (block bootstrap theo tuần), và yêu cầu lợi ích ngữ nghĩa **dương trên bộ gán độc lập**.

### 5. Ba điểm hội đồng khó tính sẽ tấn công

1. **Lợi ích ngữ nghĩa là ảo ảnh bộ gán:** Giảm 8% ở nhãn chính nhưng còn 0,5% ở nhãn thứ hai sẽ đánh sập luận điểm cốt lõi nếu thiếu kiểm chứng trên nhãn chấm tay.
2. **Rò rỉ tương lai và chỉnh nhiều vòng:** Nếu 200 narrative, embedding hay bán kính rút trên cả 40 tháng thay vì đến $T$, đánh giá bị rò rỉ hậu nghiệm (và bỏ sót narrative mới); sửa pipeline nhiều vòng trên validation gây quá khớp thiết kế.
3. **Trần ảo, hiệu ứng mỏng, lệch mục tiêu:** Trần Poisson sai giả định; chênh lệch 0,71 vs 0,70 thiếu kiểm định; đổi sang dự báo đếm nhưng phải giữ đầu ra **Top-$K$ narrative nổi bật, kiểm chứng được**.

*Ghi chú: Các link arXiv/DOI đã xác minh qua tìm kiếm web từ nguồn gốc, nhưng phiên này không mở trực tiếp toàn văn PDF ("chưa kiểm" toàn văn).*
