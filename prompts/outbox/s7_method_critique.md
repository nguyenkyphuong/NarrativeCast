Chỉ đọc, không sửa hay tạo tệp nào trong repo. Không đọc `.env*`. Không chạy lại verdict.

Đọc `docs/06_design.md` §7–14, `docs/05_design.md` §12–15, `reports/tables/s6_{train,trials,test,h2,sensitivity}.md`, `src/narrativecast/forecast/{semantic,intensity,final}.py`.

Kết quả: thêm ngữ nghĩa không cải thiện AP (−0,002), và mô hình yếu với narrative tăng ≥1,5 lần (AP 0,045). Test 2026 đã mở một lần nên không được dùng để chọn phương pháp nữa.

Hãy phản biện và đề xuất, bằng tiếng Việt, Markdown, tối đa 1.200 từ:
1. Vì sao ngữ nghĩa thất bại ở đây? Xếp hạng các nguyên nhân theo bằng chứng trong repo (bài toán, nhãn, tập ứng viên, đặc trưng, bộ học, lực thống kê), và với mỗi nguyên nhân nêu một phép chẩn đoán rẻ trên train.
2. Ngữ nghĩa có thể có giá trị thật ở đâu trong bài toán này: narrative mới có lịch sử ngắn, dự báo số lượng cho mọi narrative, khâu phát hiện và theo dõi, tín hiệu từ nguồn khác? Phát biểu thành giả thuyết kiểm được.
3. Làm sao cải thiện phần dự báo khi chỉ có khoảng 160 nhãn dương? Đề xuất mô hình, mục tiêu học và cách tính xác suất vào Top-K cụ thể, kèm công thức.
4. Một giao thức xác nhận hợp lệ sau khi test đã mở, nêu dữ liệu, giả thuyết chính, tiêu chuẩn đạt và ước lượng lực.
5. Những điều KHÔNG nên làm vì sẽ thành dò kết quả.
