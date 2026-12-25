# S5 — Mức chênh AP nhỏ nhất phát hiện được (MDE)

Rút khối tuần từ dự đoán ngoài mẫu trên train tới đủ số origin của test, cấy cải thiện vào nhãn dương; lực là tỉ lệ KTC 95% nằm hẳn trên 0. Hai mô hình là logistic T và TX thật, đã dời cho AP bằng nhau. Test dày bài hơn train nên đây là ước lượng.

| h | Khối | Chênh AP khi không có hiệu ứng: tỉ lệ báo nhầm | MDE (lực 80%) |
|---|---|---|---|
| 28 | 4 | 0,040 | 0,064 |
| 28 | 2 | 0,007 | 0,062 |
| 28 | 8 | 0,053 | 0,055 |
| 14 | 4 | 0,020 | 0,068 |
| 7 | 4 | 0,067 | 0,049 |
