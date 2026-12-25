# Vết xe đổ của session trước

Chỉ ghi lỗi đã mắc và số đã đo. Không phải thiết kế, không phải lời khuyên chọn phương pháp.

## Lỗi về cách làm
1. **Quên mục tiêu.** Người dùng cần một hệ thống dự đoán hướng thảo luận của một chủ đề. Session trước sa vào câu "ngữ nghĩa có giúp không" (H1, H5–H8), dù được nhắc nhiều lần.
2. **Mò cua**: thử nhiều hướng nhỏ nối tiếp, không biết trước còn bao nhiêu chỗ để cải thiện.
3. **Báo tin vui quá sớm** rồi phải rút: H6 (nhãn thứ hai không xác nhận), D1, "gần chạm trần 92%", 13,6%.
4. **Lấn sang S7** khi phần mô hình chưa xong.

## Lỗi kỹ thuật
| Lỗi | Hậu quả đã đo |
|---|---|
| Đối thủ quá yếu | Mô hình "thắng" công thức nửa–nửa 7,6–9,3%; so với công thức trộn cuốn chiếu thì ở train còn 3,9% |
| Quy dự báo theo tổng thật của tương lai | 13,6% thành 7,0%, KTC chứa 0 |
| Chấm lên/xuống so với mức hiện tại đo có nhiễu | Hồi quy về trung bình tự tạo ra khả năng "đoán hướng"; bỏ bớt nửa số tác giả mà AUC lại tăng 0,635 → 0,683 |
| Mốc 0% quá dễ, vài narrative lớn chi phối | "Giải thích 92%"; đổi mốc sang "giữ nguyên" còn 36–47% |
| Ablation không lồng nhau (V3 thiếu số đếm dài hạn mà C336 có) | Kết luận về ngữ nghĩa bị lệch |
| Kết quả train không lặp lại | Thêm ngữ nghĩa: train +6,6%, validation +0,9%, test −0,3% |
| Chỉ tin một bộ nhãn | H6: 8,0% với nhãn chính, 0,5% với nhãn thứ hai |
| Nhãn thứ hai chỉ có từ 2026, dùng nhầm để học hệ số từ quá khứ | Số vô nghĩa, phải bỏ |

## Tình trạng dữ liệu cần biết
- **Test 2026 đã bị xem nhiều lần** (`docs/07_disclosure.md`), validation cũng vậy. Không gọi là sạch.
- Nhãn do máy gán: precision 0,76 (450 cặp), giữ được khoảng 49% cặp đúng. Mất thêm 25% tác giả ở đầu vào làm sai số công thức nửa–nửa tăng 5–8%.
- D1 (thử hai lớp, h = 28): đúng hướng 0,64–0,67; luôn đoán "giảm" 0,60–0,64.
- Mọi số trong `07_analysis.md`, `08_direction.md` và bảng `s7_*` là bản nháp, chưa soát xong.
