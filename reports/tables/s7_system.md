# S7 — Hệ thống S6b tốt ở đâu, sai ở đâu (test, h = 28; mô tả)

Luật: `docs/07_arbiter.md` §7. Sinh bởi `scripts/s7_system.py`.

| Tuổi narrative | Hàng | RPS mỗi hàng | So với trộn (KTC khối 8) | So với tỉ lệ nền |
|---|---|---|---|---|
| dưới 28 ngày | 251 | 0.22 | +21.8% (+12.3% đến +29.3%) | +36.7% (+25.1% đến +45.9%) |
| 28–84 ngày | 268 | 0.23 | +20.9% (+17.1% đến +24.8%) | +13.1% (+7.4% đến +19.1%) |
| từ 84 ngày | 1405 | 0.24 | +7.4% (+5.8% đến +9.0%) | +12.1% (+8.6% đến +15.7%) |

| Tác giả 28 ngày qua | Hàng | RPS mỗi hàng | So với trộn (KTC khối 8) | So với tỉ lệ nền |
|---|---|---|---|---|
| 3–4 | 461 | 0.22 | +15.7% (+11.4% đến +18.8%) | +20.2% (+16.0% đến +24.8%) |
| 5–9 | 628 | 0.23 | +13.1% (+11.0% đến +15.2%) | +17.7% (+14.0% đến +21.9%) |
| 10–19 | 545 | 0.23 | +9.6% (+6.9% đến +12.2%) | +11.9% (+4.6% đến +19.6%) |
| từ 20 | 290 | 0.26 | +5.0% (-0.5% đến +13.0%) | +15.0% (-0.8% đến +32.5%) |

| Chấm bằng | Mô hình | Chỉ nói khi chắc từ | Nói | Số lần | Nó nêu | Đúng rõ | Ngược hẳn |
|---|---|---|---|---|---|---|---|
| bộ gán chính | đủ | 0.3 | tăng | 278 | 41% | 31% | 3% |
| bộ gán chính | đủ | 0.3 | giảm | 484 | 45% | 49% | 2% |
| bộ gán chính | đủ | 0.4 | tăng | 133 | 49% | 38% | 2% |
| bộ gán chính | đủ | 0.4 | giảm | 256 | 53% | 61% | 2% |
| bộ gán chính | đủ | 0.5 | tăng | 45 | 57% | 53% | 0% |
| bộ gán chính | đủ | 0.5 | giảm | 122 | 63% | 78% | 2% |
| bộ gán chính | đủ | 0.6 | tăng | 12 | 65% | 67% | 0% |
| bộ gán chính | đủ | 0.6 | giảm | 55 | 74% | 93% | 0% |
| bộ gán chính | trộn + đặc trưng | 0.3 | tăng | 211 | 40% | 31% | 4% |
| bộ gán chính | trộn + đặc trưng | 0.3 | giảm | 563 | 41% | 43% | 4% |
| bộ gán chính | trộn + đặc trưng | 0.4 | tăng | 82 | 48% | 39% | 1% |
| bộ gán chính | trộn + đặc trưng | 0.4 | giảm | 258 | 48% | 53% | 1% |
| bộ gán chính | trộn + đặc trưng | 0.5 | tăng | 31 | 55% | 65% | 0% |
| bộ gán chính | trộn + đặc trưng | 0.5 | giảm | 67 | 59% | 78% | 0% |
| bộ gán chính | trộn + đặc trưng | 0.6 | tăng | 6 | 63% | 100% | 0% |
| bộ gán chính | trộn + đặc trưng | 0.6 | giảm | 20 | 72% | 95% | 0% |
| trọng tài | đủ | 0.3 | tăng | 51 | 42% | 14% | 10% |
| trọng tài | đủ | 0.3 | giảm | 99 | 44% | 26% | 6% |
| trọng tài | đủ | 0.4 | tăng | 25 | 51% | 16% | 16% |
| trọng tài | đủ | 0.4 | giảm | 52 | 52% | 27% | 4% |
| trọng tài | đủ | 0.5 | tăng | 9 | 60% | 11% | 22% |
| trọng tài | đủ | 0.5 | giảm | 20 | 66% | 40% | 0% |
| trọng tài | đủ | 0.6 | tăng | 3 | 69% | 0% | 33% |
| trọng tài | đủ | 0.6 | giảm | 11 | 75% | 36% | 0% |
| trọng tài | trộn + đặc trưng | 0.3 | tăng | 41 | 41% | 7% | 20% |
| trọng tài | trộn + đặc trưng | 0.3 | giảm | 120 | 41% | 22% | 8% |
| trọng tài | trộn + đặc trưng | 0.4 | tăng | 17 | 49% | 6% | 18% |
| trọng tài | trộn + đặc trưng | 0.4 | giảm | 52 | 49% | 29% | 4% |
| trọng tài | trộn + đặc trưng | 0.5 | tăng | 9 | 56% | 11% | 22% |
| trọng tài | trộn + đặc trưng | 0.5 | giảm | 12 | 62% | 33% | 0% |
| trọng tài | trộn + đặc trưng | 0.6 | tăng | 2 | 65% | 0% | 0% |
| trọng tài | trộn + đặc trưng | 0.6 | giảm | 5 | 72% | 40% | 0% |

| Số người thật | Hàng | Phần trong tổng CRPS |
|---|---|---|
| trên khoảng 95% | 89 (1.6%) | 8% |
| dưới khoảng 95% | 14 (0.2%) | 3% |
| trong khoảng | 5542 (98.2%) | 89% |

| Case | Số hàng đủ điều kiện | T | Mệnh đề | p giảm / chưa rõ / tăng | Số người: trước → dự báo → thật | Nhãn chính | Trọng tài: trước → sau, hướng | Theo tuần (4 trước \| 4 sau) |
|---|---|---|---|---|---|---|---|---|
| đúng | 59 | 2026-04-27 | AI enhances productivity for non-creative tasks | 3% / 26% / 72% | 29 → 49.4 → 52 | tăng | 6 → 9, chưa rõ | 6, 10, 6, 8 \| 4, 15, 18, 16 |
| báo động giả | 92 | 2026-03-02 | AI-generated code is unreliable and often fails to compile or solve the problem | 10% / 42% / 48% | 64 → 78.1 → 51 | giảm | 10 → 3, giảm | 23, 12, 17, 15 \| 18, 16, 16, 9 |
| bỏ sót | 52 | 2026-02-02 | AI generated code increases maintenance burden over time | 28% / 67% / 5% | 5 → 3.7 → 10 | tăng | 7 → 15, tăng | 3, 0, 2, 1 \| 2, 4, 0, 4 |
