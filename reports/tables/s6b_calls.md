# S6b — Khi hệ thống nói tăng hoặc giảm

Mô tả, nghĩ ra sau khi validation đã mở. Mỗi mô hình được nói đúng cùng một số lần (bằng số ca
tăng/giảm thật của giai đoạn), chọn các ca nó tin nhất, để so công bằng. α = 0,2.

| Giai đoạn | h | Nói | Mô hình | Số lần nói | Đúng rõ | Ngược hẳn | Tỉ lệ nền | Hơn trộn + đặc trưng (KTC khối 8) |
|---|---|---|---|---|---|---|---|---|
| train | 28 | tăng | đủ | 139 | 40% | 7% | 12% | +4 điểm (-2 đến +9) |
| train | 28 | tăng | không ngữ nghĩa | 139 | 38% | 8% | 12% | +2 điểm (-1 đến +5) |
| train | 28 | tăng | trộn + đặc trưng | 139 | 36% | 9% | 12% |  |
| train | 28 | tăng | trộn | 139 | 37% | 7% | 12% | +1 điểm (-1 đến +5) |
| train | 28 | tăng | giữ nguyên | 139 | 21% | 19% | 12% | -15 điểm (-23 đến -9) |
| train | 28 | giảm | đủ | 285 | 44% | 4% | 26% | +1 điểm (-4 đến +7) |
| train | 28 | giảm | không ngữ nghĩa | 285 | 42% | 5% | 26% | -0 điểm (-3 đến +2) |
| train | 28 | giảm | trộn + đặc trưng | 285 | 43% | 5% | 26% |  |
| train | 28 | giảm | trộn | 285 | 40% | 6% | 26% | -3 điểm (-5 đến -1) |
| train | 28 | giảm | giữ nguyên | 285 | 24% | 19% | 26% | -19 điểm (-22 đến -15) |
| train | 14 | tăng | đủ | 129 | 29% | 8% | 10% | +2 điểm (-6 đến +6) |
| train | 14 | tăng | không ngữ nghĩa | 129 | 28% | 8% | 10% | +0 điểm (-5 đến +2) |
| train | 14 | tăng | trộn + đặc trưng | 129 | 28% | 10% | 10% |  |
| train | 14 | tăng | trộn | 129 | 26% | 12% | 10% | -2 điểm (-7 đến +1) |
| train | 14 | tăng | giữ nguyên | 129 | 16% | 17% | 10% | -12 điểm (-25 đến -6) |
| train | 14 | giảm | đủ | 178 | 33% | 3% | 14% | +5 điểm (-0 đến +11) |
| train | 14 | giảm | không ngữ nghĩa | 178 | 28% | 6% | 14% | +1 điểm (-3 đến +4) |
| train | 14 | giảm | trộn + đặc trưng | 178 | 28% | 5% | 14% |  |
| train | 14 | giảm | trộn | 178 | 29% | 4% | 14% | +2 điểm (-0 đến +4) |
| train | 14 | giảm | giữ nguyên | 178 | 21% | 16% | 14% | -7 điểm (-17 đến +0) |
| train | 7 | tăng | đủ | 126 | 21% | 10% | 10% | -3 điểm (-9 đến +1) |
| train | 7 | tăng | không ngữ nghĩa | 126 | 21% | 9% | 10% | -4 điểm (-10 đến -0) |
| train | 7 | tăng | trộn + đặc trưng | 126 | 25% | 9% | 10% |  |
| train | 7 | tăng | trộn | 126 | 25% | 8% | 10% | +1 điểm (-2 đến +3) |
| train | 7 | tăng | giữ nguyên | 126 | 16% | 13% | 10% | -9 điểm (-15 đến -3) |
| train | 7 | giảm | đủ | 86 | 17% | 5% | 7% | +1 điểm (-4 đến +7) |
| train | 7 | giảm | không ngữ nghĩa | 86 | 13% | 5% | 7% | -3 điểm (-10 đến +0) |
| train | 7 | giảm | trộn + đặc trưng | 86 | 16% | 5% | 7% |  |
| train | 7 | giảm | trộn | 86 | 17% | 7% | 7% | +1 điểm (-3 đến +5) |
| train | 7 | giảm | giữ nguyên | 86 | 14% | 19% | 7% | -2 điểm (-13 đến +7) |
| val | 28 | tăng | đủ | 86 | 36% | 7% | 12% | +8 điểm (+5 đến +11) |
| val | 28 | tăng | không ngữ nghĩa | 86 | 31% | 9% | 12% | +3 điểm (+1 đến +6) |
| val | 28 | tăng | trộn + đặc trưng | 86 | 28% | 9% | 12% |  |
| val | 28 | tăng | trộn | 86 | 27% | 12% | 12% | -1 điểm (-4 đến +4) |
| val | 28 | tăng | giữ nguyên | 86 | 14% | 22% | 12% | -14 điểm (-21 đến -0) |
| val | 28 | giảm | đủ | 172 | 53% | 2% | 24% | +6 điểm (+2 đến +10) |
| val | 28 | giảm | không ngữ nghĩa | 172 | 50% | 3% | 24% | +3 điểm (-3 đến +8) |
| val | 28 | giảm | trộn + đặc trưng | 172 | 47% | 6% | 24% |  |
| val | 28 | giảm | trộn | 172 | 42% | 9% | 24% | -5 điểm (-7 đến -2) |
| val | 28 | giảm | giữ nguyên | 172 | 25% | 11% | 24% | -22 điểm (-26 đến -18) |
| val | 14 | tăng | đủ | 99 | 27% | 3% | 13% | +3 điểm (-0 đến +7) |
| val | 14 | tăng | không ngữ nghĩa | 99 | 25% | 4% | 13% | +1 điểm (-1 đến +3) |
| val | 14 | tăng | trộn + đặc trưng | 99 | 24% | 4% | 13% |  |
| val | 14 | tăng | trộn | 99 | 22% | 2% | 13% | -2 điểm (-5 đến +1) |
| val | 14 | tăng | giữ nguyên | 99 | 14% | 13% | 13% | -10 điểm (-14 đến -4) |
| val | 14 | giảm | đủ | 109 | 37% | 3% | 14% | +4 điểm (-2 đến +15) |
| val | 14 | giảm | không ngữ nghĩa | 109 | 38% | 2% | 14% | +5 điểm (-2 đến +14) |
| val | 14 | giảm | trộn + đặc trưng | 109 | 33% | 9% | 14% |  |
| val | 14 | giảm | trộn | 109 | 30% | 10% | 14% | -3 điểm (-6 đến +0) |
| val | 14 | giảm | giữ nguyên | 109 | 10% | 18% | 14% | -23 điểm (-34 đến -12) |
| val | 7 | tăng | đủ | 87 | 18% | 5% | 11% | +1 điểm (-1 đến +5) |
| val | 7 | tăng | không ngữ nghĩa | 87 | 18% | 6% | 11% | +1 điểm (-2 đến +6) |
| val | 7 | tăng | trộn + đặc trưng | 87 | 17% | 8% | 11% |  |
| val | 7 | tăng | trộn | 87 | 18% | 8% | 11% | +1 điểm (-2 đến +5) |
| val | 7 | tăng | giữ nguyên | 87 | 13% | 21% | 11% | -5 điểm (-10 đến +7) |
| val | 7 | giảm | đủ | 63 | 29% | 3% | 8% | -2 điểm (-8 đến +4) |
| val | 7 | giảm | không ngữ nghĩa | 63 | 29% | 5% | 8% | -2 điểm (-6 đến +4) |
| val | 7 | giảm | trộn + đặc trưng | 63 | 30% | 6% | 8% |  |
| val | 7 | giảm | trộn | 63 | 25% | 6% | 8% | -5 điểm (-8 đến +0) |
| val | 7 | giảm | giữ nguyên | 63 | 16% | 13% | 8% | -14 điểm (-24 đến -5) |

Chỉ nói khi lớp đó có xác suất cao nhất:

| Giai đoạn | h | Mô hình | Nói tăng: đúng/số lần | Nói giảm: đúng/số lần |
|---|---|---|---|---|
| train | 28 | đủ | 2/5 | 50/93 |
| train | 28 | không ngữ nghĩa | 1/2 | 23/51 |
| train | 28 | trộn + đặc trưng | 0/1 | 14/36 |
| train | 28 | trộn | 0/0 | 11/30 |
| train | 28 | giữ nguyên | 0/0 | 76/297 |
| train | 14 | đủ | 0/0 | 5/7 |
| train | 14 | không ngữ nghĩa | 0/0 | 2/5 |
| train | 14 | trộn + đặc trưng | 0/0 | 2/4 |
| train | 14 | trộn | 0/0 | 0/2 |
| train | 14 | giữ nguyên | 0/0 | 9/64 |
| train | 7 | đủ | 0/0 | 0/0 |
| train | 7 | không ngữ nghĩa | 0/0 | 0/0 |
| train | 7 | trộn + đặc trưng | 0/0 | 0/0 |
| train | 7 | trộn | 0/0 | 0/0 |
| train | 7 | giữ nguyên | 0/0 | 2/22 |
| val | 28 | đủ | 1/4 | 31/43 |
| val | 28 | không ngữ nghĩa | 0/0 | 24/36 |
| val | 28 | trộn + đặc trưng | 0/1 | 17/34 |
| val | 28 | trộn | 0/0 | 16/39 |
| val | 28 | giữ nguyên | 0/0 | 8/55 |
| val | 14 | đủ | 0/0 | 6/6 |
| val | 14 | không ngữ nghĩa | 0/0 | 4/4 |
| val | 14 | trộn + đặc trưng | 0/0 | 3/3 |
| val | 14 | trộn | 0/0 | 0/0 |
| val | 14 | giữ nguyên | 0/0 | 3/46 |
| val | 7 | đủ | 0/0 | 0/0 |
| val | 7 | không ngữ nghĩa | 0/0 | 0/0 |
| val | 7 | trộn + đặc trưng | 0/0 | 0/0 |
| val | 7 | trộn | 0/0 | 0/0 |
| val | 7 | giữ nguyên | 0/0 | 2/9 |
