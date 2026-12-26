# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Mục tiêu
**ĐIỂM 10**, bằng **một hệ thống dự đoán hướng thảo luận của một chủ đề**. Trình bày theo hệ thống trước; "ngữ nghĩa có giúp không" chỉ là ablation.

## Giai đoạn vừa xong
- S7 — Phân tích và chốt kết quả (26/12/2026). Đọc **`docs/07_analysis.md`** (đủ để viết báo cáo và demo); luật phân xử: `07_arbiter.md`; bảng khai: `07_disclosure.md`.

## Giai đoạn tiếp theo
- **S8 — Demo** (Sonnet). Chỉ dùng dự báo đã lưu, không chạy lại mô hình.

## Con số chính (test 2026, h = 28; mô tả vì test đã bị xem)
| Chấm hướng bằng | Hơn hằng số / tỉ lệ nền | Hơn công thức trộn |
|---|---|---|
| Nhãn bộ gán chính (toàn test) | +16,3% (11,7 đến 21,0) | **+11,5% (9,6 đến 13,0)** |
| **Trọng tài độc lập** (Q2, Q3) | **−3,7% (−10,5 đến 3,4)** | +1,4% (−2,7 đến 5,4) |
| Bộ chính, mốc đo là người viết khác | −2,8% và −2,4% | +4,0% |

- Thị phần tương lai khi biết tổng tuần (Q4, trọng tài): hơn giữ nguyên 17,6%; hơn trộn 3,2% (KTC theo narrative −0,3 đến 7,2, không đạt); từ 3 người thì hơn trộn 11,1% nhưng ngang giữ nguyên.
- Số người (CRPS, nhãn chính): hơn trộn 7,8%, hơn giữ nguyên 12,1%. Ngữ nghĩa thêm 2,9% (nhãn chính), 0,8% KTC chứa 0 (trọng tài).

## Được nói gì
- **Mở đầu bằng điều này**: "dự báo mức thảo luận sắp tới hơn *giữ nguyên* 11–33% theo cả bốn cách chấm (mọi narrative, biết tổng của kỳ)", kèm giới hạn ngay dưới bảng đầu `07_analysis.md`.
- Được: "theo cách đếm của bộ gán chính, hệ thống hơn đối thủ mạnh 11,5%"; "trọng tài độc lập không xác nhận"; "nhãn tăng/giảm tính so với chính số đầu vào sẽ thổi phồng kết quả, đồ án phát hiện và đo được điều này".
- Không được: "đoán được hướng thảo luận" không kèm giới hạn; "thị phần tương lai đã được xác nhận" (chưa có phép kiểm sạch); "phát hiện sớm đợt tăng"; "ngữ nghĩa chắc chắn giúp".

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Kết quả chính không được đo độc lập xác nhận.** Hội đồng sẽ hỏi "vậy hệ thống có ích gì?". Trả lời thật: số người dự báo và thứ hạng tham khảo (tương quan với trọng tài 0,15 so với 0,01 của trộn), không phải lời "tăng/giảm". Kể nó như phát hiện phương pháp, đặt ngay phần kết quả, đừng giấu ở mục giới hạn.
2. **Trọng tài cũng nhiễu**: hai nửa tác giả của nó chỉ tương quan 0,05; đọc 308/854 lô; đổi người đọc bốn lần. Nói "không xác nhận", đừng nói "đã bác bỏ".
3. **Lời "tăng" không đáng tin**: theo trọng tài, ngưỡng 0,5 đúng rõ 11% (9 lần). Demo phải hiện xác suất và lời cảnh báo.
4. **Hồi quy về trung bình** là cách giải thích hợp lý, chưa phải chứng minh.
5. **Test không sạch**; bằng chứng sạch duy nhất là dự báo đăng ký trước. Chấm theo bộ chính sẽ vướng đúng điểm yếu 1, nên báo kèm.
6. Phạm vi: một nền tảng, chỉ 6–8% bài được gán, chưa dự báo narrative mới sinh; nhãn máy precision 0,76, giữ khoảng 49% cặp đúng. H1, H8 vẫn âm.

## Trạng thái và lệnh
- `make analysis` dựng lại mọi bảng S7 (vài phút, CPU). `make direction`: train và validation của S6b.
- Dự báo cho demo: `data/processed/direction/forecast_v2_test.parquet` (cột model, m, r, p0 giảm, p1 chưa rõ, p2 tăng, label; −1 là chưa chín). Ba case: `07_analysis.md` §5.
- **Không sửa** `src/narrativecast/{direction,forecast,narratives}/`, `config.py`, `configs/default.yaml`, `uv.lock`, `scripts/s6b_after.py` (khóa tag `s6b-lock`). **Không `uv add`**: S8 cần streamlit thì dùng môi trường riêng (`uv run --with streamlit`).
- Lô đọc của trọng tài: `data/interim/s7/arbiter_{val,test}`, danh sách khóa `frozen_test.json`, mã băm ở `reports/tables/s7_frozen_test.txt`. Không đọc thêm lô rồi chấm lại.
- Không commit, nên chép ra ổ ngoài: `data/interim/{s4,s5,s6,s6b,s7}`, `data/processed/direction`.

## Việc dở dang
- **Bài báo**: báo cáo mẫu ACL, và bản IEEE 6 trang tiếng Anh nộp AITI 2027 (abstract 19/02/2027, toàn văn 26/02/2027). Chi tiết ở `PLAN.md` S9.
- **Chấm dự báo đăng ký trước** (`reports/registered/2026-12-25_h28.json`, không sửa): chín 28/12/2026, 04/01, 11/01/2027; luật ở `2026-12-25_h28_scoring.md` (hướng) và `2026-12-26_level_scoring.md` (mức). Cần tải bài mới và chạy bộ gán trên GPU. Nên làm trước khi nộp.
- Nội dung các bài trích mới kiểm mã và tên, chưa đọc toàn văn (S9).

## Đang chờ từ công cụ ngoài
- Không.
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung; đặt `OMP_NUM_THREADS=2`.
- GitHub **công khai**: `master` đẩy vào `main` bằng `git push` thường, chỉ khi người dùng bảo. **Không ghi đè lịch sử `main`** (mốc của dự báo đăng ký trước). Đã đẩy tới 111684f sáng 26/12/2026 (gồm luật chấm mức).
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`. Hạn mức GPT và Antigravity mở lại khoảng 10:52 ngày 26/12.
