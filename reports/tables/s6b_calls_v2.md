# S6b — Khi hệ thống nói tăng hoặc giảm

Mô tả, nghĩ ra sau khi validation đã mở. Mỗi mô hình được nói đúng cùng một số lần (bằng số ca
tăng/giảm thật của giai đoạn), chọn các ca nó tin nhất, để so công bằng. α = 0,2.

| Giai đoạn | h | Nói | Mô hình | Số lần nói | Đúng rõ | Ngược hẳn | Tỉ lệ nền | Hơn trộn + đặc trưng (KTC khối 8) |
|---|---|---|---|---|---|---|---|---|
| train | 28 | tăng | đủ | 139 | 43% | 4% | 12% | +4 điểm (-3 đến +8) |
| train | 28 | tăng | không ngữ nghĩa | 139 | 42% | 3% | 12% | +3 điểm (-5 đến +8) |
| train | 28 | tăng | trộn + đặc trưng | 139 | 40% | 4% | 12% |  |
| train | 28 | tăng | trộn | 139 | 40% | 6% | 12% | +1 điểm (-2 đến +6) |
| train | 28 | tăng | giữ nguyên | 139 | 21% | 19% | 12% | -19 điểm (-26 đến -13) |
| train | 28 | giảm | đủ | 285 | 45% | 5% | 26% | +2 điểm (-3 đến +8) |
| train | 28 | giảm | không ngữ nghĩa | 285 | 43% | 4% | 26% | +1 điểm (-2 đến +4) |
| train | 28 | giảm | trộn + đặc trưng | 285 | 42% | 4% | 26% |  |
| train | 28 | giảm | trộn | 285 | 39% | 6% | 26% | -4 điểm (-7 đến -0) |
| train | 28 | giảm | giữ nguyên | 285 | 24% | 19% | 26% | -18 điểm (-22 đến -13) |
| train | 14 | tăng | đủ | 129 | 30% | 7% | 10% | +3 điểm (-4 đến +9) |
| train | 14 | tăng | không ngữ nghĩa | 129 | 28% | 9% | 10% | +1 điểm (-3 đến +3) |
| train | 14 | tăng | trộn + đặc trưng | 129 | 27% | 8% | 10% |  |
| train | 14 | tăng | trộn | 129 | 25% | 10% | 10% | -2 điểm (-7 đến +1) |
| train | 14 | tăng | giữ nguyên | 129 | 16% | 17% | 10% | -12 điểm (-22 đến -4) |
| train | 14 | giảm | đủ | 178 | 34% | 4% | 14% | +7 điểm (+2 đến +12) |
| train | 14 | giảm | không ngữ nghĩa | 178 | 29% | 5% | 14% | +2 điểm (-1 đến +5) |
| train | 14 | giảm | trộn + đặc trưng | 178 | 27% | 6% | 14% |  |
| train | 14 | giảm | trộn | 178 | 26% | 6% | 14% | -1 điểm (-7 đến +5) |
| train | 14 | giảm | giữ nguyên | 178 | 21% | 16% | 14% | -6 điểm (-17 đến +2) |
| train | 7 | tăng | đủ | 126 | 19% | 10% | 10% | -4 điểm (-8 đến -1) |
| train | 7 | tăng | không ngữ nghĩa | 126 | 19% | 9% | 10% | -4 điểm (-8 đến -1) |
| train | 7 | tăng | trộn + đặc trưng | 126 | 23% | 10% | 10% |  |
| train | 7 | tăng | trộn | 126 | 26% | 9% | 10% | +3 điểm (+1 đến +6) |
| train | 7 | tăng | giữ nguyên | 126 | 16% | 13% | 10% | -7 điểm (-13 đến -1) |
| train | 7 | giảm | đủ | 86 | 14% | 5% | 7% | +0 điểm (-9 đến +6) |
| train | 7 | giảm | không ngữ nghĩa | 86 | 12% | 7% | 7% | -2 điểm (-11 đến +3) |
| train | 7 | giảm | trộn + đặc trưng | 86 | 14% | 5% | 7% |  |
| train | 7 | giảm | trộn | 86 | 15% | 5% | 7% | +1 điểm (-6 đến +8) |
| train | 7 | giảm | giữ nguyên | 86 | 14% | 19% | 7% | +0 điểm (-12 đến +9) |

Chỉ nói khi lớp đó có xác suất cao nhất:

| Giai đoạn | h | Mô hình | Nói tăng: đúng/số lần | Nói giảm: đúng/số lần |
|---|---|---|---|---|
| train | 28 | đủ | 10/16 | 51/91 |
| train | 28 | không ngữ nghĩa | 6/9 | 19/42 |
| train | 28 | trộn + đặc trưng | 7/11 | 10/27 |
| train | 28 | trộn | 1/3 | 12/36 |
| train | 28 | giữ nguyên | 0/0 | 76/297 |
| train | 14 | đủ | 0/0 | 5/8 |
| train | 14 | không ngữ nghĩa | 0/0 | 4/8 |
| train | 14 | trộn + đặc trưng | 0/0 | 2/5 |
| train | 14 | trộn | 0/0 | 1/4 |
| train | 14 | giữ nguyên | 0/0 | 9/64 |
| train | 7 | đủ | 0/0 | 0/0 |
| train | 7 | không ngữ nghĩa | 0/0 | 0/0 |
| train | 7 | trộn + đặc trưng | 0/0 | 0/0 |
| train | 7 | trộn | 0/0 | 0/0 |
| train | 7 | giữ nguyên | 0/0 | 2/22 |
