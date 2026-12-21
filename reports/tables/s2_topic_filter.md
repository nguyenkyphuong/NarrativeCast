# S2 — Chất lượng bộ lọc chủ đề

Sinh tự động bởi `narrativecast.data.topic_eval`. Mẫu mới của giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba mô hình ngôn ngữ (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ.

| Đại lượng | Giá trị | KTC 95% |
|---|---|---|
| **Precision** (200 bài được giữ, nhãn đa số) | 0.940 | 0.898–0.965 |
| Recall trong tập ứng viên (300 bài bị loại) | 0.463 | 0.399–0.547 |
| Precision nếu chỉ theo claude | 0.820 | 0.761–0.867 |
| Precision nếu chỉ theo agy | 0.930 | 0.886–0.958 |
| Precision nếu chỉ theo codex | 0.960 | 0.923–0.980 |
| Kappa claude–agy | 0.804 |  |
| Kappa claude–codex | 0.802 |  |
| Kappa agy–codex | 0.956 |  |
