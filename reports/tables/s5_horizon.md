# S5 — Kiểm chứng horizon (chỉ train)

114 origin chung cho mọi h. Luật chọn (đặt sau khi đã thấy số nhãn và cột B, xem §13) ở `docs/05_design.md` §10; mọi h đếm bằng kho đóng băng tại T. A: tương quan giữa hai nửa thread của mức thay đổi thị phần, 40 lần chia, 0 là nhiễu thuần; 'gần nghĩa' là đếm theo khoảng cách, nhiều bài hơn nhưng lẫn ý. KTC 95%, khối 4 tuần.

| h | Dương | Giai đoạn test | A: bài đã xác nhận | A: bài gần nghĩa | B: tương quan với lượng bài | AP nền / mức / logistic T | C: logistic − mức |
|---|---|---|---|---|---|---|---|
| 3 | 48 | 116 | 0.013 (-0.023 đến 0.043) | 0.018 (-0.007 đến 0.040) | 0.40 (0.26 đến 0.52) | 0.031 / 0.129 / 0.129 | 0.000 (-0.070 đến 0.056) |
| 7 | 67 | 50 | 0.015 (-0.018 đến 0.046) | 0.045 (0.015 đến 0.074) | 0.37 (0.21 đến 0.52) | 0.042 / 0.159 / 0.196 | 0.037 (-0.021 đến 0.099) |
| 14 | 105 | 25 | 0.010 (-0.033 đến 0.053) | 0.062 (0.030 đến 0.092) | 0.38 (0.18 đến 0.54) | 0.062 / 0.184 / 0.230 | 0.046 (-0.006 đến 0.095) |
| 21 | 119 | 16 | 0.021 (-0.029 đến 0.067) | 0.073 (0.042 đến 0.102) | 0.18 (-0.09 đến 0.40) | 0.064 / 0.109 / 0.149 | 0.040 (0.011 đến 0.085) |
| 28 | 159 | 12 | 0.028 (-0.021 đến 0.072) | 0.079 (0.049 đến 0.108) | -0.06 (-0.32 đến 0.19) | 0.085 / 0.142 / 0.241 | 0.098 (0.041 đến 0.154) |

## Đối chứng: một kho duy nhất, hai cửa sổ 14 ngày cách nhau xa dần

Kho tại U, chỉ narrative sinh trước U − 28 ngày. Nếu A tăng theo khoảng cách ở đây thì thay đổi không phải do nối kho.

| Khoảng cách giữa tâm hai cửa sổ | A: bài đã xác nhận | A: bài gần nghĩa |
|---|---|---|
| 14 ngày | 0.023 (-0.025 đến 0.070) | 0.050 (0.019 đến 0.079) |
| 21 ngày | 0.011 (-0.043 đến 0.058) | 0.052 (0.015 đến 0.086) |
| 28 ngày | -0.003 (-0.051 đến 0.041) | 0.056 (0.022 đến 0.086) |
