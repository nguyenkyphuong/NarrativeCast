# S2 — Chất lượng bộ lọc chủ đề

Sinh tự động bởi `narrativecast.data.topic_eval`. Mẫu mới của giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba mô hình ngôn ngữ (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ.

| Đại lượng | Giá trị | KTC 95% |
|---|---|---|
| **Precision** (300 bài được giữ, nhãn đa số) | 0.890 | 0.850–0.921 |
| Recall trong tập ứng viên (600 bài bị loại) | 0.769 | 0.718–0.824 |
| Precision nếu chỉ theo claude | 0.880 | 0.838–0.912 |
| Precision nếu chỉ theo agy | 0.863 | 0.820–0.898 |
| Precision nếu chỉ theo codex | 0.893 | 0.853–0.923 |
| Kappa claude–agy | 0.903 |  |
| Kappa claude–codex | 0.936 |  |
| Kappa agy–codex | 0.913 |  |
