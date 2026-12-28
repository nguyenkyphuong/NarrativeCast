# Sửa theo ba bài chấm (26/12/2026)

Điểm: GPT-6.2 Astra 8,7; Gemini Neon 8,0; Claude Opus 5.5 8,0; cả ba ở mức suy luận cao. Bài chấm: `docs/external/s10_cham_*.md`. Prompt: `prompts/outbox/s10_cham_diem.md` (chỉ trên máy).

## Đã sửa

| Lỗi | Ai nêu | Sửa thế nào |
|---|---|---|
| "Hơn đối thủ mạnh nhất 11,5%" là sai, đó là đối thủ chính | GPT | Sửa ở §1 |
| Tóm tắt đặt hai đối thủ khác nhau cạnh nhau; "trọng tài" chưa định nghĩa | Opus | Tóm tắt có thêm +1,4% so với cùng đối thủ và nói rõ ai đo lại |
| Hai phép chấm Top-5 khác điều kiện, thiếu cách xử lý đồng hạng | GPT | Ghi rõ ở §7.1 |
| "Chỉ nhỉnh hơn" công thức quay về trung bình | Opus | "Không khác có ý nghĩa", kèm 0,020 (−0,052 đến 0,055) |
| Bảng 1 thiếu khoảng tin cậy | Gemini | Thêm cột hơn tỉ lệ nền kèm khoảng |
| ARI 0,80 thiếu tỉ lệ cùng gán 0,32 và ARI 0,42 | Gemini, Opus | Thêm ở §5 |
| Thiếu kết quả hướng của đợt đăng ký 30/11 | Opus | Thêm ở §7.4, cả số bất lợi −2,0% |
| Phân tích lỗi thiếu số của đối thủ và trọng tài | Gemini | Thêm 65%, 40%, 11% ở §7.6 |
| Hình 4 không nói trọng tài xếp "chưa rõ", ca báo động giả chỉ 0,48 | Opus | Sửa chú thích và lời văn |
| Chỉnh tần suất trọng tài mượn origin sau T | Gemini | Tính lại chỉ bằng quá khứ (`scripts/s10_shift_past.py`): −6,6%, báo cạnh −3,7% |
| "Mười bài đọc toàn văn" nhưng chỉ trích một phần | Gemini | Đổi thành tám bài đã trích, đúng với ghi chú đọc |
| Chia đôi tác giả vẫn dùng danh sách narrative từ mọi tác giả | Gemini | Ghi ở Hạn chế |
| Thiếu giải thích thước đo và nơi để tham số | Gemini | Thêm ở §6 |
| `package.sh` chỉ chạy trên macOS | Opus | Đổi `sed -i` sang `perl` |
| Câu hỏi vấn đáp mới | cả ba | Thêm câu 18–21 trong `reports/QA.md` |

## Chưa sửa được

| Việc | Vì sao | Khi nào |
|---|---|---|
| Lỗi tràn UInt32 trong `direction()`; `mps` ghi cứng trong `direction/model.py` và `forecast/run.py` | Các tệp đang khóa bằng mã băm cho dự báo đăng ký trước. Nơi chấm đợt đăng ký đã đổi sang số thực và có test, nên kết quả không dính lỗi | Sau lần chấm 11/01/2027: ép kiểu trong `direction()`, chọn `cuda`/`mps`/`cpu`, thêm test |
| Chưa có kỳ xác nhận hoàn toàn trong tương lai | Phải chờ thời gian. Đợt 30/11 đã chấm 28/12/2026: hai bộ gán không thống nhất về mức thảo luận, hướng kém tỉ lệ nền. Đợt 14/12 là đợt sạch nhất | 04/01, 11/01/2027 |
| Chưa có hai người chấm mù nhãn hướng | Cần người thật chấm | Nhóm quyết định |

## Không sửa

- "Zip thiếu `forecast_v2_test.parquet`" (Opus): chỉ bản gửi lên web bị bỏ thư mục `data/`; gói nộp thật có tệp này.
- "Bỏ horizon 3 ngày": đề chỉ gợi ý, §3 đã nêu lý do.
- "Báo cáo không ghi phân công thành viên" (Opus): chuẩn ACL không yêu cầu mục này, nên không đưa vào.

## Chấm lần hai (26/12/2026, bản đã sửa, phiên mới, không ký ức)

Điểm: GPT-6.2 8,9; Gemini Neon 8,5; Opus 5.5 8,25. Bài chấm: `docs/external/s10_cham_lan2_*.md`. Lần này Opus chạy bằng dòng lệnh, chỉ đọc tệp.

Lỗi mới, đã tự kiểm với mã và bảng gốc rồi sửa ngày 26/12/2026 khi chuyển báo cáo sang mẫu IEEE:
- Đối thủ "giữ nguyên" không qua khâu hiệu chỉnh xác suất (đã kiểm ở `direction/model.py`, hàm `run`): ghi rõ ở §6 và Bảng 2. Không ảnh hưởng số 11,5% so với trộn.
- Tóm tắt dùng −3,7%; nên dùng −6,6%, bản chỉ chỉnh bằng quá khứ (GPT, Gemini).
- "Chia khá tốt mức thảo luận" ở kết luận mạnh hơn bằng chứng (Opus).
- Bảng 3: hàng "người viết khác" dùng 47 tuần nhưng nằm dưới tiêu đề 12 thời điểm (GPT).
- Bảng 1: chưa giải thích đặc trưng xã hội; chưa ghi là bảng rút gọn (Opus, Gemini).
- Chưa nói số narrative: 130 ở phần chấm hướng (Opus).
- Phương trình (1) là quy ước đặt nhãn, vì một người có thể có mặt ở cả hai kỳ (GPT).

Cả bảy ý đều đúng. Riêng ý −3,7% / −6,6%: không thay hẳn mà báo cả hai trong tóm tắt, vì −3,7% là số theo luật khóa trước, còn −6,6% là phép kiểm thêm sau khi đã thấy kết quả; chỉ giữ một số thì thành chọn số sau khi xem.

`leakage-auditor` soát lại cùng ngày: `s10_shift_past.py` không rò rỉ, tính lại ra đúng −6,6% (−14,0 đến 0,9). Đã sửa thêm trong báo cáo: câu "mọi bảng dựng lại bằng một lệnh" (sai), nơi để tham số mô hình, κ của nhãn học, mô tả hồi quy Poisson, "mô hình ngôn ngữ đọc trực tiếp" (thật ra chọn trong 10 bài đầu của embedding), lợi thế theo tuổi narrative; bổ sung hai số bất lợi của bộ gán hai (hướng kém trộn 5,1%, mức thảo luận từ ba người kém giữ nguyên 5,3%).
