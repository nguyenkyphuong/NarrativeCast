# S2 — Bài đúng chủ đề bị loại ở vòng từ khóa

Sinh bởi `python -m narrativecast.data.topic_outside report`. 1500 bài không phải ứng viên, 04/2023–06/2025. Claude, Gemini và Codex gán mù cả mẫu, nhãn theo đa số. KTC 95%: Jeffreys theo tầng, bootstrap cho mẫu eval5.

| Tầng | Số bài | Mẫu | Đúng chủ đề | Ước lượng số bài sót (KTC 95%) |
|---|---|---|---|---|
| Thread có bài được giữ, có từ về AI | 327.010 | 300 | 6 | 6.540 (2.690–13.483) |
| Thread có bài được giữ, không có từ về AI | 780.630 | 300 | 4 | 10.408 (3.549–24.197) |
| Thread khác, có từ về AI | 456.711 | 300 | 0 | 0 (1–3.743) |
| Thread khác, không có từ về AI | 6.355.910 | 600 | 0 | 0 (6–27.996) |

- Bài đúng chủ đề trong ứng viên: khoảng 111.855; ngoài ứng viên: khoảng 16.949, tức 13,2% tổng số (KTC 9,1%–30,8%).
- Recall của vòng từ khóa: 86,8% (KTC 69,2%–90,9%).
- **Recall của cả hai vòng: 68,5%** (KTC 54,2%–73,1%).
- Trong đó 6.784 bài đã có nhãn từ trước được đếm thẳng. Khoảng tin cậy ghép bootstrap (trong ứng viên) với hậu nghiệm Jeffreys (ngoài ứng viên), nên là khoảng xấp xỉ; tầng không thấy bài đúng nào đóng góp phần lớn độ rộng.
- Đồng thuận κ: claude–agy 0,84 (1500 bài); claude–codex 0,83 (1500 bài); agy–codex 0,76 (1500 bài).
