# S9 — Đọc toàn văn 10 bài (phần A)

Đọc ngày 2026-12-26: toàn bộ phần thân mỗi bài (bỏ danh mục tham khảo; phụ lục chỉ đọc khi cần kiểm chứng). "Trang" là số trang của tệp PDF trong `data/papers/`. Câu trích đã đối chiếu tự động với văn bản PDF. Bảng số đối chiếu qua `pdftotext`, hình không đọc được.

"Mốc độc lập" = mốc của nhãn được đo bằng nguồn hoặc lần đếm không dùng chung với đầu vào. "Giữ nguyên" = baseline persistence (lấy mức vừa quan sát).

## 1. Zve, Bourgne, Ganascia (2026)
*Predicting Emerging Topics from Outliers: A Prospective Study of Weak Signals in Embedding Space*. Findings of AACL-IJCNLP 2026. <https://arxiv.org/abs/2609.29183>

- **Bài toán:** bài báo đang là outlier có sau này vào một topic chưa tồn tại không. Hai tập tin Pháp: 1.616 và 2.445 bài.
- **Số:** CV 5-fold F1 0,912 / 0,969 (tr. 7); forward-chaining cửa sổ 7 ngày 0,762 [0,65; 0,86] / 0,800 [0,66; 0,91], với 42 và 26 ca dương (tr. 7). "chronological scores are lower than cross-validated ones, since each model is trained on fewer articles" (tr. 7).
- **Nhãn:** đồng thuận 11 embedding trên quỹ đạo cụm về sau; ca "uncertain" bị loại cả khi chấm. Nhãn và đặc trưng hình học chung không gian, không mốc độc lập. Baseline "luôn dương", không giữ nguyên. Không nói nhãn huấn luyện đã biết tại mốc cắt chưa.
- **Được viết:** đánh giá theo thời gian cho F1 thấp hơn CV; tác giả coi CV là cận trên.
- **Không viết:** toàn bộ chênh lệch là do rò rỉ; đã được người kiểm định; dự báo mức narrative.

## 2. La Gatta, Postiglione, Gilbert, Linna Jr., Greenfield, Shaw, Subrahmanian (2026)
*DEEP: A Discourse Evolution Engine for Predictions About Social Movements*. AAAI-26 (IAAI), 40(47):40302–40308. <https://doi.org/10.1609/aaai.v40i47.41469>; bản đọc: <https://arxiv.org/abs/2511.01142>

**Lưu ý:** ojs.aaai.org lỗi 520; chỉ đọc arXiv v1, chưa đối chiếu bản AAAI.

- **Bài toán:** khối lượng và 28 cảm xúc #MeToo (433.016 bài Reddit, 121.849 tin), horizon 1–7 ngày.
- **Số:** F1 trung bình cảm xúc, 1 ngày: 0,797 Reddit, 0,930 tin (Bảng 2, tr. 5). Kết luận lại ghi 0,745 và 0,912 (tr. 6), không rõ tính gì.
- **Nhãn:** tăng/giảm khi ra ngoài μ ± 2σ: "represent the rolling mean and standard deviation computed over a 28-day historical window" (tr. 4). Mốc từ chính chuỗi đầu vào. Không baseline; không thấy mô tả chia train/test; đầu vào gồm sự kiện trong cửa sổ dự báo.
- **Được viết:** tiền lệ cho nhãn ba lớp tương đối với lịch sử 28 ngày.
- **Không viết:** DEEP hơn baseline; kết quả đã chống rò rỉ; DEEP bị thổi phồng (chưa kiểm).

## 3. Boutaleb, Picault, Grosjean (2024)
*BERTrend: Neural Topic Modeling for Emerging Trends Detection*. FuturED Workshop @ EMNLP 2024. <https://arxiv.org/abs/2411.05930>

- **Bài toán:** phát hiện tín hiệu yếu/mạnh tại thời điểm hiện tại. NYT 184.811 tin, arXiv 367.248 tóm tắt. Đơn vị: topic theo lát thời gian.
- **Số:** không có độ đo chính xác. Ngưỡng ghép cosine 0,7; phân vị 10 và 50 (tr. 4–6). "Quantitative results about weak signal analysis are very challenging to obtain due to the lack of established metrics" (tr. 6).
- **Nhãn:** noise/weak/strong theo độ phổ biến (cộng dồn số tài liệu, suy giảm mũ) và độ dốc trong cửa sổ. Đây là trạng thái, không có nhãn tương lai, mốc độc lập hay giữ nguyên.
- **Được viết:** khung phát hiện xu hướng theo luật, đánh giá định tính.
- **Không viết:** BERTrend dự báo xác suất; đã được kiểm định định lượng; đạt độ chính xác nào đó (phần kết nói "extensive evaluation" nhưng kết quả chỉ định tính).

## 4. Gerard, Blas, Luceri, Ferrara (2025)
*Cross-Platform Narrative Prediction: Leveraging Platform-Invariant Discourse Networks*. arXiv v2 (không thấy ghi nơi công bố). <https://arxiv.org/abs/2510.09464>

- **Bài toán:** narrative đang có ở nền tảng nguồn có đạt ≥10 bài ở nền tảng đích trong 3/7/14 ngày không. 5,7 triệu bài, 4 nền tảng.
- **Số:** AUC 3/7/14 ngày: 0,88/0,87/0,86; thêm ma trận chuyển nền tảng 0,94/0,94/0,92; đối thủ mạnh nhất (Fused) 0,69/0,74/0,79 (Bảng 2, tr. 7). "discourse networks substantially outperform all baselines across prediction horizons" (tr. 6).
- **Nhãn:** nổi lên = xuất hiện ở nền tảng khác (ngưỡng đếm tuyệt đối). Không có mốc độc lập hay giữ nguyên; baseline "Popularity" AUC 0,50.
- **Được viết:** dự báo được việc lan sang nền tảng khác theo horizon.
- **Không viết:** "nổi lên" của họ là tăng độ nổi bật; narrative của họ là mệnh đề có lập trường. Họ định nghĩa narrative là tập bài cùng một vấn đề/sự kiện (tr. 2); trích claim chỉ là bước chuẩn hóa. Ghi chú cũ sai ở điểm này.

## 5. Farr, Moody, Prochaska, Ng, Cruickshank, Starbird, West (2026)
*Temporal Narrative Monitoring in Dynamic Information Environments*. arXiv. <https://arxiv.org/abs/2603.17617>

- **Bài toán:** phát hiện, theo dõi narrative; không dự báo. 9.914 bài X, 2–7/1/2026. Đơn vị: cụm theo cửa sổ 12 giờ, bước 4 giờ.
- **Số:** ghép cụm khi cosine tâm > 0,85 (tr. 4); "we find that 91% of posts are in an appropriate cluster" (tr. 4), trên 1.033 bài gán tay; 37 narrative, trung vị 2 cửa sổ (tr. 5).
- **Nhãn:** không có tăng/giảm, mốc hay baseline.
- **Mâu thuẫn:** nói giữ danh tính khi similarity > 0,85 (drift ≤ 0,15) nhưng báo drift trung vị 0,32, tứ phân vị trên ≥ 0,43 (tr. 4–5). Không trích số drift.
- **Được viết:** tiền lệ embedding + HDBSCAN + nối cụm qua cửa sổ.
- **Không viết:** họ dự báo (chính bài nói chỉ hỗ trợ nhận biết và hiểu); 91% là độ chính xác tổng quát.

## 6. Karumuri, Corman, Liu, Garland (2026)
*Investigating Forecasting Capabilities of Narrative Networks on Emerging Stories*. arXiv v2. <https://arxiv.org/abs/2610.35628>

- **Bài toán:** dự báo cạnh mới ngày t+1 giữa các nút đã có (cửa sổ 14 ngày), ba sự kiện tin GDELT.
- **Số:** "Preferential Attachment is the strongest scorer on all three events" (tr. 5); AUC 0,785/0,755/0,793, hơn EdgeBank 11,3–14,5 điểm. Giao thức gồm cả cạnh lặp lại thì đảo ngược: EdgeBank 0,781 so PA 0,654 (tr. 6).
- **Nhãn:** cạnh xuất hiện ở t+1 và vắng trong cửa sổ; âm lấy ngẫu nhiên 5:1. Không có mốc độc lập (cùng bộ trích LLM). EdgeBank (nhớ cạnh cũ) là baseline đơn giản gần "giữ nguyên".
- **Được viết:** đổi định nghĩa mục tiêu/giao thức làm đảo xếp hạng; tác giả nói bậc nút có thể giải thích phần lớn lợi thế (tr. 8).
- **Không viết:** "baseline đơn giản thắng mô hình phức tạp". TGN chỉ chạy ở giao thức chuẩn và hơn PA ở đó. Ghi chú cũ diễn đạt dễ gây hiểu sai.

## 7. Xu, Wu, Wan, Li, Hou, Kan (2025)
*Forecasting the Buzz: Enriching Hashtag Popularity Prediction with LLM Reasoning*. CIKM 2025. <https://doi.org/10.1145/3746252.3760970>, <https://arxiv.org/abs/2510.08481>

- **Bài toán:** dự báo log lượt xem tích lũy của hashtag từ chữ và giờ đăng; 7.532 hashtag Weibo (9–11/2024); chia 80/20 theo thời gian. Không có horizon theo ngày (99,5% đạt số cuối trong 23,2 giờ).
- **Số:** "BuzzProphet reduces RMSE by up to 2.8% and boosts correlation by 30% over baselines" (tr. 1). LightGBM 1,058 → 1,028; Spearman 0,277 → 0,361 (tr. 3).
- **Nhãn:** hồi quy, không tăng/giảm; không mốc độc lập, không giữ nguyên.
- **Được viết:** thêm lập luận LLM vào bộ hồi quy đã dùng embedding XLM-R cải thiện RMSE tối đa 2,8%.
- **Không viết:** "ngữ nghĩa chỉ giúp 2,8%" (ghi chú cũ sai: baseline đã có ngữ nghĩa; số này là phần thêm của lập luận LLM). "LLM đã biết kết cục": bài không nêu, không kiểm.

## 8. Oliveira, Figueira (2026)
*BERTilda: Explainable Topic Lifecycle Tracking with Split/Merge Detection via Similarity-and-Flow Temporal Graphs*. ECML PKDD 2026. <https://arxiv.org/abs/2608.18101>

- **Bài toán:** gán nhãn vòng đời topic giữa hai cửa sổ; 357.896 tweet nghị sĩ Mỹ và diễn văn lịch sử. Không dự báo.
- **Số:** ngưỡng similarity 0,70, coverage 0,30; "BERTilda yields the highest macro-average validation rate among the compared methods (0.775)" (tr. 11); similarity-only 0,571, forward-only 0,725; 120 mục, 3 người gán.
- **Hạn chế:** 120 mục lấy mẫu từ chính đầu ra BERTilda, chỉ đo precision; forward-only hơn ở split/merge; cửa sổ chồng lấp có thể làm tăng tính liên tục (tr. 13). Dải phân tích độ nhạy 0,663–0,718 không chứa 0,775 (tr. 11); bài không giải thích.
- **Được viết:** coverage hai chiều giúp nhất ở nhận diện biến mất.
- **Không viết:** đã đo recall; 0,775 là độ chính xác theo dõi nói chung; hơn mọi phương án ở mọi loại.

## 9. Chua, Khoo, Tan, Ang, Tan, Sim, Ow, Mundhra, Toh, Xu, Ng (2026)
*Look What You Made Us Cluster: Hate Narrative Extraction from Reddit Discourse*. Comments arXiv: nhận tại IDeaS Conference 2026. <https://arxiv.org/abs/2609.37408>

- **Bài toán:** trích narrative dạng (thực thể, đánh giá) bằng LLM rồi gom Leiden; bình luận Reddit 2024 về Taylor Swift (6.715 sau lọc). Tập tĩnh, không dự báo.
- **Số:** aspect 75%, evaluation 92,5%; "68.9% were fully accurately extracted" (tr. 7), trên 90 mẫu.
- **Nhãn:** không có tăng/giảm, mốc hay baseline; khâu gom cụm chỉ minh họa bằng một ví dụ.
- **Được viết:** họ lập luận gom theo embedding đơn thuần không đủ vì cụm cần nhất quán về thực thể và cực tính (tr. 5).
- **Không viết:** đã chứng minh thực nghiệm cách này hơn BERTopic (không có so sánh).

## 10. Upravitelev, Solopova, Yang, Jakob, Tsiakalou, Foroutan, Schmitt (2026)
*From Repetition to Recognition: Inductive Discovery of Disinformation Narratives*. arXiv. <https://arxiv.org/abs/2609.11128>

- **Bài toán:** tự sinh nhãn narrative và đánh giá ba tầng trên 7 tập thông tin sai lệch. Không dự báo.
- **Số:** người xác nhận "yes" 47–62% nhãn; singleton 30–62% đầu ra đồ thị; hai giám khảo LLM giống nhau hơn giống người (tr. 6–7).
- **Định nghĩa:** superclaim, "a normalized declarative assertion which a reader could agree or disagree with" (tr. 2), đủ tổng quát để gom nhiều văn bản. Không có tăng/giảm hay mốc.
- **Được viết:** chỗ dựa cho định nghĩa narrative là mệnh đề khẳng định có thể đồng ý/phản đối; chấm LLM không thay được người trong thiết lập của họ.
- **Không viết:** đó là định nghĩa thống nhất của lĩnh vực (bài nói không có); kết quả đã kiểm định quy mô lớn (pilot, 2 người gán là đồng tác giả).

## Liên hệ với phát hiện chính
Trong 10 bài này (không suy ra cho cả lĩnh vực): không bài nào đo mốc nhãn độc lập với đầu vào hay bàn về sai số đo dùng chung giữa nhãn và đặc trưng; không bài nào có baseline giữ nguyên đúng nghĩa (gần nhất là EdgeBank của Karumuri). Gần cấu trúc của ta nhất: DEEP (mốc từ chính chuỗi đầu vào) và Zve (nhãn, đặc trưng cùng không gian embedding). Chưa bài nào chứng minh hay bác bỏ việc thổi phồng; luận điểm đó phải dựa vào số của ta.
