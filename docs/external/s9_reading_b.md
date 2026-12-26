# S9 — Đọc bài gốc, đợt B (26/12/2026)

Đọc toàn văn phần thân: 9 bài. **Chỉ đọc được tóm tắt: Davis, Utushkin** (medRxiv và OpenReview trả 403, chặn truy cập tự động; không vượt). Số trang là trang của PDF đã đọc (`data/papers/`).

**Lưu ý chung:** không bài nào chứng minh cơ chế chính của ta (mốc nhãn dùng chung sai số đếm với đầu vào, hồi quy về trung bình). Đó là kết quả của riêng dự án; nếu cần nguồn cho hồi quy về trung bình thì phải tìm và đọc thêm.

## 1. Upadhyay 2026
(1) *Do Time-Series Foundation Models Forecast Index-Futures Returns? A Preregistered Evaluation of Models, Metrics, and Input Representations*; R. Upadhyay; arXiv, 2026. https://arxiv.org/abs/2611.12141
(2) Lợi suất NQ/ES 5–120 phút, mô hình nền chuỗi thời gian so với "không đổi".
(3) Tr.1: "0 of 160 model-representation-horizon-market cells beat no-change". Tr.9: luật quay về trung bình đạt RankIC trong ngày +0,348 (30 phút), RankIC gộp −0,026.
(4) Thước đo có thể tự sinh điểm; giả dược đảo dấu tái tạo ~95%. Đăng ký chỉ băm tại máy (tr.4); thống kê gộp của tập mù đã bị in trước khi khóa.
(5) Được: "một thước đo xếp hạng trong ngày cho điểm dương cả khi không có khả năng dự báo hướng; nên kèm null". Không: coi đó là cùng cơ chế với nhãn của ta (ở đây do trừ trung bình trong ngày), hay là kết quả về mạng xã hội.
Ghi chú cũ: đúng.

## 2. Lin và cs. 2026
(1) *Large Language Models for Forecasting of Electricity Price Spikes*; L. Lin, J. Zhu, G. Lei, A. Wang, X. Lu; arXiv, 2026. https://arxiv.org/abs/2611.04354
(2) Đặc trưng LLM từ thông báo thị trường điện Úc, boosting, điểm Brier.
(3) Phát triển, 24 giờ: LLM hơn đối chứng không văn bản +1,65% (0,54–2,74), luật thủ công +1,47% (tr.11–12). Giữ lại: +0,37% (−9,74 đến 1,39); tỉ lệ nền "1.56% on the holdout against 14.0% in development" (tr.1), 5 đợt.
(4) Đối chứng phải được khớp lại như nhau để tách hiệu chuẩn; khóa tại máy.
(5) Được: "lợi ích của đặc trưng LLM chưa được xác lập". Không: "phần cải thiện đã được chứng minh là do hiệu chuẩn lại". Câu đó do luật viết định trước; hậu nghiệm "could not separate recalibration from resolution" (tr.1).
**Ghi chú cũ SAI** ("phần cải thiện chủ yếu đến từ hiệu chuẩn lại"): thiếu điều kiện trên.

## 3. Gracia 2026
(1) *Sealed bets on emerging research topics: a protocol for judging early detection…*; S. Gracia; preprint arXiv, 2026. https://arxiv.org/abs/2610.34245
(2) Chấm danh sách topic PubMed "mới nổi"; thắng = số bài gấp 3 sau 3 năm và ≥100.
(3) Hồi cứu 120 suất: 85 thắng, ngẫu nhiên cùng ứng viên 26,7 (tr.14). Cược niêm phong tới 2029–2030 mới chấm. Tr.8: "This can create an artificial correlation on the failure axis."
(4) **Gần lập luận của ta nhất:** mẫu số n(Y−1) của luật đã thấy trọn lúc đặt cược; tác giả nói vấn đề có thật, chưa giải quyết. Có đăng ký trước, từng có một kiểm chứng đọc tương lai (tr.12).
(5) Được: "mốc nhãn nhìn thấy lúc dự báo có thể tạo tương quan giả (Gracia nêu, chưa đo)". Không: "Gracia chứng minh"; không trích 85/120 như kết quả tiến cứu; bộ phát hiện không công bố.
Ghi chú cũ: đúng.

## 4. Ng và cs. 2022
(1) *Experimental Evaluation of Baselines for Forecasting Social Media Timeseries*; K. W. Ng, F. Mubang, L. O. Hall, J. Skvoretz, A. Iamnitchi; arXiv. https://arxiv.org/abs/2210.05847
(2) Hoạt động theo giờ của chủ đề trên Twitter/YouTube, 3 bối cảnh, test 1 tuần mỗi bối cảnh.
(3) Tr.22: baseline dịch chuyển (lặp lại quá khứ) có sai số chuẩn hóa trung bình thấp nhất 0,2189 (tổ hợp 0,2334; ARIMA 0,3109). Tr.27: "it was still not universally the best"; kém đi khi cửa sổ dài.
(4) Chỉ về baseline giữ nguyên; không có KTC.
(5) Được: "lặp lại quá khứ là baseline cạnh tranh cho hoạt động theo chủ đề". Không: "luôn tốt nhất" (ARIMA thắng ở một số thước đo khối lượng).
Ghi chú (09 §6) "rất mạnh": cần kèm điều kiện.

## 5. Wang, Kang, Petropoulos (arXiv v4, 2024)
(1) *Combining Probabilistic Forecasts of Intermittent Demand*. https://arxiv.org/abs/2304.03092
(2) Doanh số thưa M5 (Walmart), 28 ngày, gộp 9 phương pháp bằng tổ hợp tuyến tính phân phối.
(3) Tr.19: trung bình đều tốt nhất trong các tổ hợp theo log score và Brier; theo DRPS thì tổ hợp tối ưu DRPS hơn (1,014 so 1,124). Tr.11: "simple averaging (SA) is commonly challenging to beat".
(4) Không bàn nhãn hướng, rò rỉ.
(5) Được: "trung bình đều các dự báo xác suất là lựa chọn vững". Không: dùng làm căn cứ cho **trung bình hình học** của dự báo điểm (bài chỉ gộp tuyến tính CDF); không nói trung bình đều luôn thắng.
Ghi chú cũ: đúng nhưng đây là bán lẻ, không phải mạng xã hội.

## 6. Zhang & Stadie 2026
(1) *Temporal Leakage in LLM Backtesting: Measurement, Validation, and Adjusted Scores*; TMLR 11/2026. https://arxiv.org/abs/2608.02985
(2) Đo rò rỉ tri thức khi LLM dự báo lùi câu hỏi nhị phân.
(3) Tr.1: "We show this check is uninformative." 4/5 mô hình đầu bảng "trượt" kiểm tra trước/sau dù mọi câu giải sau mốc; tr.4: biểu đồ phẳng cũng không chứng minh sạch. Mô hình song sinh: chênh ở mốc +0,052, lạm phát thật theo câu +0,024 (tr.9).
(4) Rò rỉ; có đăng ký trước.
(5) Được: "so điểm trước/sau mốc huấn luyện không đủ để loại hay kết luận rò rỉ". Không: áp số của họ vào ta (ta không dùng LLM để dự báo số); không nói mọi backtest LLM đều rò rỉ.
Ghi chú cũ: đúng.

## 7. McDermott và cs. 2024
(1) *A Closer Look at AUROC and AUPRC under Class Imbalance*; McDermott, Zhang, Hansen, Angelotti, Gallifant; NeurIPS 2024. https://arxiv.org/abs/2401.06091
(2) Lý thuyết, mô phỏng, dữ liệu công bằng thuật toán.
(3) Tr.1: "AUPRC is not generally superior in cases of class imbalance." AUPRC ưu tiên sửa lỗi ở điểm cao và nhóm có tỉ lệ dương cao (tr.2); không biết bối cảnh triển khai thì dùng AUROC (tr.8).
(4) Không liên quan nhãn hướng hay rò rỉ.
(5) Được: "chọn AP/AUPRC theo mục đích (ưu tiên đầu danh sách), không phải vì lớp lệch". Không: "AUROC luôn tốt hơn"; không dẫn cho RPS/CRPS.
Ghi chú cũ: đúng.

## 8. Davis và cs. 2026 — CHỈ TÓM TẮT
(1) *Multi-season evaluation and analysis of categorical trend forecasts of influenza hospital admissions in the United States*; J. T. Davis và nhiều đồng tác giả; medRxiv (preprint, chưa bình duyệt). https://doi.org/10.64898/2026.08.31.26361843
(2) Dự báo FluSight 2024–26: xác suất cho 5 hạng mục hướng/độ lớn thay đổi theo tuần.
(3) Chấm bằng RPSS, Brier skill, so với mốc xác suất đều. Tóm tắt: "Forecasts were most accurate during stable periods and least during periods of rapid change". Không có số trang, chưa đọc số.
(4) Tiền lệ chấm hướng theo hạng mục; đa số mô hình đánh giá thấp xu hướng quan sát.
(5) Được: "RPS dạng skill đã được dùng để chấm dự báo hướng theo hạng mục (dịch cúm)". Không: nêu số, định nghĩa ngưỡng, baseline khác; mốc xác suất đều là mốc yếu.

## 9. Utushkin & D'yakonov 2026 — CHỈ TÓM TẮT
(1) *Better Forecasts, Barely Better Rankings: Time-Series Foundation Models on Item Engagement Streams*; **poster ở workshop** "Foundation Models for Temporal Systems", NeurIPS 2026. https://neurips.cc/virtual/2026/poster/175143
(2) Lượt nghe 2,8 triệu bài hát (Yambda), video ngắn (KuaiRand); xếp hạng 20 nghìn mục mới.
(3) "no model improves NDCG@100 by more than +0.003 over the last observed count at any horizon". Ngoài top-100: mô hình nền +0,015–0,022, boosting trong miền +0,030–0,036.
(4) Baseline giữ nguyên rất khó thắng ở đầu bảng.
(5) Được: câu trên kèm "ở đầu bảng; phần đuôi vẫn cải thiện được". Không: ghi "NeurIPS 2026" như bài hội nghị chính; không suy sang narrative.
**Ghi chú cũ SAI/thiếu:** là bài workshop; "không mô hình" gồm cả LightGBM; bỏ sót lợi ích ở đuôi.

## 10. Hewamalage, Ackermann, Bergmeir 2023
(1) *Forecast evaluation for data scientists: common pitfalls and best practices*; DMKD 37:788–832. https://doi.org/10.1007/s10618-022-00894-5 (đọc bản arXiv v2, https://arxiv.org/abs/2203.10716)
(2) Bài hướng dẫn đánh giá dự báo **điểm**.
(3) Tr.11: "without comparing against it, quality of more complex models cannot be meaningfully assessed" (nói về naive). Tr.9: trên bước ngẫu nhiên, mọi phần hơn naive là do may.
(4) Baseline giữ nguyên; rò rỉ khi chuẩn hóa cả chuỗi và giữa các chuỗi (tr.13–14); kiểm định ý nghĩa.
(5) Được: dẫn cho đánh giá rolling-origin, baseline naive, tránh rò rỉ. Không: dẫn cho RPS/CRPS (chỉ nhắc qua) hay hồi quy về trung bình.
Ghi chú cũ: đúng.

## 11. Kapoor & Narayanan 2023
(1) *Leakage and the reproducibility crisis in machine-learning-based science*; Patterns 4(9):100804. https://doi.org/10.1016/j.patter.2023.100804 (đọc bản PMC10499856)
(2) Khảo sát rò rỉ, phân loại 8 kiểu, ca dự báo nội chiến.
(3) Tóm tắt: "17 fields where leakage has been found, collectively affecting 294 papers". Sửa rò rỉ thì mô hình phức tạp không hơn đáng kể hồi quy logistic (mục case study; bài không đánh số trang).
(4) Rò rỉ thời gian (L3.1), tiền xử lý trên cả train và test (L1.2); đề xuất "model info sheet".
(5) Được: dùng làm khung bảng rà soát rò rỉ. Không: ghi 329 bài (số của bản arXiv v1); không nói bảng của ta là model info sheet đầy đủ (21 câu).
Ghi chú cũ: đúng.
