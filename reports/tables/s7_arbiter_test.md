# S7 — Phân xử nhãn hướng bằng trọng tài đọc mở, test, h = 28

Luật: `docs/07_arbiter.md`. Sinh bởi `scripts/s7_arbiter.py report`.

Bài trọng tài đã đọc: 12314 (gpt-6-2-astra 89 lô, claude-opus-5-6 40 lô, gemini-4-neon-medium 179 lô); Gemini và Opus 5.6 cùng đọc 1880; 12 origin.

| Phép đo | Cặp bài–narrative | n trung vị (hàng hệ thống nói) | Giảm / chưa rõ / tăng |
|---|---|---|---|
| bộ chính | 12623 | 8 | 24% / 60% / 16% |
| trọng tài | 14260 | 7 | 17% / 72% / 10% |
| Gemini một mình | 6554 | 3 | 16% / 78% / 6% |
| Bỏ GPT | 7315 | 3 | 14% / 78% / 8% |
| Hai người đọc cùng nêu | 935 | 0 | 8% / 92% / 0% |
| Gemini, bài chung | 1269 | 0 | 16% / 84% / 0% |
| Opus 5.6, bài chung | 1988 | 1 | 20% / 77% / 2% |

Hàng chấm: 379 trên 480 hàng hệ thống nói.

Phần bài đã đọc theo từng cửa sổ 28 ngày (của mọi bài, mẫu là 25% tác giả): 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 9%, 8%, 9%, 9%.

| Đồng ý về hướng | Spearman Δ | κ nhãn |
|---|---|---|
| Hai nửa tác giả của trọng tài (20 lần chia) | 0.05 | 0.03 |
| Gemini và Opus 5.6 (cùng bài) | 0.57 | 0.29 |
| Trọng tài và bộ chính | 0.28 | 0.16 |
| Trọng tài và bộ hai | 0.09 | 0.04 |
| Bộ chính và bộ hai | 0.03 | 0.09 |

| Q1 (357 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| Spearman với bộ chính | 0.30 | 0.22 đến 0.39 | 0.19 đến 0.41 |
| Spearman với bộ hai | 0.09 | 0.00 đến 0.16 | -0.03 đến 0.21 |
| Chênh (chính trừ hai) | +0.21 | +0.11 đến +0.35 | +0.04 đến +0.36 |

Chỉ hàng bộ hai có n ≥ 3 (286 hàng): bộ chính 0.26, bộ hai 0.21.

Chỉ narrative đã sống ở T−28 ngày (309 hàng): bộ chính 0.27, bộ hai 0.20.

| Q2, Q3: chấm bằng trọng tài (379 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -3.7% | -10.5% đến +3.4% | -9.9% đến +2.4% |
| RPS, sửa tần suất: đủ so với trộn | +1.4% | -2.7% đến +5.4% | -1.8% đến +4.8% |
| RPS, sửa tần suất: trộn so với hằng số | -5.2% | -9.2% đến -0.9% | -9.6% đến -1.1% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +0.7% | -2.3% đến +3.2% | -1.3% đến +2.9% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +0.8% | -1.7% đến +2.5% | -1.1% đến +2.8% |
| RPS, để nguyên: đủ so với hằng số | -11.3% | -19.5% đến -3.5% | -21.6% đến -2.2% |
| RPS, để nguyên: đủ so với trộn | +1.3% | -3.8% đến +5.9% | -2.4% đến +5.6% |
| RPS, để nguyên: trộn so với hằng số | -12.8% | -18.3% đến -7.0% | -21.3% đến -5.8% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.1% | -2.7% đến +4.4% | -1.3% đến +3.6% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +0.7% | -1.9% đến +2.9% | -1.4% đến +3.0% |
| Spearman dự báo–Δ: đủ | 0.15 | 0.04 đến 0.27 | 0.05 đến 0.24 |
| Spearman dự báo–Δ: trộn | 0.01 | -0.08 đến 0.11 | -0.07 đến 0.10 |
| Spearman: đủ trừ trộn | +0.13 | +0.08 đến +0.20 | +0.08 đến +0.19 |
| AUC tăng | đủ 0.55; trộn 0.47 | | |
| AUC giảm | đủ 0.61; trộn 0.54 | | |

| Đối chiếu: cùng hàng, nhãn bộ chính (379 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | +17.5% | +13.0% đến +22.1% | +12.8% đến +22.4% |
| RPS, sửa tần suất: đủ so với trộn | +11.2% | +8.6% đến +13.7% | +7.7% đến +14.6% |
| RPS, sửa tần suất: trộn so với hằng số | +7.1% | +3.0% đến +11.3% | +3.0% đến +11.0% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +6.2% | +4.3% đến +8.0% | +3.7% đến +8.9% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +3.3% | +1.5% đến +4.9% | +0.9% đến +5.9% |
| RPS, để nguyên: đủ so với hằng số | +17.5% | +13.0% đến +22.1% | +12.8% đến +22.4% |
| RPS, để nguyên: đủ so với trộn | +11.2% | +8.6% đến +13.7% | +7.7% đến +14.6% |
| RPS, để nguyên: trộn so với hằng số | +7.1% | +3.0% đến +11.3% | +3.0% đến +11.0% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +6.2% | +4.3% đến +8.0% | +3.7% đến +8.9% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +3.3% | +1.5% đến +4.9% | +0.9% đến +5.9% |
| Spearman dự báo–Δ: đủ | 0.54 | 0.47 đến 0.61 | 0.46 đến 0.61 |
| Spearman dự báo–Δ: trộn | 0.33 | 0.24 đến 0.41 | 0.24 đến 0.42 |
| Spearman: đủ trừ trộn | +0.21 | +0.17 đến +0.25 | +0.15 đến +0.28 |
| AUC tăng | đủ 0.75; trộn 0.64 | | |
| AUC giảm | đủ 0.79; trộn 0.69 | | |

| Độ nhạy: n trọng tài ≥ 10 (182 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -0.2% | -7.8% đến +7.6% | -9.8% đến +8.6% |
| RPS, sửa tần suất: đủ so với trộn | +4.2% | -2.4% đến +9.8% | -0.9% đến +9.3% |
| RPS, sửa tần suất: trộn so với hằng số | -4.5% | -9.2% đến +1.0% | -12.9% đến +2.7% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +2.0% | -2.1% đến +5.5% | -1.2% đến +5.4% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +1.6% | -1.5% đến +4.3% | -1.2% đến +4.9% |
| RPS, để nguyên: đủ so với hằng số | -5.5% | -14.8% đến +2.4% | -19.3% đến +5.6% |
| RPS, để nguyên: đủ so với trộn | +3.6% | -4.3% đến +10.2% | -2.1% đến +9.4% |
| RPS, để nguyên: trộn so với hằng số | -9.4% | -14.2% đến -4.3% | -21.4% đến +0.1% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.7% | -3.5% đến +6.5% | -1.8% đến +5.4% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +1.2% | -2.9% đến +4.7% | -1.9% đến +4.5% |
| Spearman dự báo–Δ: đủ | 0.22 | 0.09 đến 0.34 | 0.07 đến 0.37 |
| Spearman dự báo–Δ: trộn | 0.05 | -0.06 đến 0.16 | -0.08 đến 0.18 |
| Spearman: đủ trừ trộn | +0.17 | +0.03 đến +0.30 | +0.06 đến +0.27 |
| AUC tăng | đủ 0.61; trộn 0.46 | | |
| AUC giảm | đủ 0.64; trộn 0.59 | | |

| Độ nhạy: bỏ GPT-6.2 (288 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -2.0% | -10.1% đến +6.0% | -10.1% đến +5.3% |
| RPS, sửa tần suất: đủ so với trộn | +2.7% | -1.6% đến +8.1% | -2.0% đến +7.3% |
| RPS, sửa tần suất: trộn so với hằng số | -4.9% | -11.0% đến -0.3% | -10.4% đến -0.4% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | +1.1% | -1.6% đến +4.0% | -2.2% đến +4.0% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +0.8% | -1.2% đến +3.1% | -2.0% đến +3.2% |
| RPS, để nguyên: đủ so với hằng số | -19.0% | -35.9% đến -5.6% | -38.1% đến -4.9% |
| RPS, để nguyên: đủ so với trộn | +2.4% | -2.7% đến +7.8% | -3.3% đến +7.9% |
| RPS, để nguyên: trộn so với hằng số | -21.9% | -37.9% đến -10.2% | -39.0% đến -9.4% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | +1.2% | -2.2% đến +4.5% | -2.4% đến +4.7% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +0.6% | -2.0% đến +2.8% | -2.3% đến +3.3% |
| Spearman dự báo–Δ: đủ | 0.12 | -0.01 đến 0.23 | 0.01 đến 0.23 |
| Spearman dự báo–Δ: trộn | 0.00 | -0.13 đến 0.13 | -0.11 đến 0.11 |
| Spearman: đủ trừ trộn | +0.12 | +0.04 đến +0.19 | +0.05 đến +0.19 |
| AUC tăng | đủ 0.53; trộn 0.44 | | |
| AUC giảm | đủ 0.56; trộn 0.50 | | |

| Độ nhạy: Gemini một mình (267 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -1.5% | -10.5% đến +7.7% | -9.2% đến +6.1% |
| RPS, sửa tần suất: đủ so với trộn | +1.4% | -5.0% đến +8.6% | -3.6% đến +6.1% |
| RPS, sửa tần suất: trộn so với hằng số | -2.9% | -6.4% đến +0.4% | -8.3% đến +2.1% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -0.2% | -4.1% đến +3.9% | -3.7% đến +3.0% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | -0.2% | -3.0% đến +2.6% | -3.2% đến +2.6% |
| RPS, để nguyên: đủ so với hằng số | -19.5% | -35.8% đến -6.1% | -36.4% đến -6.5% |
| RPS, để nguyên: đủ so với trộn | -0.6% | -9.4% đến +8.1% | -6.7% đến +4.8% |
| RPS, để nguyên: trộn so với hằng số | -18.7% | -29.3% đến -10.1% | -33.8% đến -7.2% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | -0.6% | -5.9% đến +4.7% | -5.0% đến +3.1% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | -0.9% | -4.2% đến +2.0% | -4.4% đến +2.1% |
| Spearman dự báo–Δ: đủ | 0.16 | 0.04 đến 0.26 | 0.05 đến 0.29 |
| Spearman dự báo–Δ: trộn | 0.04 | -0.07 đến 0.14 | -0.08 đến 0.16 |
| Spearman: đủ trừ trộn | +0.12 | +0.04 đến +0.21 | +0.05 đến +0.21 |
| AUC tăng | đủ 0.49; trộn 0.41 | | |
| AUC giảm | đủ 0.58; trộn 0.55 | | |

| Độ nhạy: Gemini và Opus 5.6 cùng nêu (36 hàng) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| RPS, sửa tần suất: đủ so với hằng số | -24.4% | -106.9% đến -8.5% | -116.6% đến -6.5% |
| RPS, sửa tần suất: đủ so với trộn | -17.4% | -88.6% đến -3.7% | -149.3% đến -3.1% |
| RPS, sửa tần suất: trộn so với hằng số | -6.0% | -15.5% đến +3.6% | -15.5% đến +6.7% |
| RPS, sửa tần suất: đủ so với trộn + đặc trưng | -6.4% | -22.4% đến -1.5% | -25.2% đến -1.1% |
| RPS, sửa tần suất: đủ so với không ngữ nghĩa | +9.7% | -0.4% đến +32.0% | -0.6% đến +39.2% |
| RPS, để nguyên: đủ so với hằng số | -188.6% | -742.1% đến -69.6% | -2227.4% đến -55.5% |
| RPS, để nguyên: đủ so với trộn | -16.9% | -43.3% đến +1.8% | -50.6% đến +8.9% |
| RPS, để nguyên: trộn so với hằng số | -146.8% | -573.7% đến -51.7% | -2072.5% đến -26.7% |
| RPS, để nguyên: đủ so với trộn + đặc trưng | -4.5% | -15.2% đến +4.4% | -17.3% đến +9.1% |
| RPS, để nguyên: đủ so với không ngữ nghĩa | +4.9% | +0.9% đến +8.8% | -1.9% đến +11.5% |
| Spearman dự báo–Δ: đủ | -0.14 | -0.39 đến 0.20 | -0.49 đến 0.25 |
| Spearman dự báo–Δ: trộn | -0.15 | -0.46 đến 0.28 | -0.44 đến 0.26 |
| Spearman: đủ trừ trộn | +0.01 | -0.26 đến +0.28 | -0.32 đến +0.21 |
| AUC giảm | đủ 0.26; trộn 0.51 | | |

| Q4: thị phần tương lai khi biết tổng của tuần (độ lệch Poisson) | Giá trị | KTC theo origin | KTC theo narrative |
|---|---|---|---|
| trọng tài, mọi narrative (1432 hàng): đủ so với giữ nguyên | +17.6% | +14.6% đến +20.4% | +10.6% đến +24.4% |
| trọng tài, mọi narrative (1432 hàng): đủ so với trộn | +3.2% | +2.3% đến +4.0% | -0.3% đến +7.2% |
| trọng tài, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | -0.3% | -0.5% đến -0.0% | -1.1% đến +0.5% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với giữ nguyên | -0.1% | -4.5% đến +4.3% | -8.1% đến +11.0% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với trộn | +11.1% | +9.6% đến +12.6% | +6.2% đến +14.6% |
| trọng tài, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.1% | +0.7% đến +1.5% | +0.4% đến +1.7% |
| bộ chính, mọi narrative (1432 hàng): đủ so với giữ nguyên | +32.9% | +27.7% đến +37.9% | +28.1% đến +37.3% |
| bộ chính, mọi narrative (1432 hàng): đủ so với trộn | +14.7% | +12.0% đến +17.1% | +11.9% đến +17.3% |
| bộ chính, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | +1.2% | +0.5% đến +1.9% | +0.5% đến +1.9% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với giữ nguyên | +29.2% | +22.5% đến +35.8% | +22.5% đến +35.6% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với trộn | +20.7% | +16.9% đến +23.8% | +16.7% đến +24.6% |
| bộ chính, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.3% | +0.3% đến +2.2% | +0.1% đến +2.5% |
| bộ hai, mọi narrative (1432 hàng): đủ so với giữ nguyên | +11.3% | +8.6% đến +14.2% | +5.0% đến +18.2% |
| bộ hai, mọi narrative (1432 hàng): đủ so với trộn | +5.8% | +4.3% đến +6.9% | +2.6% đến +9.2% |
| bộ hai, mọi narrative (1432 hàng): đủ so với không ngữ nghĩa | +0.3% | -0.1% đến +0.7% | -0.4% đến +1.1% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với giữ nguyên | -5.3% | -9.6% đến -0.7% | -11.7% đến +3.2% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với trộn | +13.0% | +11.6% đến +14.3% | +10.7% đến +15.3% |
| bộ hai, n ≥ 3 (480 hàng): đủ so với không ngữ nghĩa | +1.3% | +0.6% đến +2.0% | +0.5% đến +2.0% |

Bootstrap khối hai origin kề nhau (sửa tần suất, chấm bằng trọng tài):

- đủ so với hằng số: -3.7% (-9.1% đến +1.7%)
- đủ so với trộn: +1.4% (-1.9% đến +4.1%)
