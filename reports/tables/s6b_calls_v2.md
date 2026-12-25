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
| val | 28 | tăng | đủ | 86 | 41% | 5% | 12% | +8 điểm (+3 đến +17) |
| val | 28 | tăng | không ngữ nghĩa | 86 | 36% | 9% | 12% | +3 điểm (-0 đến +6) |
| val | 28 | tăng | trộn + đặc trưng | 86 | 33% | 7% | 12% |  |
| val | 28 | tăng | trộn | 86 | 29% | 10% | 12% | -3 điểm (-6 đến -0) |
| val | 28 | tăng | giữ nguyên | 86 | 14% | 22% | 12% | -19 điểm (-30 đến -1) |
| val | 28 | giảm | đủ | 172 | 51% | 2% | 24% | -1 điểm (-3 đến +2) |
| val | 28 | giảm | không ngữ nghĩa | 172 | 51% | 3% | 24% | -1 điểm (-3 đến +1) |
| val | 28 | giảm | trộn + đặc trưng | 172 | 52% | 5% | 24% |  |
| val | 28 | giảm | trộn | 172 | 42% | 9% | 24% | -9 điểm (-12 đến -6) |
| val | 28 | giảm | giữ nguyên | 172 | 25% | 11% | 24% | -27 điểm (-32 đến -22) |
| val | 14 | tăng | đủ | 99 | 30% | 4% | 13% | +3 điểm (+0 đến +6) |
| val | 14 | tăng | không ngữ nghĩa | 99 | 26% | 6% | 13% | -1 điểm (-4 đến +2) |
| val | 14 | tăng | trộn + đặc trưng | 99 | 27% | 5% | 13% |  |
| val | 14 | tăng | trộn | 99 | 25% | 5% | 13% | -2 điểm (-7 đến +4) |
| val | 14 | tăng | giữ nguyên | 99 | 14% | 13% | 13% | -13 điểm (-18 đến -3) |
| val | 14 | giảm | đủ | 109 | 38% | 3% | 14% | +2 điểm (-0 đến +3) |
| val | 14 | giảm | không ngữ nghĩa | 109 | 39% | 5% | 14% | +4 điểm (-3 đến +8) |
| val | 14 | giảm | trộn + đặc trưng | 109 | 36% | 6% | 14% |  |
| val | 14 | giảm | trộn | 109 | 33% | 9% | 14% | -3 điểm (-13 đến +4) |
| val | 14 | giảm | giữ nguyên | 109 | 10% | 18% | 14% | -26 điểm (-41 đến -18) |
| val | 7 | tăng | đủ | 87 | 18% | 3% | 11% | +1 điểm (-3 đến +7) |
| val | 7 | tăng | không ngữ nghĩa | 87 | 20% | 7% | 11% | +2 điểm (-1 đến +6) |
| val | 7 | tăng | trộn + đặc trưng | 87 | 17% | 5% | 11% |  |
| val | 7 | tăng | trộn | 87 | 18% | 7% | 11% | +1 điểm (-1 đến +5) |
| val | 7 | tăng | giữ nguyên | 87 | 13% | 21% | 11% | -5 điểm (-11 đến +8) |
| val | 7 | giảm | đủ | 63 | 30% | 5% | 8% | +2 điểm (-5 đến +7) |
| val | 7 | giảm | không ngữ nghĩa | 63 | 27% | 6% | 8% | -2 điểm (-8 đến +4) |
| val | 7 | giảm | trộn + đặc trưng | 63 | 29% | 8% | 8% |  |
| val | 7 | giảm | trộn | 63 | 22% | 6% | 8% | -6 điểm (-14 đến -1) |
| val | 7 | giảm | giữ nguyên | 63 | 16% | 13% | 8% | -13 điểm (-23 đến -3) |
| test | 28 | tăng | đủ | 245 | 32% | 3% | 13% | +4 điểm (-1 đến +9) |
| test | 28 | tăng | không ngữ nghĩa | 245 | 29% | 4% | 13% | +1 điểm (-2 đến +3) |
| test | 28 | tăng | trộn + đặc trưng | 245 | 28% | 4% | 13% |  |
| test | 28 | tăng | trộn | 245 | 26% | 7% | 13% | -2 điểm (-6 đến +2) |
| test | 28 | tăng | giữ nguyên | 245 | 14% | 25% | 13% | -14 điểm (-19 đến -7) |
| test | 28 | giảm | đủ | 403 | 49% | 1% | 21% | +3 điểm (-1 đến +7) |
| test | 28 | giảm | không ngữ nghĩa | 403 | 49% | 2% | 21% | +3 điểm (+1 đến +5) |
| test | 28 | giảm | trộn + đặc trưng | 403 | 46% | 3% | 21% |  |
| test | 28 | giảm | trộn | 403 | 35% | 5% | 21% | -11 điểm (-15 đến -7) |
| test | 28 | giảm | giữ nguyên | 403 | 25% | 13% | 21% | -21 điểm (-32 đến -13) |
| test | 14 | tăng | đủ | 268 | 28% | 6% | 13% | +3 điểm (+0 đến +7) |
| test | 14 | tăng | không ngữ nghĩa | 268 | 27% | 3% | 13% | +2 điểm (-1 đến +6) |
| test | 14 | tăng | trộn + đặc trưng | 268 | 25% | 6% | 13% |  |
| test | 14 | tăng | trộn | 268 | 25% | 7% | 13% | -1 điểm (-4 đến +3) |
| test | 14 | tăng | giữ nguyên | 268 | 17% | 22% | 13% | -9 điểm (-14 đến -4) |
| test | 14 | giảm | đủ | 332 | 42% | 3% | 17% | +2 điểm (-1 đến +5) |
| test | 14 | giảm | không ngữ nghĩa | 332 | 40% | 5% | 17% | +0 điểm (-2 đến +2) |
| test | 14 | giảm | trộn + đặc trưng | 332 | 40% | 6% | 17% |  |
| test | 14 | giảm | trộn | 332 | 31% | 8% | 17% | -9 điểm (-12 đến -6) |
| test | 14 | giảm | giữ nguyên | 332 | 25% | 16% | 17% | -15 điểm (-20 đến -10) |
| test | 7 | tăng | đủ | 238 | 25% | 8% | 12% | +0 điểm (-2 đến +3) |
| test | 7 | tăng | không ngữ nghĩa | 238 | 26% | 7% | 12% | +2 điểm (-1 đến +4) |
| test | 7 | tăng | trộn + đặc trưng | 238 | 24% | 8% | 12% |  |
| test | 7 | tăng | trộn | 238 | 25% | 8% | 12% | +1 điểm (-1 đến +3) |
| test | 7 | tăng | giữ nguyên | 238 | 16% | 21% | 12% | -8 điểm (-12 đến -5) |
| test | 7 | giảm | đủ | 223 | 33% | 5% | 11% | +5 điểm (+4 đến +8) |
| test | 7 | giảm | không ngữ nghĩa | 223 | 35% | 6% | 11% | +7 điểm (+4 đến +11) |
| test | 7 | giảm | trộn + đặc trưng | 223 | 27% | 6% | 11% |  |
| test | 7 | giảm | trộn | 223 | 28% | 6% | 11% | +0 điểm (-1 đến +3) |
| test | 7 | giảm | giữ nguyên | 223 | 21% | 17% | 11% | -6 điểm (-10 đến -2) |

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
| val | 28 | đủ | 8/14 | 30/40 |
| val | 28 | không ngữ nghĩa | 2/7 | 23/31 |
| val | 28 | trộn + đặc trưng | 3/12 | 17/25 |
| val | 28 | trộn | 3/5 | 9/25 |
| val | 28 | giữ nguyên | 0/0 | 8/55 |
| val | 14 | đủ | 0/0 | 4/4 |
| val | 14 | không ngữ nghĩa | 0/0 | 2/2 |
| val | 14 | trộn + đặc trưng | 0/0 | 1/1 |
| val | 14 | trộn | 0/0 | 0/0 |
| val | 14 | giữ nguyên | 0/0 | 3/46 |
| val | 7 | đủ | 0/0 | 0/0 |
| val | 7 | không ngữ nghĩa | 0/0 | 0/0 |
| val | 7 | trộn + đặc trưng | 0/0 | 0/0 |
| val | 7 | trộn | 0/0 | 0/0 |
| val | 7 | giữ nguyên | 0/0 | 2/9 |
| test | 28 | đủ | 35/70 | 105/140 |
| test | 28 | không ngữ nghĩa | 26/53 | 89/139 |
| test | 28 | trộn + đặc trưng | 20/41 | 67/98 |
| test | 28 | trộn | 8/11 | 28/54 |
| test | 28 | giữ nguyên | 0/0 | 38/148 |
| test | 14 | đủ | 5/9 | 40/52 |
| test | 14 | không ngữ nghĩa | 5/5 | 27/35 |
| test | 14 | trộn + đặc trưng | 8/10 | 18/25 |
| test | 14 | trộn | 2/2 | 8/10 |
| test | 14 | giữ nguyên | 0/0 | 28/134 |
| test | 7 | đủ | 0/0 | 12/18 |
| test | 7 | không ngữ nghĩa | 0/0 | 11/13 |
| test | 7 | trộn + đặc trưng | 0/0 | 7/9 |
| test | 7 | trộn | 0/0 | 1/2 |
| test | 7 | giữ nguyên | 0/0 | 3/5 |
