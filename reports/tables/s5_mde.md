# S5 — Mức chênh AP nhỏ nhất phát hiện được (MDE)

Rút khối tuần từ dự đoán ngoài mẫu trên train tới đủ số origin của test, cấy cải thiện vào nhãn dương; lực là tỉ lệ KTC 95% nằm hẳn trên 0. Hai mô hình là logistic T và TX thật, đã dời cho AP bằng nhau. Test dày bài hơn train nên đây là ước lượng.

| h | Khối | Chênh AP khi không có hiệu ứng: tỉ lệ báo nhầm | MDE (lực 80%) |
|---|---|---|---|
| 28 | 4 | 0,060 | 0,036 |
| 28 | 2 | 0,027 | 0,037 |
| 28 | 8 | 0,007 | 0,032 |
| 14 | 4 | 0,007 | 0,041 |
| 7 | 4 | 0,013 | 0,043 |
