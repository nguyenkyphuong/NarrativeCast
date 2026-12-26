# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Mục tiêu
**ĐIỂM 10**, bằng **một hệ thống dự đoán hướng thảo luận của một chủ đề**. Trình bày theo hệ thống trước; "ngữ nghĩa có giúp không" chỉ là ablation.

## Giai đoạn vừa xong
- S8 — Demo và chấm sơ bộ dự báo đăng ký trước (26/12/2026). Kết quả: `docs/07_analysis.md` §9; bảng: `reports/registered/so_bo_2026-11-30.md`; khai: `07_disclosure.md` (hai mục S8).

## Giai đoạn tiếp theo
- **S9 — Báo cáo, slide, vấn đáp** (Sonnet). Viết từ `docs/07_analysis.md`; không cần GPU.
- **Việc có hẹn giờ, session nào tới ngày thì làm**: chấm chính thức **sau 07:00 giờ VN ngày 28/12/2026 (origin 30/11), 04/01/2027 (07/12), 11/01/2027 (14/12, sạch nhất)**. Lệnh ở dưới. Báo cả lần sơ bộ lẫn chính thức, cả hai bộ gán.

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
1. **Bộ gán hai không xác nhận mức thảo luận ở lần chấm sơ bộ** (+0,5% và −0,8%), trong khi bộ chính cho +20,4% và +11,7%. Đây là phần đang được đưa lên đầu bài. Gợi ý: báo hai số cạnh nhau; giải thích bộ hai nhiễu hơn (precision 0,62 so với 0,76) như một khả năng, không như kết luận.
2. **Hướng không được đo độc lập nào xác nhận** (trọng tài, bộ hai). Kể như phát hiện phương pháp ở phần kết quả, đừng giấu ở giới hạn.
3. **Chỉ một origin chấm sơ bộ**, 21/26 ngày đã có trong kho lúc đăng ký. Không gọi là chứng minh.
4. Bộ lọc chủ đề là bản học lại: trùng 97,0% quyết định cũ, giữ nhiều hơn 2,7% số bài.
5. Hội đồng sẽ hỏi "Top-5 không hơn chép lại tuần trước thì hệ thống có ích gì?": xác suất (sát thực tế theo bộ đếm của nó) và số người.
6. Phạm vi: một nền tảng, chỉ 6–8% bài được gán, chưa dự báo narrative mới sinh; H1, H8 âm; test 2026 đã bị xem.

## Trạng thái và lệnh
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
- **Bài báo**: báo cáo mẫu ACL, và bản IEEE 6 trang tiếng Anh nộp AITI 2027 (abstract 19/02/2027, toàn văn 26/02/2027). Chi tiết ở `PLAN.md` S9.
- Nội dung các bài trích mới kiểm mã và tên, chưa đọc toàn văn (S9).

## Đang chờ từ công cụ ngoài
- Không.
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung; đặt `OMP_NUM_THREADS=2`.
- GitHub **công khai**: `master` đẩy vào `main` bằng `git push` thường, chỉ khi người dùng bảo. **Không ghi đè lịch sử `main`**. Đã đẩy tới 842af4c ngày 26/12/2026 (đủ S8, gồm luật và kết quả sơ bộ, trước lần chấm chính thức 28/12).
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
