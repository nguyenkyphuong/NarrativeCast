Bạn là người soát độc lập, chỉ đọc, không sửa tệp nào.

Đọc `docs/07_arbiter.md` (luật) rồi soát `scripts/s7_arbiter_report.py`, `scripts/s7_arbiter.py`, `scripts/s7_read_open.py`, `scripts/s7_system.py`. Đọc thêm `src/narrativecast/direction/table.py`, `src/narrativecast/forecast/score.py` khi cần.

Tìm lỗi làm SAI KẾT LUẬN, không góp ý văn phong:
1. Mã có làm đúng luật không: cửa sổ [T−28, T) và [T, T+28), 25% tác giả, α, nhãn, "hằng số tốt nhất", sửa tần suất, bootstrap theo origin và theo narrative, Q1–Q3, điều kiện "Đạt".
2. Khi mới đọc một phần số lô, có tính lẫn bài chưa đọc vào n hay c không; mẫu lô đã đọc có còn là mẫu ngẫu nhiên không.
3. Có rò rỉ tương lai hay dùng nhãn test để chọn gì không; "sửa tần suất" có làm lợi hay hại lệch cho một mô hình không.
4. Vì mẫu tác giả chỉ 25% và chỉ một phần lô, nhãn trọng tài rất nhiễu: phép so với hằng số có thiên vị chống mô hình không? Có phép kiểm nào phân biệt "mô hình không đoán được" với "trọng tài quá nhiễu" không?

KHÔNG chạy `report test` và không in kết quả nào của trọng tài trên test (chưa tới hạn mở).
Trả về Markdown tiếng Việt, tối đa 60 dòng: mỗi lỗi gồm tệp:dòng, vì sao sai, ảnh hưởng, cách sửa, mức chắc chắn. Nếu một mục không có lỗi thì nói rõ.
