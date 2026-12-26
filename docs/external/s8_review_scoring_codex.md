**Các lỗi tìm thấy** — ví dụ dưới đây là dữ liệu giả định.

- **Nặng — [score.py:131](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:131).** Nhóm `n28 ≥ 3` được quy tổng lại sau khi lọc. Với `c=(8,2)`, dự báo `(5,5)`, nếu chỉ hàng đầu đủ ngưỡng thì mã chấm `8` so với `8`, mất toàn bộ sai số phân bổ. Quy tổng theo origin phải giữ dự báo `5` khi báo nhóm.
- **Nặng — [score.py:189](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:189).** Số ngày lấy từ đối số `end`, thiếu kiểm tra dữ liệu đã xử lý tới đó. Kho chỉ đủ 26 ngày vẫn có thể xuất bảng `28/28`. Dòng 191 cũng giữ bài cũ có `t ≥ end` nếu chọn `end` trước cuối kho khóa.
- **Vừa — [score.py:119](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:119).** Poisson và RPS của mô hình đủ dùng Parquet. Ví dụ `m=1,2344` được chấm dù JSON đăng ký `mean=1,234`. Xác suất hướng cũng đã làm tròn khi đăng ký.
- **Vừa — [score.py:137](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:137).** Chỉ xuất CRPS bộ chính. Ví dụ hàng có `c=2`, `c2=5` thiếu phép chấm với `5`.
- **Vừa — [score.py:126](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:126), [score.py:152](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/score.py:152).** Nếu tổng `c=0` nhưng có `n≥3`, mã bỏ cả RPS dù nhãn là “chưa rõ”. Nếu origin đầu thiếu mục RPS, bảng gộp bỏ luôn mục đó ở các origin sau.
- **Vừa — [assign.py:89](/Users/phuong/Projects/narrativecast/src/narrativecast/registered/assign.py:89).** Khi đối chứng dưới 95%, bản chỉ dùng 21 ngày khóa có cửa sổ bài mới rỗng. `odds` thành mảng một chiều, `argmax(axis=1)` lỗi, chặn chấm bộ hai.

**Đã kiểm và thấy đúng**

- SHA-256 Parquet khớp luật. Khóa từng mô hình duy nhất, khớp JSON và tập narrative còn sống. Thứ tự hàng khớp sau sắp xếp. Phép nối panel khóa đủ nhãn hai.
- Bài mới cắt đúng `[T,min(end,T+28 ngày))`. Mỗi tác giả đếm một lần mỗi narrative/origin. Nhãn hai dùng `n2,c2`, ép số thực trước phép trừ tránh tràn UInt.
- RPS dùng cùng hàng đủ ngưỡng, mức cải thiện lấy tổng lỗi đối thủ làm mẫu số. `run_more` nạp trọng số đã lưu, chỉ chấm ID mới.

Không tính điểm ba origin đăng ký.