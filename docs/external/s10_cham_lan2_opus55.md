**ĐIỂM TỔNG: 8,25/10**

**1. Đáp ứng đề bài (2 điểm): 1,75.** Bài làm đủ chuỗi khâu đề yêu cầu: lọc, embedding, tìm narrative, theo dõi theo tuần, đặc trưng, dự báo xác suất, horizon 7/14/28 ngày, Top-5 và demo. Horizon 3 ngày bị bỏ, có giải thích (report.tex:50). Trừ điểm vì hệ thống chỉ dự báo narrative đã có trong kho, không dự báo được ý chưa ai nói tới. Nhóm có tự nhận điều này trong phần Hạn chế.

**2. Phương pháp và tính mới (2 điểm): 1,5.** Kho narrative bền có sinh, nhập, ngủ, kèm khâu xác nhận bằng hai LLM, là cách làm hợp lý. Đóng góp đáng giá nhất là phép chia đôi tác giả để đo phần lợi giả của nhãn "so với hiện tại" (§7.3). Hồi quy về trung bình thì vốn đã được biết, nên tính mới chỉ ở chỗ áp dụng. Giả thuyết cốt lõi của đề, rằng ngữ nghĩa giúp dự báo, không đạt: H1 −0,002 (s6_test.md:9-10).

**3. Đánh giá thực nghiệm, chống rò rỉ, trung thực (2,5 điểm): 2,25.** Có học cuốn chiếu, khóa mã trước test, đăng ký trước và một tệp khai mọi lần mở test (docs/07_disclosure.md). Mức trung thực hiếm thấy ở bài sinh viên. Trừ điểm vì:
- Test 2026 đã bị mở nhiều lần.
- Trọng tài đổi người đọc bốn lần, hai lần sau khi đã thấy validation (07_disclosure.md:41).
- Kết quả "mức thảo luận" được đưa lên đầu bài sau khi kết quả về hướng trượt, mà vẫn yếu (xem lỗi 2).

**4. Mã nguồn, kiểm thử, khả năng chạy lại (1,5 điểm): 1,25.** Test chống rò rỉ tốt:
- Kho phải giống từng bit khi xóa hoặc xáo bài tương lai (tests/test_narratives.py:87-94).
- Nhãn chưa chín bị làm sai lệch thì dự báo không được đổi, và test còn kiểm rằng phép làm sai lệch có tác dụng thật (tests/test_direction.py:34-45).
- Có khóa trước test (:102) và lệnh `make reproduce`.

Trừ điểm vì TabPFN gắn cứng `device="mps"` (direction/model.py:184), nên bản 2, bản chính, chỉ chạy trên máy Apple; hai test liên quan tự bỏ qua trên máy khác (test_direction.py:127,145). Trọng số bộ lọc chủ đề không được lưu (07_disclosure.md:64). Có hơn 100 script nằm ngoài vùng test, và đã từng lọt lỗi tràn UInt32. *Tôi chỉ đọc, không chạy test.*

**5. Báo cáo: rõ ràng, đúng chuẩn ACL, văn phong (2 điểm): 1,5.** Đúng mẫu ACL, 5 trang, có Hạn chế và Đạo đức, số liệu nhất quán. Nhưng bài rất đặc, quá nhiều "thước đo" và đối thủ để theo dõi, và còn thiếu định nghĩa (lỗi 4).

---

**LỖI PHẢI SỬA**

1. **Đối thủ "Giữ nguyên" không qua khâu hiệu chỉnh** (đã kiểm). Trong `run()`, `extra.get("giữ nguyên")` trả về `None` nên xác suất của nó là `raw`, không qua đầu logistic/TabPFN (model.py:227-244). Vì vậy mức +19,7% so với giữ nguyên (Bảng 2) bị thổi phồng một phần, mà §6 không nói ra. Sửa: cho đối thủ này cùng khâu hiệu chỉnh, hoặc ghi rõ trong bài.
2. **Kết luận về mức thảo luận mạnh hơn bằng chứng.** Tiêu đề và Kết luận nói "chia khá tốt". Thực tế: so với trộn, khoảng tin cậy của trọng tài theo narrative chứa 0 (−0,3 đến 7,2); với n≥3, trọng tài cho −0,1% so với giữ nguyên (s7_arbiter_test.md:149,151); đợt đăng ký trước chấm theo bộ hai chỉ +0,5/−0,8 (so_bo_2026-11-30.md:13). Sửa: hạ giọng tiêu đề và kết luận, báo kết quả chính thức sau ngày 28/12.
3. **Thước của trọng tài gần như toàn nhiễu.** Độ tương quan giữa hai nửa tác giả của trọng tài chỉ 0,05, κ 0,03 (s7_arbiter_test.md:23). Phép chấm này khó phân biệt "hệ thống không có kỹ năng" với "thước quá nhiễu". Đối thủ hằng số còn dùng tần suất nhãn của chính tập chấm. Tóm tắt trình bày "−3,7%" như bằng chứng sạch. Sửa: đặt phép chia đôi tác giả làm bằng chứng chính và nói rõ sức phát hiện của phép chấm.
4. **Thuật ngữ chưa định nghĩa.** "Logistic, thêm xã hội" (Bảng 1) nhưng §5 chỉ nêu đặc trưng thời gian và ngữ nghĩa (report.tex:101). "Quay về trung bình" (Bảng 1) và "Trộn" (Bảng 2) có phải một không? "Hằng số" (Hình 3, +16,1) khác "tỉ lệ nền" (Bảng 2, +16,3) chỉ được giải thích lướt qua.
5. **Thiếu số liệu mô tả cơ bản.** Bài không nói kho có bao nhiêu narrative (s6b_robust.md:3 ghi 130 ở test) và không có bảng ví dụ narrative cùng phân bố số người.
6. **Trích dẫn chưa hợp lý.** Câu "thống kê học đã biết từ lâu" lại dẫn một bài 2026 (Fontanari). Nên dẫn thêm tài liệu kinh điển về hồi quy về trung bình.

---

**ĐIỂM MẠNH NHẤT**
- Tự bác kết quả chính của mình bằng phép chia đôi tác giả: cùng dự báo, mốc đổi từ A sang B thì kết quả đi từ +10,7% xuống −2,4% (s7_halves_test.md:8,10).
- Hồ sơ khai báo, khóa và đăng ký trước rất đầy đủ, kể cả lỗi mã và các commit cách nhau dưới một phút.
- Test chống rò rỉ có kiểm cả việc phép làm sai lệch có tác dụng thật.

---

**CON SỐ ĐÃ ĐỐI CHIẾU** (tất cả đều khớp)

| Số | Vị trí trong báo cáo | Bảng gốc |
|---|---|---|
| 11,5 (9,6; 13,0); 16,3; 19,7; 5,5; 2,9; 5,2; 2,4 | Bảng 2 | s6b_v2_test.md:10,22,32-37 |
| CRPS 12,1 (8,1; 16,5); 7,8 | Bảng 2 | s6b_v2_test.md:39-40 |
| Validation +8,2 (5,8; 10,2) | §7.2 | s6b_v2_val.md:34 |
| Bỏ 5 narrative lợi nhất còn +10,1 | §7.2 | s6b_robust.md:8 |
| Khoảng 80% chứa 93% số đếm | §7.2 | s6b_calibration_test.md:7 |
| −3,7; +1,4; −11,3; +17,5; 0,15; 0,05 | §7.3 | s7_arbiter_test.md |
| −6,6 (−14,0; 0,9) | §7.3 | s10_shift_past.md:19 |
| +10,7 / −2,4 / +4,0 | §7.3 | s7_halves_test.md |
| 32,9; 14,7; 17,6; 3,2; 11,3; 5,8; 28,4; 8,1 | Bảng 3 | s7_arbiter_test.md, s7_halves_test.md |
| 20,4; 11,7; 0,5; −0,8; 3,6; 3,3; 1,1; −2,0 | §7.4 | so_bo_2026-11-30.md |
| Toàn bộ AP; chênh 0,020; 75/2017 | Bảng 1, §7.1 | s6_test.md |
| 3,60 | §7.1 | s9_top5.md |
| ΔAP −0,002 | §7.5 | s6_test.md |
| 78%/122, 53%/45, 65%/31, 40%/20, 11%/9; +21,8; 7,4 | §7.6 | s7_system.md |
| Ba ca trong Hình 4 | Hình 4 | s7_system.md |
| 0,800; 0,865; 432.030 | §4, §5 | s4_validation.md, s2_topic_filter.md, s2_data_quality.md |

Chưa kiểm: ARI 0,99/0,80/0,42; tỉ lệ 8%; 45,2%; 0,203/0,373/0,623 (mới thấy qua docs/report_facts.md, chưa mở bảng gốc s7_ladder.md).

---

**BA CÂU HỎI SẼ HỎI KHI VẤN ĐÁP**
1. Trong +19,7% so với giữ nguyên, bao nhiêu phần là nhờ khâu hiệu chỉnh mà đối thủ này không được dùng?
2. Độ tin cậy chia đôi của trọng tài chỉ 0,05. Mức kỹ năng tối đa mà thước này còn phát hiện được là bao nhiêu, và sao vẫn dùng nó cho kết luận ở tóm tắt?
3. Đề nhấn mạnh "temporal semantic representations". Nếu bỏ hẳn embedding ở khâu dự báo thì hệ thống mất gì, và "đặc trưng xã hội" trong Bảng 1 cụ thể là gì?