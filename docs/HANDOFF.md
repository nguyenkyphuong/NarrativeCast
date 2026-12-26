# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Mục tiêu
**ĐIỂM 10**, bằng **một hệ thống dự đoán hướng thảo luận của một chủ đề**. Trình bày theo hệ thống trước; "ngữ nghĩa có giúp không" chỉ là ablation.

## Giai đoạn vừa xong
- S9 — Báo cáo mẫu ACL 6 trang, không phụ lục (bản dài 11 trang ở commit 390124d) (`reports/paper/report.{tex,pdf}`), slide 15 trang (`reports/slides/slides.{tex,pdf}`, lời nói `loi_noi.md`), `reports/QA.md` 21 câu (26/12/2026). Đã sửa theo ba bài chấm của GPT, Gemini, Opus; việc còn treo ở `docs/10_sua_theo_cham.md` (sau 11/01/2027 sửa `mps` và UInt32 trong tệp khóa). Mọi số lấy từ `docs/report_facts.md`; `scripts/s9_check_numbers.py` kiểm. Đã qua hai vòng phản biện Codex và một vòng `leakage-auditor`, các lỗi nêu ra đã sửa.

## Giai đoạn tiếp theo
- **Đồ án môn học đã chốt để nộp ngày 26/12/2026 với số sơ bộ** (người dùng quyết). Bản nộp: `reports/nop/`. Chấm chính thức là việc sau khi nộp, không phải điều kiện để nộp; bản đã nộp không sửa ngược theo số mới, số mới dùng cho bản AITI.
- **Việc có hẹn giờ, session nào tới ngày thì làm**: chấm chính thức **sau 07:00 giờ VN ngày 28/12/2026 (origin 30/11), 04/01/2027 (07/12), 11/01/2027 (14/12, sạch nhất)**. Lệnh ở dưới. Báo cả lần sơ bộ lẫn chính thức, cả hai bộ gán. Có số mới thì sửa theo thứ tự: `report_facts.md` mục G → `report.tex` (Bảng mức thảo luận, mục "Dự báo đăng ký trước: kết quả sơ bộ", kết luận) → slide 12 và 14, `loi_noi.md` trang 12 và 14 → QA câu 12 → README → demo, rồi `make report slides`.
- **S9b — bản AITI 2027** (IEEE 6 trang, tiếng Anh, ẩn danh), viết sau 11/01/2027. Hình tiếng Anh đã có: `reports/paper/figures/{rulers,volume}_en.pdf`. Hạn abstract 19/02/2027, toàn văn 26/02/2027. Chi tiết `PLAN.md` S9.
- **S10 — kiểm toán cuối**: lệnh gộp chạy lại từ đầu (chưa có), clone sạch, checklist.

## Con số chính
| h = 28, hệ thống so với | Test 2026, nhãn chính | Sơ bộ 30/11, bộ chính | Sơ bộ 30/11, bộ hai |
|---|---|---|---|
| Hướng: công thức trộn | **+11,5% (9,6 đến 13,0)** | +3,6% | +3,3% |
| Hướng: tỉ lệ nền | +16,3% (11,7 đến 21,0) | +1,1% | −2,0% |
| Mức thảo luận (biết tổng): giữ nguyên | xem `07_analysis.md` | +20,4% | **+0,5%** |
| Mức thảo luận: trộn | xem `07_analysis.md` | +11,7% | **−0,8%** |

- Trọng tài độc lập (S7): hướng −3,7% so với hằng số (không xác nhận); mức thảo luận hơn giữ nguyên 17,6%, hơn trộn 3,2% (không đạt).
- Top-5 của hệ thống đúng 3,6/5, **bằng** chép lại Top-5 của 28 ngày trước (h = 7 thì kém hơn chút).
- **Đã sửa ở S8**: các số theo bộ gán hai của S6b (lỗi tràn số). Dùng số mới trong `09_forecast.md`, không lấy lại từ bản cũ.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Số đăng ký trước chỉ là sơ bộ và hai bộ gán không khớp** (+20,4% và +0,5% so với giữ nguyên). Nếu số chính thức cũng gần 0 theo bộ hai thì câu "mức thảo luận bền hơn" ở tóm tắt và kết luận phải viết nhẹ lại.
2. **Trả lời trực tiếp cho đề còn yếu**: ý chưa nổi mà sắp nổi chỉ đúng 1 trong 5 (AP 0,245, quay về trung bình 0,216); Top-5 toàn kho ngang chép lại. Đã nói ngay đầu phần kết quả; đừng để lẫn hai bài toán này.
3. **Nguyên nhân hồi quy về trung bình là giả thuyết hợp lý nhất, chưa chứng minh**, và phép chia đôi dùng bản rút gọn chứ không phải cả hệ thống. Không viết "chứng minh".
4. **Phần hướng chưa có người nào kiểm nhãn**; người chấm duy nhất là tác giả, ở khâu khác. Hội đồng dễ hỏi.
5. Chưa có một lệnh chạy lại từ đầu; `make check` không soát `scripts/` (còn khoảng 500 lỗi độ dài dòng ở script cũ).
6. `s9_check_numbers.py` chỉ kiểm số có mặt trong facts, không kiểm đúng ngữ cảnh: sửa câu có số thì phải tự đối chiếu bảng gốc.
7. Phạm vi: một nền tảng, khoảng 8% bài được gán, chưa dự báo narrative mới sinh.

## Trạng thái và lệnh
- **Báo cáo, slide**: `make report`, `make slides` (cần `tectonic`; `pdftoppm` để xem ảnh trang).
- **Demo**: `make demo` (HTML tự chứa, ~10 giây, không GPU/mạng). Ảnh: `reports/figures/s8_demo_*.png`. `demo/index.html` có trích bài nên **không commit**, không đăng lên mạng.
- **Chấm chính thức**, ví dụ ngày 28/12 (P = `.venv/bin/python`, M = `narrativecast.registered`):
  1. `P scripts/s8_fetch.py 2026-12-28` rồi `P -m $M.collect candidates 2026-12-28`
  2. `P -m $M.collect more` (chấm chủ đề bằng trọng số đã lưu, tại máy; **không học lại**; đã thử 300 bài, khớp GPU, 77 giây, nên 2 ngày bài mất khoảng 30 phút, 7 ngày khoảng 1,5–2 giờ: chạy nền)
  3. `./scripts/s8_chain.sh assign` khi đã `s8_embed.sh push` (Kaggle), hoặc máy thuê: `NC_SSH="ssh -p … root@…" ./scripts/s8_ssh.sh embed`, rồi `judge judge`, `judge second`, `judge phi4`
  4. `P -m $M.score check` rồi `P -m $M.score run 2026-12-28 chinh_thuc_2026-11-30 2026-11-30`
  - Ngày 04/01 và 11/01: đổi ngày và origin; ngày 11/01 chạy cả ba origin để có bảng gộp. Sau đó sửa câu "Chấm sơ bộ về mức thảo luận" ở cuối `demo/template.html` theo số mới, `make demo`, `pytest tests/test_demo.py`.
- Phải giữ, nên chép ra ổ ngoài: `data/registered/` (nhất là `topic_out/model`, `topic_raw.parquet`), `data/interim/{s4,s5,s6,s6b,s7}`, `data/processed/direction`.
- **Không sửa** `src/narrativecast/{direction,forecast,narratives}/`, `config.py`, `configs/default.yaml`, `uv.lock`, `scripts/s6b_after.py` (khóa tag `s6b-lock`), các tệp luật và tệp đăng ký. Không `uv add`.

## Việc dở dang
- Khối tác giả của `report.tex` và trang đầu `slides.tex` đã điền tên năm thành viên, không có mã số và email vì repo công khai. Bản nộp có đủ: `make nop` tạo `reports/nop/*.pdf` từ `report_nop.tex`, `slides_nop.tex`; các tệp này chỉ có trên máy, không commit. Email bốn bạn ngoài người dùng suy theo mẫu mã số sinh viên, cần xác nhận.
- Bản AITI (S9b).

## Đang chờ từ công cụ ngoài
- Không.
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung; đặt `OMP_NUM_THREADS=2`.
- GitHub **công khai**: `master` đẩy vào `main` bằng `git push` thường, chỉ khi người dùng bảo. **Không ghi đè lịch sử `main`**. Đã đẩy tới 390124d ngày 26/12/2026 (đủ S8, gồm luật và kết quả sơ bộ, trước lần chấm chính thức 28/12).
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
