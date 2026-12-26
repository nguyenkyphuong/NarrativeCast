Nguồn: Codex CLI, gpt-6.2-astra, effort high, 26/12/2026 10:54. Đề: `prompts/outbox/s7_final_check.md`. Đã sửa bài theo cả 5 mục.

1. **Q2 trượt đúng luật.** “Hệ thống chỉ đoán được hướng theo phép đo của chính nó” đúng theo quy ước vì trung vị 7 ≥ 4. Hai KTC của −3,7% đều chứa 0, nên chưa chứng minh hệ thống thua hằng số. “Q2 phải ra khoảng +15 đến +18%” quá chắc với một kỳ vọng mô phỏng. Cần khai ngưỡng 4 được thêm sau validation âm và Q4 được chọn sau khi thấy lợi thế trên validation.

2. **Hồi quy về trung bình hợp lý, nhưng chưa định lượng được.** “Phần lớn là đoán sai số của phép đếm” và “sẽ thổi phồng kết quả” mạnh quá. Trong Q5, giữ nguyên nhóm đo tương lai, chỉ đổi mốc A sang B đã làm lợi thế so với hằng số đổi dấu. Điều này phù hợp với việc đầu vào và nhãn dùng chung số đếm nhiễu. Mốc B cũng có thể đo một nhóm tác giả có xu hướng riêng, hoặc xác suất học cho mốc A kém hiệu chỉnh ở B. Tám lần chia chưa tách được các cơ chế này.

3. **Q4.** “Ngang với giữ nguyên thị phần” suy tương đương từ −0,1%, dù KTC theo narrative trải từ −8,1% đến +11,0%. “Với bộ hai làm người chấm thì kém giữ nguyên 5,3%” chỉ đúng về ước lượng điểm, KTC theo narrative chứa 0. Trên mọi narrative, so sánh chính với trộn **không đạt**.

4. **Số liệu.** “Hai bộ gán nhãn gần như không đồng ý về hướng (κ 0,11)” phải là **κ 0,09** theo bảng kèm. “Mỗi lô một người đọc” bỏ sót 1.880 bài Gemini và Opus cùng đọc. Cần phân biệt 308 lô được tính vào độ phủ với lượt đọc bổ sung. Tỷ lệ 36% dùng mẫu 25% tác giả làm mẫu số, còn 8–9% dùng mọi bài.

5. **Xếp hạng.** “Đủ để xếp hạng tham khảo” vượt bằng chứng về ích lợi thực tế. Ngược lại, “Phần còn lại là tín hiệu yếu” bỏ nhẹ một kết quả cụ thể: tương quan chỉ 0,15 nhưng chênh so với trộn là +0,13, cả hai KTC đều dương. Điều đó xác nhận lợi thế xếp hạng trên mẫu chấm, chưa xác nhận độ chính xác Top‑K.