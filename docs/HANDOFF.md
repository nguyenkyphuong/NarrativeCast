# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)
## Mục tiêu
**ĐIỂM 10**, bằng **một hệ thống dự đoán hướng thảo luận của một chủ đề**. Trình bày theo hệ thống trước; "ngữ nghĩa có giúp không" chỉ là ablation.
## Giai đoạn vừa xong
- **S10, chấm chính thức origin 30/11 (28/12/2026)**: `reports/registered/chinh_thuc_2026-11-30.md`. Kém hơn lần sơ bộ. Đã thay số ở `report_facts.md` (G9–G14), hai bản báo cáo, slide, lời nói, QA, tài liệu học, README, demo; bỏ mọi câu "mức thảo luận bền hơn". `leakage-auditor` soát hai lượt: tính lại khớp mọi ô, không lỗi nghiêm trọng; các câu nói quá đã sửa.
- Báo cáo **mẫu IEEE theo AITI, 6 trang, hai ngôn ngữ cùng nội dung**: `report.tex` (Việt), `aiti.tex` (Anh, mặc định ẩn danh), `report_en.tex` (vỏ có tên). Sửa một bản thì sửa bản kia. Xem lại trang aiti-conf.org ngày 28/12: đúng mẫu, 6 trang, abstract 150–250 từ (bản Anh khoảng 205), nhúng đủ phông, dưới 10 MB, ẩn danh.
- Lệnh: `make quick` / `make reproduce`, `make nop`, `make package`. `gui_zalo/` (chỉ trên máy) là gói cho thành viên; `cau_hoi_van_dap.pdf` dựng bằng `pandoc reports/hoc/van_dap.md --pdf-engine=tectonic -V mainfont="Times New Roman" -V monofont=Menlo -M title="Câu hỏi vấn đáp" -V geometry:margin=2.2cm`.
## Giai đoạn tiếp theo
- **Việc có hẹn giờ: chấm chính thức sau 07:00 giờ VN ngày 04/01/2027 (origin 07/12) và 11/01/2027 (origin 14/12, sạch nhất; chạy cả ba origin để có bảng gộp)**. Hai đợt này không có lần sơ bộ. Số mới thì sửa theo thứ tự: `report_facts.md` mục G → `report.tex` và `aiti.tex` (Bảng mức thảo luận, đoạn "Để có bằng chứng sạch hơn", tóm tắt, kết luận) → slide 12, 14 và lời nói → QA câu 5, 12 → `reports/hoc/` (cả ghi chú trong pptx) → README → câu cuối `demo/template.html` → `07_analysis.md` §9, rồi `make report slides hoc nop demo`.
- **S9b, AITI 2027**: sau 11/01 thay số lần cuối. Hạn abstract 19/02/2027, toàn văn 26/02/2027; người dùng tự nộp qua CMT (Track 6 hợp nhất).
- Sau 11/01/2027: sửa `mps` và UInt32 trong tệp khóa.
## Con số chính
| h = 28, hệ thống so với | Test 2026, nhãn chính | Chính thức 30/11, bộ chính (sơ bộ) | Chính thức 30/11, bộ hai (sơ bộ) |
|---|---|---|---|
| Hướng: công thức trộn | **+11,5% (9,6 đến 13,0)** | **−0,3%** (+3,6%) | +2,8% (+3,3%) |
| Hướng: tỉ lệ nền | +16,3% (11,7 đến 21,0) | **−2,5%** (+1,1%) | **−5,8%** (−2,0%) |
| Mức thảo luận (biết tổng): giữ nguyên | +32,9% | +18,9% (+20,4%) | **+0,3%** (+0,5%) |
| Mức thảo luận: trộn | +14,7% | +10,6% (+11,7%) | **−0,4%** (−0,8%) |

- Trọng tài độc lập (S7): hướng −3,7% so với hằng số, **−6,6% (−14,0 đến 0,9) nếu chỉ chỉnh bằng quá khứ** (`s10_shift_past.md`); hơn trộn 1,4% (−2,7 đến 5,4); mức thảo luận hơn giữ nguyên 17,6%, hơn trộn 3,2% (không đạt).
- Top-5 của hệ thống đúng 3,6/5, **bằng** chép lại Top-5 của 28 ngày trước (h = 7 thì kém hơn chút).
- **Đã sửa ở S8**: các số theo bộ gán hai của S6b (lỗi tràn số). Dùng số mới trong `09_forecast.md`, không lấy lại từ bản cũ.
## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Đợt đăng ký trước đầu tiên không ủng hộ hệ thống rõ ràng**: hướng kém tỉ lệ nền ở cả hai bộ gán; mức thảo luận chỉ bộ chính thấy. Một đợt khoảng 40 narrative rất nhiễu (hai ngày cuối đổi dấu hai số; +2,8% của bộ hai thành −1,8% nếu đổi cách tính tỉ lệ mốc). Nếu gộp ba đợt vẫn vậy thì phải xem lại tiêu đề và câu mở kết luận.
2. **Trả lời trực tiếp cho đề còn yếu**: ý chưa nổi mà sắp nổi chỉ đúng 1 trong 5 (AP 0,245, quay về trung bình 0,216); Top-5 toàn kho ngang chép lại. Đã nói ngay đầu phần kết quả; đừng để lẫn hai bài toán này.
3. **Nguyên nhân hồi quy về trung bình là giả thuyết hợp lý nhất, chưa chứng minh**, và phép chia đôi dùng bản rút gọn chứ không phải cả hệ thống. Không viết "chứng minh".
4. **Phần hướng chưa có người nào kiểm nhãn**; người chấm duy nhất là tác giả, ở khâu khác. Hội đồng dễ hỏi.
5. Đối thủ *giữ nguyên* không qua hiệu chỉnh xác suất (`direction/model.py`, hàm `run`), nên +19,7% về hướng bị đẹp lên; báo cáo đã ghi. Số so với *trộn* không dính. Chạy lại chỉ từ dữ liệu đã xử lý, không từ dữ liệu thô; mới thử trên macOS.
6. `s9_check_numbers.py` chỉ kiểm số có mặt trong facts, không kiểm đúng ngữ cảnh: sửa câu có số thì phải tự đối chiếu bảng gốc.
7. Phạm vi: một nền tảng, khoảng 8% bài được gán, chưa dự báo narrative mới sinh.
## Trạng thái và lệnh
- **Báo cáo, slide**: `make report`, `make slides` (cần `tectonic`; `pdftoppm` để xem ảnh trang).
- **Demo**: `make demo` (HTML tự chứa, ~10 giây, không GPU/mạng). Ảnh: `reports/figures/s8_demo_*.png`. `demo/index.html` có trích bài nên **không commit**, không đăng lên mạng.
- **Chấm chính thức**, ví dụ ngày 04/01 (P = `.venv/bin/python`, M = `narrativecast.registered`); ngày 28/12 cả chuỗi mất khoảng 45 phút, không cần thuê GPU:
  1. Chép `data/registered` sang `data/interim/registered_truoc_<ngày>` (`cp -Rc`); `P -m $M.score check`; dựng lại một bảng cũ dưới tên tạm, phải trùng khớp
  2. `P scripts/s8_fetch.py 2027-01-04` rồi `P -m $M.collect candidates 2027-01-04`
  3. Song song: `P -m $M.collect more` (chủ đề, trọng số đã lưu, **không học lại**; 6.249 bài mất khoảng 30 phút) và `./scripts/s8_embed.sh push` rồi `./scripts/s8_chain.sh fast` (Kaggle)
  4. `P -m $M.score run 2027-01-04 chinh_thuc_2026-12-07 2026-12-07`; ngày 11/01: `run 2027-01-11 chinh_thuc_gop 2026-11-30 2026-12-07 2026-12-14`
  - Máy thuê chỉ khi Kaggle kẹt: `NC_SSH="ssh -p … root@…" ./scripts/s8_ssh.sh embed`, rồi `judge judge`, `judge second`, `judge phi4`.
- Phải giữ, nên chép ra ổ ngoài: `data/registered/` (nhất là `topic_out/model`, `topic_raw.parquet`), `data/interim/{s4,s5,s6,s6b,s7}`, `data/processed/direction`.
- **Không sửa** `src/narrativecast/{direction,forecast,narratives}/`, `config.py`, `configs/default.yaml`, `uv.lock`, `scripts/s6b_after.py` (khóa tag `s6b-lock`), các tệp luật và tệp đăng ký. Không `uv add`.
## Việc dở dang
- **Google Drive** (kết nối bằng tài khoản Hạ Vy, người dùng cho phép): thư mục lớp "Nhóm 3" (`1L_xQmGEpYupzccOWlrlUFRS-5Nd8IAk4`) và thư mục riêng "Nộp bài narrative cast" (`1pDNQA_fJQ6IUjXc8Q5vCP6Vp9JiZlnld`) đều có `bao_cao.pdf` và `bao_cao_tieng_anh.pdf` mẫu IEEE (26/12, commit 70f9de2). **Đó là bản số sơ bộ**; bản số chính thức (28/12) ở `gui_zalo/`, chờ người dùng đồng ý mới thay. Thư mục riêng có `ma_nguon.zip` **bản cũ** (người dùng tự tải 26/12 lúc 19:48): bản mới 9,2 MB vượt giới hạn kết nối, người dùng phải tự kéo từ `dist/ma_nguon.zip`. Thư mục còn riêng tư; bật chia sẻ phải được đồng ý.
- Slide: nhóm tự thiết kế lại; khi gửi về thì đối chiếu số với báo cáo.
- Bản nộp có mã số và email chỉ trên máy (`make nop`, `reports/nop/`), không commit. Email bốn bạn ngoài người dùng suy theo mẫu mã số sinh viên, cần xác nhận.
- Báo cáo không cần mục phân công (người dùng quyết). Bản AITI (S9b).
## Đang chờ từ công cụ ngoài
- Không.
WAITING_FOR_USER: no
## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung; đặt `OMP_NUM_THREADS=2`.
- GitHub **công khai**: `master` đẩy vào `main` bằng `git push` thường, chỉ khi người dùng bảo. **Không ghi đè lịch sử `main`**. Đã đẩy tới 390124d ngày 26/12/2026 (đủ S8, gồm luật và kết quả sơ bộ, trước lần chấm chính thức 28/12). **Các commit sau đó chưa đẩy.**
- Văn phong và ý người dùng: tự nhiên như sinh viên, gọn theo mẫu hội nghị, không thêm mục thừa; tài liệu cho nhóm làm PDF, không làm trang web.
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
