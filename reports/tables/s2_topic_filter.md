# S2 — Chất lượng bộ lọc chủ đề

Sinh tự động bởi `narrativecast.data.topic_eval`. Mẫu mới của giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba mô hình ngôn ngữ (Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ.

| Đại lượng | Giá trị | KTC 95% |
|---|---|---|
| **Precision** (400 bài được giữ, nhãn đa số) | 0.865 | 0.828–0.895 |
| Recall trong tập ứng viên (800 bài bị loại) | 0.786 | 0.733–0.841 |
| Precision nếu chỉ theo claude (400 bài) | 0.855 | 0.817–0.886 |
| Precision nếu chỉ theo agy (400 bài) | 0.820 | 0.779–0.855 |
| Precision nếu chỉ theo codex (400 bài) | 0.902 | 0.869–0.928 |
| Kappa claude–agy (1200 bài) | 0.920 |  |
| Kappa claude–codex (1200 bài) | 0.877 |  |
| Kappa agy–codex (1200 bài) | 0.867 |  |
