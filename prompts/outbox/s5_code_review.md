Soát lỗi mã S5, chỉ đọc, KHÔNG sửa file, KHÔNG chạy lệnh dài, KHÔNG in thống kê nào của dữ liệu từ 01/2026.
Đọc: src/narrativecast/forecast/*.py, scripts/s5_horizon.py, tests/test_forecast.py; luật ở docs/05_design.md (§2, 4, 8–11).
Tìm: rò rỉ tương lai (đặc trưng, huấn luyện cuốn chiếu, hiệu chuẩn, chọn siêu tham số), nhãn sai so với định nghĩa, null sai, bootstrap/MDE/AP sai, so sánh baseline không công bằng, phép chia đôi thread trong s5_horizon.py có thiên lệch không.
Trả lời tiếng Việt tối đa 500 từ: từng lỗi kèm file:dòng, tình huống làm sai kết quả, cách sửa; xếp theo mức nghiêm trọng. Không nêu chuyện phong cách.
