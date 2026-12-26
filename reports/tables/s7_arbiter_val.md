# S7 — Phân xử nhãn hướng bằng trọng tài đọc mở, val, h = 28

Luật: `docs/07_arbiter.md`. Sinh bởi `scripts/s7_arbiter.py report`.

Bài trọng tài đã đọc: 4320 (gpt-6-2-astra 43 lô, claude-opus-5-6 65 lô); Gemini và Opus 5.6 cùng đọc 1560; 5 origin.

| Phép đo | Cặp bài–narrative | n trung vị (hàng hệ thống nói) | Giảm / chưa rõ / tăng |
|---|---|---|---|
| bộ chính | 3612 | 7 | 26% / 63% / 11% |
| trọng tài | 6589 | 8 | 19% / 70% / 11% |
| Gemini một mình | 1138 | 1 | 20% / 76% / 4% |
| Bỏ GPT | 5356 | 6 | 19% / 70% / 11% |
| Hai người đọc cùng nêu | 886 | 1 | 25% / 72% / 3% |
| Gemini, bài chung | 1138 | 1 | 20% / 76% / 4% |
| Opus 5.6, bài chung | 1964 | 2 | 21% / 73% / 6% |

Hàng chấm: 141 trên 162 hàng hệ thống nói.

Phần bài đã đọc theo từng cửa sổ 28 ngày (của mọi bài, mẫu là 25% tác giả): 13%, 14%, 13%, 13%, 14%, 14%.

| Đồng ý về hướng | Spearman Δ | κ nhãn |
|---|---|---|
| Hai nửa tác giả của trọng tài (20 lần chia) | 0.16 | 0.08 |
| Gemini và Opus 5.6 (cùng bài) | 0.50 | 0.11 |
| Trọng tài và bộ chính | 0.37 | 0.08 |

| Q2, Q3: chấm bằng trọng tài (141 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -13.0% | -18.0% đến -8.8% | -22.3% đến -5.1% |
| RPS, sửa tần suất: đủ so với trộn | +0.5% | -4.8% đến +5.8% | -4.9% đến +5.5% |
| RPS, sửa tần suất: trộn so với hằng số | -13.6% | -17.0% đến -10.3% | -23.6% đến -4.9% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -0.4% | -3.6% đến +3.5% | -5.0% đến +3.7% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -2.2% | -4.3% đến +0.6% | -6.2% đến +1.3% |
| RPS, để nguyên: đủ so với hằng số | -11.7% | -15.2% đến -8.7% | -21.0% đến -3.3% |
| RPS, để nguyên: đủ so với trộn | +2.5% | -3.1% đến +8.0% | -2.8% đến +7.2% |
| RPS, để nguyên: trộn so với hằng số | -14.5% | -20.5% đến -6.8% | -25.9% đến -5.1% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.1% | -2.0% đến +4.9% | -3.0% đến +5.0% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -1.0% | -3.2% đến +2.0% | -4.5% đến +2.1% |
| Spearman dự báo–Δ: đủ | 0.15 | 0.03 đến 0.24 | 0.01 đến 0.28 |
| Spearman dự báo–Δ: trộn | 0.08 | -0.06 đến 0.20 | -0.06 đến 0.21 |
| Spearman: đủ trừ trộn | +0.07 | +0.01 đến +0.16 | -0.03 đến +0.17 |
| AUC tăng | đủ 0.45; trộn 0.49 | | |
| AUC giảm | đủ 0.54; trộn 0.49 | | |

| Đối chiếu: cùng hàng, nhãn bộ chính (141 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | +14.0% | +7.5% đến +20.0% | +4.5% đến +23.5% |
| RPS, sửa tần suất: đủ so với trộn | +7.9% | +0.1% đến +16.5% | +1.7% đến +14.7% |
| RPS, sửa tần suất: trộn so với hằng số | +6.7% | -8.1% đến +17.3% | -2.5% đến +15.1% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +4.0% | -2.0% đến +11.8% | -1.2% đến +9.5% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +2.0% | -1.6% đến +6.5% | -2.8% đến +7.0% |
| RPS, để nguyên: đủ so với hằng số | +14.0% | +7.5% đến +20.0% | +4.5% đến +23.5% |
| RPS, để nguyên: đủ so với trộn | +7.9% | +0.1% đến +16.5% | +1.7% đến +14.7% |
| RPS, để nguyên: trộn so với hằng số | +6.7% | -8.1% đến +17.3% | -2.5% đến +15.1% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +4.0% | -2.0% đến +11.8% | -1.2% đến +9.5% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +2.0% | -1.6% đến +6.5% | -2.8% đến +7.0% |
| Spearman dự báo–Δ: đủ | 0.45 | 0.37 đến 0.55 | 0.31 đến 0.59 |
| Spearman dự báo–Δ: trộn | 0.32 | 0.24 đến 0.46 | 0.16 đến 0.48 |
| Spearman: đủ trừ trộn | +0.13 | +0.02 đến +0.22 | +0.02 đến +0.25 |
| AUC tăng | đủ 0.78; trộn 0.69 | | |
| AUC giảm | đủ 0.77; trộn 0.71 | | |

| Độ nhạy: n trọng tài ≥ 10 (70 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -19.3% | -32.2% đến -2.3% | -34.6% đến -8.9% |
| RPS, sửa tần suất: đủ so với trộn | +1.3% | -11.2% đến +13.8% | -7.5% đến +9.5% |
| RPS, sửa tần suất: trộn so với hằng số | -20.9% | -31.8% đến -9.9% | -39.0% đến -7.9% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +0.2% | -8.8% đến +10.3% | -6.3% đến +6.1% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -1.5% | -8.1% đến +6.8% | -6.5% đến +3.0% |
| RPS, để nguyên: đủ so với hằng số | -20.5% | -32.3% đến -6.3% | -35.9% đến -10.6% |
| RPS, để nguyên: đủ so với trộn | +0.6% | -11.1% đến +12.5% | -8.8% đến +8.9% |
| RPS, để nguyên: trộn so với hằng số | -21.3% | -33.4% đến -9.2% | -39.5% đến -8.3% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | -0.4% | -8.5% đến +10.1% | -7.7% đến +5.8% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -2.7% | -8.1% đến +5.2% | -8.1% đến +1.9% |
| Spearman dự báo–Δ: đủ | 0.13 | -0.11 đến 0.36 | -0.11 đến 0.33 |
| Spearman dự báo–Δ: trộn | 0.02 | -0.18 đến 0.18 | -0.25 đến 0.26 |
| Spearman: đủ trừ trộn | +0.11 | -0.07 đến +0.34 | -0.09 đến +0.32 |
| AUC tăng | đủ 0.41; trộn 0.57 | | |
| AUC giảm | đủ 0.51; trộn 0.42 | | |

| Độ nhạy: bỏ GPT-6.2 (131 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -5.9% | -11.4% đến -0.0% | -16.0% đến +3.3% |
| RPS, sửa tần suất: đủ so với trộn | +1.3% | -4.9% đến +7.7% | -3.5% đến +6.2% |
| RPS, sửa tần suất: trộn so với hằng số | -7.3% | -12.7% đến -4.5% | -16.8% đến +0.6% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +1.2% | -3.5% đến +6.8% | -2.6% đến +5.1% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +0.5% | -2.4% đến +5.5% | -2.7% đến +3.5% |
| RPS, để nguyên: đủ so với hằng số | -7.5% | -11.7% đến -2.5% | -19.4% đến +2.6% |
| RPS, để nguyên: đủ so với trộn | +2.5% | -4.4% đến +9.6% | -2.9% đến +8.1% |
| RPS, để nguyên: trộn so với hằng số | -10.2% | -16.0% đến -6.2% | -23.2% đến -0.7% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +2.0% | -2.9% đến +7.9% | -2.3% đến +6.5% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +0.9% | -2.1% đến +5.8% | -2.8% đến +4.3% |
| Spearman dự báo–Δ: đủ | 0.21 | 0.12 đến 0.33 | 0.05 đến 0.36 |
| Spearman dự báo–Δ: trộn | 0.15 | 0.07 đến 0.25 | 0.01 đến 0.28 |
| Spearman: đủ trừ trộn | +0.06 | -0.02 đến +0.14 | -0.05 đến +0.16 |
| AUC tăng | đủ 0.62; trộn 0.60 | | |
| AUC giảm | đủ 0.54; trộn 0.51 | | |

| Độ nhạy: Gemini một mình (46 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -35.4% | -81.3% đến -0.3% | -91.8% đến +0.3% |
| RPS, sửa tần suất: đủ so với trộn | +1.2% | -5.9% đến +10.8% | -10.9% đến +12.8% |
| RPS, sửa tần suất: trộn so với hằng số | -37.0% | -72.2% đến -12.5% | -88.6% đến -6.0% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +1.4% | -4.0% đến +8.2% | -9.1% đến +10.6% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -6.4% | -11.7% đến +0.9% | -14.4% đến +0.4% |
| RPS, để nguyên: đủ so với hằng số | -16.6% | -52.7% đến +7.1% | -55.9% đến +10.3% |
| RPS, để nguyên: đủ so với trộn | +2.5% | -4.7% đến +11.8% | -7.7% đến +12.3% |
| RPS, để nguyên: trộn so với hằng số | -19.6% | -48.5% đến -2.2% | -54.0% đến +3.7% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +2.4% | -1.6% đến +7.6% | -5.5% đến +9.7% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -4.4% | -7.8% đến +1.2% | -10.7% đến +0.0% |
| Spearman dự báo–Δ: đủ | 0.29 | 0.09 đến 0.53 | -0.03 đến 0.53 |
| Spearman dự báo–Δ: trộn | 0.24 | 0.16 đến 0.37 | -0.12 đến 0.52 |
| Spearman: đủ trừ trộn | +0.05 | -0.16 đến +0.33 | -0.21 đến +0.29 |
| AUC tăng | đủ 0.65; trộn 0.18 | | |
| AUC giảm | đủ 0.59; trộn 0.56 | | |

| Độ nhạy: Gemini và Opus 5.6 cùng nêu (36 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -28.2% | -80.7% đến +15.6% | -68.5% đến +4.5% |
| RPS, sửa tần suất: đủ so với trộn | -0.3% | -10.5% đến +13.0% | -9.3% đến +9.2% |
| RPS, sửa tần suất: trộn so với hằng số | -27.8% | -63.5% đến +3.0% | -66.7% đến +0.9% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -0.2% | -7.5% đến +6.7% | -9.3% đến +7.4% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -6.8% | -13.4% đến +0.0% | -13.6% đến -1.2% |
| RPS, để nguyên: đủ so với hằng số | -11.0% | -42.5% đến +18.0% | -45.3% đến +15.7% |
| RPS, để nguyên: đủ so với trộn | +1.5% | -9.9% đến +14.7% | -10.3% đến +11.3% |
| RPS, để nguyên: trộn so với hằng số | -12.6% | -32.9% đến +4.7% | -42.9% đến +11.3% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.2% | -6.0% đến +7.7% | -8.8% đến +8.9% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -5.5% | -10.6% đến +0.2% | -13.5% đến -0.3% |
| Spearman dự báo–Δ: đủ | 0.45 | 0.18 đến 0.71 | 0.07 đến 0.69 |
| Spearman dự báo–Δ: trộn | 0.35 | 0.07 đến 0.61 | -0.09 đến 0.65 |
| Spearman: đủ trừ trộn | +0.10 | -0.27 đến +0.45 | -0.21 đến +0.40 |
| AUC tăng | đủ 0.71; trộn 0.31 | | |
| AUC giảm | đủ 0.65; trộn 0.62 | | |

| Q4: thị phần tương lai khi biết tổng của tuần (độ lệch Poisson) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| trọng tài, mọi narrative (535 hàng): đủ so với giữ nguyên | +17.5% | +10.2% đến +25.5% | +8.6% đến +25.8% |
| trọng tài, mọi narrative (535 hàng): đủ so với trộn | +4.0% | +2.7% đến +5.7% | -0.1% đến +7.6% |
| trọng tài, mọi narrative (535 hàng): đủ so với không ngữ nghĩa | +0.2% | -0.2% đến +0.5% | -1.1% đến +1.3% |
| trọng tài, n ≥ 3 (162 hàng): đủ so với giữ nguyên | -7.4% | -18.9% đến +2.8% | -19.1% đến +6.0% |
| trọng tài, n ≥ 3 (162 hàng): đủ so với trộn | +8.9% | +7.3% đến +9.9% | +2.8% đến +13.8% |
| trọng tài, n ≥ 3 (162 hàng): đủ so với không ngữ nghĩa | +1.9% | +1.0% đến +2.7% | +0.3% đến +3.7% |
| bộ chính, mọi narrative (535 hàng): đủ so với giữ nguyên | +31.2% | +23.9% đến +37.6% | +23.4% đến +38.1% |
| bộ chính, mọi narrative (535 hàng): đủ so với trộn | +9.0% | +5.4% đến +12.8% | +5.1% đến +12.9% |
| bộ chính, mọi narrative (535 hàng): đủ so với không ngữ nghĩa | +0.9% | -0.0% đến +1.6% | -0.0% đến +1.8% |
| bộ chính, n ≥ 3 (162 hàng): đủ so với giữ nguyên | +20.0% | +7.0% đến +31.1% | +9.8% đến +28.9% |
| bộ chính, n ≥ 3 (162 hàng): đủ so với trộn | +13.4% | +4.8% đến +19.7% | +7.2% đến +19.7% |
| bộ chính, n ≥ 3 (162 hàng): đủ so với không ngữ nghĩa | +1.2% | -0.3% đến +2.7% | -0.3% đến +2.8% |

Bootstrap khối hai origin kề nhau (sửa tần suất, chấm bằng trọng tài):

- đủ so với hằng số: -13.0% (-18.0% đến -8.8%)
- đủ so với trộn: +0.5% (-3.9% đến +3.9%)
