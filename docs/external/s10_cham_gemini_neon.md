*(Phạm vi kiểm tra: đã đọc trọn báo cáo, mã nguồn lõi, bộ test và bảng kết quả; chưa chạy lệnh thực thi `pytest`/`make` và không kiểm dữ liệu nặng vì thiếu theo đề.)*

**ĐIỂM TỔNG: 8,0/10**

**1. Đáp ứng đề bài (2 điểm): 1,5** — Hệ thống đi đủ chu trình của [DE_TAI.txt](DE_TAI.txt) (lọc, nhúng, kho narrative, theo dõi thời gian, đặc trưng ngữ nghĩa/thời gian, dự báo xác suất/Top-5/horizon 7–14–28 ngày, kèm [build.py](demo/build.py)). Trừ điểm vì hai đích cốt lõi (Top-5 mới nổi và hướng tăng/giảm) không vượt đối thủ đơn giản; đích "mức thảo luận" đưa lên thay lại giả định biết trước tổng tương lai $C$ ([report.tex](reports/paper/report.tex), Mục 3), và kho mới gán ~8% bài, vẫn còn mệnh đề gần trùng ([so_bo_2026-11-30.md](reports/registered/so_bo_2026-11-30.md)).

**2. Phương pháp và tính mới (2 điểm): 1,7** — Thiết kế kho bền vững tất định theo mật độ tác giả, có chống trôi và nhập hai chiều ([store.py](src/narrativecast/narratives/store.py)), kết hợp hai tầng xác nhận log-odds ([registry.py](src/narrativecast/narratives/registry.py)) và mô hình phân phối nhị thức âm gọn gàng ([model.py](src/narrativecast/direction/model.py)). Điểm sáng hiếm có là phát hiện và kiểm chứng bẫy hồi quy về trung bình trong nhãn "so với hiện tại" bằng chia đôi tác giả ([s7_halves.py](scripts/s7_halves.py)). Trừ điểm vì độ ổn định hai seed thấp (ARI toàn phần 0,42; cùng gán 32%) và tầng ngữ nghĩa chưa cải thiện dự báo ngoài họ Qwen.

**3. Đánh giá thực nghiệm, chống rò rỉ, trung thực (2,5 điểm): 2,0** — Tư duy chống rò rỉ rất chặt: loại trường thu thập sau, lọc chủ đề theo 7 kỳ quá khứ ([topic.py](src/narrativecast/data/topic.py)), huấn luyện cuốn chiếu $T'+h\le T$, đối thủ mạnh, bootstrap khối tuần và công khai kết quả âm trong [07_disclosure.md](docs/07_disclosure.md). Trừ điểm vì: (i) tập test 2026 bị mở quá nhiều lần, biến kết quả thành mô tả và đẩy "mức thảo luận" lên sau khi hướng trượt; (ii) trọng tài mới đọc 308/854 lô, đổi mô hình 4 lần, chỉ một tác giả chấm mẫu người ([s4_human.md](reports/tables/s4_human.md)); (iii) báo cáo lược bỏ vài số bất lợi so với bảng gốc.

**4. Mã nguồn, kiểm thử, khả năng chạy lại (1,5 điểm): 1,2** — Cấu trúc gói sạch, khóa phiên bản bằng `uv.lock`, [Makefile](Makefile) mạch lạc, bộ test chống rò rỉ có chiều sâu ([test_data.py](tests/test_data.py), [test_narratives.py](tests/test_narratives.py), [test_forecast.py](tests/test_forecast.py), [test_direction.py](tests/test_direction.py)) và có script soát số tự động ([s9_check_numbers.py](scripts/s9_check_numbers.py)). Trừ điểm vì lỗi tràn `UInt32` chưa vá trong hàm lõi, mã TabPFN gắn cứng `device="mps"`, và chưa kiểm chứng thực thi thực tế.

**5. Báo cáo: rõ ràng, đúng chuẩn ACL, văn phong (2 điểm): 1,6** — Bản [report.pdf](reports/paper/report.pdf) đúng chuẩn ACL (6 trang hai cột, đủ Limitations, Ethical Considerations, Acknowledgments khai dùng AI), văn phong tiếng Việt sắc sảo, trình bày sạch. Trừ điểm vì lược nhiều chi tiết tái lập (công thức RPS/CRPS/deviance, siêu tham số, cấu hình 5 mô hình, KTC ở Bảng 1) và vài chỗ trình bày chưa thật cân bằng.

### LỖI PHẢI SỬA
1. **Lược bỏ ngữ cảnh bất lợi trong báo cáo** ([report.tex](reports/paper/report.tex), Mục 5 & 7.6): báo ARI hai seed `0,80` mà bỏ tỉ lệ cùng gán `0,32` và ARI toàn phần `0,42` dù [s4_accept2.md](reports/tables/s4_accept2.md) (dòng 26–28) bắt buộc báo kèm; nêu đúng 78%/53% ở ngưỡng 0,5 nhưng bỏ đối thủ `trộn + đặc trưng` (78%/65%) và trọng tài (40%/11%, [s7_system.md](reports/tables/s7_system.md)). **Cách sửa:** bổ sung đủ các con số đối chứng ngay trong thân bài.
2. **Lỗi tràn số nguyên không dấu chưa vá tận gốc**: [model.py](src/narrativecast/direction/model.py) (dòng 139) tính `c - 1` không ép kiểu, [s6b_after.py](scripts/s6b_after.py) (dòng 72–75) vẫn truyền `UInt32` và chỉ vá vòng ở [s8_second_fixed.py](scripts/s8_second_fixed.py). **Cách sửa:** ép `np.asarray(..., dtype=float)` ngay trong `direction()` và thêm test `uint32` với `c=0`.
3. **Gắn cứng phần cứng Apple Silicon**: [model.py](src/narrativecast/direction/model.py) (dòng 173) và [run.py](src/narrativecast/forecast/run.py) (dòng 155) cố định `device="mps"`, gây lỗi trên Linux/CUDA/CPU. **Cách sửa:** dùng hàm chọn thiết bị tự động (`cuda`/`mps`/`cpu`).
4. **Phép chỉnh tần suất trọng tài dùng leave-one-origin-out trên test**: `shift()` trong [s7_arbiter_report.py](scripts/s7_arbiter_report.py) (dòng 36–43) dùng các origin tương lai của tập test. **Cách sửa:** chỉ dùng các origin trước $T$ (hoặc học hệ số trên validation).
5. **Thiếu định nghĩa kỹ thuật và khẳng định chưa đủ trích dẫn**: Mục 3–6 bỏ công thức thước đo và tham số kho; Mục 2 khẳng định "trong mười bài đọc toàn văn..." nhưng chỉ trích 6 bài. **Cách sửa:** thêm bảng tham số/công thức tóm tắt và liệt kê rõ đủ nguồn.
6. **Phép chia đôi tác giả chưa cô lập hoàn toàn kho**: [s7_halves.py](scripts/s7_halves.py) (dòng 40) giữ nguyên `alive` từ mọi tác giả. **Cách sửa:** ghi rõ giới hạn này trong báo cáo hoặc lọc `alive` theo nửa A.

### ĐIỂM MẠNH NHẤT
1. **Phát hiện phương pháp luận xác đáng**: chứng minh thực nghiệm cái bẫy sai số chung trong nhãn "tăng/giảm so với hiện tại" và đề xuất phép kiểm chia đôi tác giả rẻ, dễ áp dụng ([report.tex](reports/paper/report.tex), Mục 7.3).
2. **Kỷ luật chống rò rỉ và minh bạch hiếm có**: khóa SHA-256 theo giai đoạn, test xóa/xáo tương lai từ dữ liệu tới dự báo, khai báo đầy đủ lần mở test ở [07_disclosure.md](docs/07_disclosure.md).
3. **Kiểm soát số liệu tự động**: toàn bộ số liệu đối chiếu khớp tuyệt đối với bảng gốc nhờ [report_facts.md](docs/report_facts.md) và [s9_check_numbers.py](scripts/s9_check_numbers.py).

### CON SỐ ĐÃ ĐỐI CHIẾU
1. `15.844.178` và `432.030` bài — Mục 4 ↔ [s2_data_quality.md](reports/tables/s2_data_quality.md) — **Khớp**.
2. `45,2%` bài tuần từ 1 thread — Mục 3 ↔ [s2_data_quality.md](reports/tables/s2_data_quality.md) — **Khớp**.
3. Đúng mệnh đề validation `0,800` (0,746–0,873) — Mục 5 ↔ [s4_validation.md](reports/tables/s4_validation.md) — **Khớp**.
4. ARI hai tuần `0,99`, hai seed `0,80` — Mục 5 ↔ [s4_accept2.md](reports/tables/s4_accept2.md) — **Khớp** (nhưng thiếu `0,32` và `0,42`).
5. Top-5 28 ngày `3,60/5` — Mục 7.1 ↔ [s9_top5.md](reports/tables/s9_top5.md) — **Khớp**.
6. AP Bảng 1 (`0,245`; `0,238`; `0,236`; `0,216`; `0,112`) — Bảng 1 ↔ [s6_test.md](reports/tables/s6_test.md) — **Khớp**.
7. Hướng 28 ngày vs Trộn `+11,5%` (9,6; 13,0) và CRPS vs Giữ nguyên `+12,1%` (8,1; 16,5) — Bảng 2 ↔ [s6b_v2_test.md](reports/tables/s6b_v2_test.md) — **Khớp**.
8. Trọng tài hướng `−11,3%` (gốc), `−3,7%` (−10,5; 3,4), cùng 379 hàng bộ chính `+17,5%` — Mục 7.3 ↔ [s7_arbiter_test.md](reports/tables/s7_arbiter_test.md) — **Khớp**.
9. Chia đôi tác giả hướng `+10,7%` → `−2,4%`; hơn trộn `4,0%` — Mục 7.3 ↔ [s7_halves_test.md](reports/tables/s7_halves_test.md) — **Khớp**.
10. Mức thảo luận trọng tài `+17,6%` (14,6; 20,4) vs giữ nguyên, `+3,2%` (2,3; 4,0) vs trộn, nhóm $n\ge3$ `−0,1%` — Bảng 3 & Mục 7.4 ↔ [s7_arbiter_test.md](reports/tables/s7_arbiter_test.md) — **Khớp**.
11. Sơ bộ 30/11: bộ chính `+20,4%`/`+11,7%`, bộ hai `+0,5%`/`−0,8%` — Bảng 3 ↔ [so_bo_2026-11-30.md](reports/registered/so_bo_2026-11-30.md) — **Khớp**.
12. S@1 cùng mệnh đề: BM25 `0,203`, embedding `0,373`, LLM `0,623` — Mục 7.5 ↔ [s7_ladder.md](reports/tables/s7_ladder.md) — **Khớp**.

### BA CÂU HỎI SẼ HỎI KHI VẤN ĐÁP
1. Nếu triển khai thực tế không biết tổng $C$ của 28 ngày tới và người dùng quan tâm nhóm narrative đủ lớn ($n\ge3$, nơi trọng tài cho −0,1% so với giữ nguyên), hệ thống thực sự mang lại giá trị quyết định gì vượt qua công thức trộn đơn giản?
2. Trong [model.py](src/narrativecast/direction/model.py), vì sao sai số đo $\varepsilon$ trong $n$ vẫn vượt qua được cả vùng "chưa rõ" ($\alpha=0,2$) lẫn đối thủ `trộn` vốn cũng học hồi quy về trung bình?
3. Lời cảm ơn ghi Claude Code viết mã, chạy thí nghiệm và biên tập văn bản; từng thành viên trong 5 người đã tự thiết kế, kiểm chứng và chịu trách nhiệm cụ thể cho khâu nào trong đồ án?
