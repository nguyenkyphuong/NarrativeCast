# S2 — Chất lượng bộ lọc chủ đề

Sinh tự động bởi `narrativecast.data.topic_eval`. Mẫu mới của giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba mô hình ngôn ngữ (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ.

| Đại lượng | Giá trị | KTC 95% |
|---|---|---|
| **Precision** (200 bài được giữ, nhãn đa số) | 0.905 | 0.856–0.938 |
| Recall trong tập ứng viên (300 bài bị loại) | 0.384 | 0.334–0.446 |
| Precision nếu chỉ theo claude | 0.880 | 0.828–0.918 |
| Precision nếu chỉ theo agy | 0.880 | 0.828–0.918 |
| Precision nếu chỉ theo codex | 0.930 | 0.886–0.958 |
| Kappa claude–agy | 0.859 |  |
| Kappa claude–codex | 0.836 |  |
| Kappa agy–codex | 0.928 |  |
