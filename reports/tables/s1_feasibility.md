# S1 — Phép thử khả thi (dữ liệu 05/2024–06/2025, chủ đề AI viết code trên Hacker News)

48.020 văn bản, MiniLM, origin hằng tuần. Đánh giá cuốn chiếu bằng hồi quy logistic chỉ dùng tần suất. **Chỉ để kiểm tra tính khả thi, không phải kết quả của đồ án**: narrative là cụm k-means thô, chưa có khoảng tin cậy.

## Độ ổn định
| Cách phát hiện | ARI giữa hai seed | ARI giữa hai tuần liên tiếp |
|---|---|---|
| Gom lại từ đầu mỗi tuần, 30 / 50 / 80 cụm | 0,368 / 0,294 / 0,250 | chưa đo |
| Kho narrative bền vững, 30 / 50 | 0,513 / 0,405 | 0,923 / 0,918 |

## Nhãn "lọt Top-K tương lai" (kho 50 narrative, đếm tác giả khác nhau)
| K | h | Số dương / tổng | AP tỉ lệ nền | AP mức 7 ngày | AP logistic thời gian |
|---|---|---|---|---|---|
| 10 | 3 | 165 / 2040 | 0,066 | 0,26 | 0,33 |
| 10 | 7 | 123 / 2040 | 0,044 | 0,21 | 0,35 |
| 10 | 14 | 112 / 2040 | 0,039 | 0,12 | 0,43 |
| 5 | 3 | 106 / 2295 | 0,044 | 0,23 | 0,31 |
| 5 | 7 | 88 / 2295 | 0,037 | 0,23 | 0,34 |
| 5 | 14 | 73 / 2295 | 0,032 | 0,26 | 0,37 |

Nhãn chặt (thêm điều kiện tăng ≥ 1,5 lần), K=10: AP logistic 0,24 / 0,15 / 0,27 so với nền 0,052 / 0,027 / 0,023 ở h = 3 / 7 / 14.

## Nhiễu đếm của nhãn v1 (ngưỡng thị phần + tăng 1,5 lần + kiểm định nhị thức, 50 cụm)
| h | Dương quan sát | Dương kỳ vọng nếu thị phần không đổi |
|---|---|---|
| 3 | 142 | 43,5 |
| 7 | 134 | 18,6 |
| 14 | 101 | 3,1 |

Mô phỏng giả định văn bản độc lập, nên **đánh giá thấp** nhiễu thật (bình luận cùng thread phụ thuộc nhau).

## Ngữ nghĩa thô
Nhãn v1 chưa có kiểm định nhị thức, 40 cụm, h=7: AP chỉ thời gian 0,155; thêm độ gắn kết và độ trôi tâm cụm 0,157. Chưa thấy lợi ích.
