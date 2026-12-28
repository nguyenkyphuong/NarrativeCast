# NarrativeCast

Hệ thống theo dõi những nhận định được nhiều người lặp lại (narrative) trong cuộc tranh luận về dùng AI để lập trình trên Hacker News, rồi mỗi thứ Hai dự báo bao nhiêu người sẽ nhắc tới từng nhận định trong 7, 14 và 28 ngày tới. Đồ án môn Khai thác dữ liệu truyền thông xã hội, đề gốc ở [`DE_TAI.txt`](DE_TAI.txt).

![Demo: dự báo ngày 27/04/2026 đặt cạnh thực tế](reports/figures/s8_demo_thuc_te.png)

Báo cáo (mẫu IEEE): [tiếng Việt](reports/paper/report.pdf), [tiếng Anh](reports/paper/report_en.pdf). Slide: [`reports/slides/slides.pdf`](reports/slides/slides.pdf). Câu hỏi vấn đáp: [`reports/QA.md`](reports/QA.md).

## Kết quả, nói ngắn

Trên tập test 2026, khi biết tổng của kỳ, hệ thống chia mức thảo luận giữa các narrative tốt hơn cách giữ nguyên tháng trước theo cả bốn cách chấm, nhưng ở đợt dự báo công khai trước đầu tiên thì chỉ một trong hai bộ gán còn thấy vậy. Với danh sách Top-5, nó chỉ ngang việc chép lại. Với câu hỏi "tăng hay giảm", trên test nó hơn mọi đối thủ theo cách đếm của mình, nhưng khi mốc so sánh được đo độc lập thì lợi thế biến mất; báo cáo giải thích vì sao và đề nghị một phép kiểm rẻ cho loại nhãn này. Đặc trưng ngữ nghĩa cần để tìm ra narrative, còn khi dự báo chỉ thêm rất ít.

Ba đợt dự báo đã công khai trước nằm ở `reports/registered/`, chấm chính thức vào 28/12/2026, 04/01 và 11/01/2027. Đợt đầu đã chấm đủ 28 ngày ([bảng chính thức](reports/registered/chinh_thuc_2026-11-30.md), [bảng sơ bộ](reports/registered/so_bo_2026-11-30.md)): về mức thảo luận, hơn giữ nguyên 18,9% theo bộ gán chính và 0,3% theo bộ gán hai; về hướng, kém tỉ lệ nền 2,5% và 5,8%. Lúc công khai, 21 trong 28 ngày của đợt này đã có trong kho dữ liệu, dù mô hình không dùng.

## Chạy

Cần [uv](https://docs.astral.sh/uv/) và `make`; uv tự tải Python 3.12 và thư viện đúng phiên bản trong `uv.lock`.

```bash
make quick      # một lệnh: cài đặt, chạy test, vẽ lại hình, kiểm mọi con số, mở demo
make reproduce  # một lệnh: dựng lại các bảng phân tích S7 (trọng tài, chia đôi, mức thảo luận, lỗi) rồi so với bảng gốc, khoảng 5 phút
make report     # dựng PDF báo cáo (cần tectonic)
make help       # các lệnh khác, theo từng khâu
```

`make quick` chỉ cần gói mã nguồn của bài nộp. `make reproduce` cần thêm gói dữ liệu, giải nén đè vào cùng thư mục để có `data/`. Kho mã trên GitHub không kèm dữ liệu lẫn trang demo dựng sẵn, nên ở đó hai lệnh này chỉ chạy được khi đã có `data/`. Các lệnh đã thử trên macOS. Hai lệnh này dùng dự báo đã lưu nên không cần GPU; riêng việc học lại TabPFN (`direction/model.py`, `forecast/run.py`) đang ghi cứng thiết bị `mps`, tức cần máy Apple Silicon. Hai tệp đó nằm trong danh sách khóa của dự báo đăng ký trước nên chỉ sửa sau lần chấm cuối, 11/01/2027.

Làm lại từ dữ liệu thô thì chạy lần lượt `make data`, `embed`, `narratives`, `forecast`, `semantic`, `direction`. Khâu lọc, nhúng và xác nhận cần GPU và mất nhiều giờ. Kết quả huấn luyện trên GPU không trùng từng bit, trong khi kho narrative đã khóa bằng mã băm ở `configs/s4_lock.json`; kho dựng lại sẽ bị khóa này chặn ở phần test, muốn chạy tiếp phải tự khóa kho mới.

Mã chính ở `src/narrativecast/`, kiểm thử ở `tests/`, bảng số ở `reports/tables/`. Mọi quyết định kèm lý do nằm trong [`docs/DECISIONS.md`](docs/DECISIONS.md), danh sách giả thuyết và các lần xem tập test ở [`docs/07_disclosure.md`](docs/07_disclosure.md).

## Dữ liệu

Bài đăng lấy từ bộ dữ liệu Hacker News công khai trên Hugging Face (giấy phép ODC-BY). Tên tài khoản được băm trước khi lưu, và kho mã không kèm dữ liệu bài đăng.
