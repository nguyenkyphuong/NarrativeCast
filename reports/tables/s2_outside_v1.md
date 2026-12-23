# S2 — Bài đúng chủ đề bị loại ở vòng từ khóa

Sinh bởi `python -m narrativecast.data.topic_outside report`. 1000 bài không phải ứng viên, 04/2023–06/2025, ba bên gán mù (Claude, Codex, Gemini), nhãn theo đa số. KTC 95%: Jeffreys theo tầng, bootstrap cho mẫu eval4.

| Tầng | Số bài | Mẫu | Đúng chủ đề | Ước lượng số bài sót (KTC 95%) |
|---|---|---|---|---|
| Thread có bài được giữ, có từ về AI | 388.551 | 300 | 10 | 12.952 (6.590–22.871) |
| Thread có bài được giữ, không có từ về AI | 716.174 | 300 | 1 | 2.387 (266–11.027) |
| Thread khác, có từ về AI | 577.480 | 300 | 1 | 1.925 (210–8.880) |
| Thread khác, không có từ về AI | 6.420.366 | 100 | 0 | 0 (34–168.404) |

- Bài đúng chủ đề trong ứng viên: khoảng 102.002; ngoài ứng viên: khoảng 17.264, tức 14,5% tổng số (KTC 12,1%–64,8%).
- Recall của vòng từ khóa: 85,5% (KTC 35,2%–87,9%).
- **Recall của cả hai vòng: 65,7%** (KTC 26,9%–68,7%).
- Đồng thuận κ: claude–codex 0,77; claude–agy 0,96; codex–agy 0,73.
