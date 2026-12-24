# S4 — So các cách dựng kho (origin chỉnh, chưa phải nghiệm thu)

Gán hình học, trước bộ kiểm. Hai seed, mỗi seed bỏ ngẫu nhiên 10% tác giả khi học. Số cụm của A, A+, B, B+ bằng số phần tử đang hoạt động của C. Lệnh: `python -m narrativecast.narratives.compare stability|links|coverage --origins 2023-10-02 2024-06-03 2025-03-31`.

## Độ ổn định (G3: hai seed ≥ 0,60, hai tuần ≥ 0,80)

| Cách | Origin | ARI hai seed | Cùng gán | ARI kể cả chưa khớp | ARI hai tuần | Gán |
|---|---|---|---|---|---|---|
| C. Kho theo mật độ | 2023-10-02 | 0.86 | 0.70 | 0.64 | 0.96 | 0.42 |
| C. Kho theo mật độ | 2024-06-03 | 0.77 | 0.67 | 0.58 | 1.00 | 0.42 |
| C. Kho theo mật độ | 2025-03-31 | 0.81 | 0.63 | 0.51 | 0.97 | 0.45 |
| C. Kho theo mật độ | trung bình | 0.81 | 0.67 | 0.58 | 0.98 | 0.43 |
| A. Gom lại, nối bằng độ tương đồng | 2023-10-02 | 0.37 | 0.65 | 0.37 | 0.40 | 0.58 |
| A. Gom lại, nối bằng độ tương đồng | 2024-06-03 | 0.36 | 0.68 | 0.40 | 0.40 | 0.60 |
| A. Gom lại, nối bằng độ tương đồng | 2025-03-31 | 0.38 | 0.70 | 0.43 | 0.42 | 0.60 |
| A. Gom lại, nối bằng độ tương đồng | trung bình | 0.37 | 0.67 | 0.40 | 0.41 | 0.59 |
| A+. Như A, thêm độ phủ hai chiều | 2023-10-02 | 0.37 | 0.65 | 0.37 | 0.40 | 0.58 |
| A+. Như A, thêm độ phủ hai chiều | 2024-06-03 | 0.36 | 0.68 | 0.40 | 0.40 | 0.60 |
| A+. Như A, thêm độ phủ hai chiều | 2025-03-31 | 0.38 | 0.70 | 0.43 | 0.42 | 0.60 |
| A+. Như A, thêm độ phủ hai chiều | trung bình | 0.37 | 0.67 | 0.40 | 0.41 | 0.59 |
| B. k-means khởi động ấm | 2023-10-02 | 0.58 | 0.67 | 0.48 | 1.00 | 0.53 |
| B. k-means khởi động ấm | 2024-06-03 | 0.66 | 0.67 | 0.49 | 1.00 | 0.52 |
| B. k-means khởi động ấm | 2025-03-31 | 0.60 | 0.64 | 0.45 | 1.00 | 0.52 |
| B. k-means khởi động ấm | trung bình | 0.61 | 0.66 | 0.47 | 1.00 | 0.52 |
| B+. Như B, tâm đầu từ đồng thuận | 2023-10-02 | 0.61 | 0.66 | 0.46 | 1.00 | 0.54 |
| B+. Như B, tâm đầu từ đồng thuận | 2024-06-03 | 0.67 | 0.67 | 0.50 | 1.00 | 0.52 |
| B+. Như B, tâm đầu từ đồng thuận | 2025-03-31 | 0.63 | 0.65 | 0.46 | 1.00 | 0.52 |
| B+. Như B, tâm đầu từ đồng thuận | trung bình | 0.64 | 0.66 | 0.47 | 1.00 | 0.53 |

C ổn định nhất giữa hai seed nhưng gán ít bài hơn. B, B+ đạt hai tuần gần 1 một phần vì tâm mỗi tuần chỉ dời 20%. A và A+ trùng nhau vì ARI không nhìn mã narrative; phần khác nhau nằm ở bảng dưới.

## Ablation nối: mã có được giữ qua một tuần không

Đo trên bài của các tác giả bị bỏ khi học. "Nối đúng" = cặp cùng mã chia sẻ ít nhất 30% bài theo cả hai chiều. A+ dùng chính tiêu chí này để nối (trên bài khác), nên cột đó có phần thiên cho A+. Mẫu nhỏ, chưa có khoảng tin cậy.

| Cách | Bài | Giữ mã | Cặp nối có bài | Nối đúng |
|---|---|---|---|---|
| C. Kho theo mật độ | 325 | 0.98 | 143 | 1.00 |
| A. Gom lại, nối bằng độ tương đồng | 242 | 0.56 | 132 | 0.63 |
| A+. Như A, thêm độ phủ hai chiều | 242 | 0.51 | 104 | 0.71 |
| B. k-means khởi động ấm | 341 | 1.00 | 163 | 1.00 |
| B+. Như B, tâm đầu từ đồng thuận | 365 | 1.00 | 171 | 1.00 |

## Độ phủ: cụm lớn nhất tìm độc lập trong [T, T+14)

| Origin | Cụm | Kho đã có | Hoàn toàn mới | Bị bỏ sót |
|---|---|---|---|---|
| 2023-10-02 | 9 | 8 | 1 | 0 |
| 2024-06-03 | 6 | 6 | 0 | 0 |
| 2025-03-31 | 10 | 10 | 0 | 0 |

"Kho đã có" chỉ xét khoảng cách tâm, và dùng cùng bộ dò với C nên có lợi cho C. Phủ của tập ứng viên C_T đo sau khi có điểm bộ kiểm.
