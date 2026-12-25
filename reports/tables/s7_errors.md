# S7 — Phân tích lỗi của V3 (test, h = 28; mô tả)

| Tuổi | Hàng | Phần trong tổng lỗi | Biết tổng thật: giảm so với trộn | Không biết tổng: giảm so với trộn |
|---|---|---|---|---|
| dưới 28 ngày | 323 | 8% | +31.1% (+17.7% đến +42.6%) | +24.5% (+10.6% đến +36.9%) |
| 28–84 ngày | 543 | 14% | +29.4% (+23.9% đến +35.9%) | +22.4% (+8.8% đến +32.7%) |
| từ 84 ngày | 4779 | 78% | +7.4% (+1.3% đến +12.2%) | +2.2% (-4.2% đến +9.8%) |

| Tác giả 28 ngày qua | Hàng | Phần trong tổng lỗi | Biết tổng thật: giảm so với trộn | Không biết tổng: giảm so với trộn |
|---|---|---|---|---|
| 0 | 2774 | 29% | -1.4% (-6.4% đến +3.3%) | -2.5% (-7.8% đến +2.8%) |
| 1–4 | 1408 | 33% | +14.7% (+11.1% đến +17.9%) | +13.2% (+9.9% đến +16.5%) |
| 5–19 | 1173 | 29% | +22.5% (+14.8% đến +29.1%) | +8.8% (-9.7% đến +24.8%) |
| từ 20 | 290 | 9% | +17.5% (-5.9% đến +36.4%) | +5.2% (-2.9% đến +22.7%) |

Khoảng 95%: nhị thức âm, phương sai m + 0.21·m², độ phân tán học trên validation (bản đầu dùng Poisson nên đếm dư; sửa sau khi soát).

| Bất ngờ | Hàng | Phần trong tổng lỗi | Nhãn thứ hai lệch cùng chiều |
|---|---|---|---|
| bùng lên | 114 (2%) | 16% | 75% |
| tụt xuống | 7 (0%) | 1% | 100% |
| trong khoảng 95% | 5524 (98%) | 83% | – |

Mức nền: trong mọi hàng, nhãn thứ hai trên 1,25 ở 38%, dưới 0,8 ở 54%.

| Case | Số hàng đủ điều kiện | T | Narrative | n28 | Dự báo V3 | Trộn | Thật | Nhãn thứ hai |
|---|---|---|---|---|---|---|---|---|
| đúng | 275 | 2026-05-04 | 370 | 9.0 | 10.3 | 6.3 | 27 | 115 |
| báo động giả | 133 | 2026-03-23 | 40 | 22.0 | 40.1 | 27.7 | 13 | 5 |
| bỏ sót | 266 | 2026-01-12 | 8 | 26.0 | 16.2 | 21.5 | 46 | 37 |
