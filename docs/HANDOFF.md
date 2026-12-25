# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Mục tiêu
**ĐIỂM 10**, bằng **một hệ thống dự đoán hướng thảo luận của một chủ đề**. Đánh giá và trình bày theo hệ thống trước; "ngữ nghĩa có giúp không" chỉ là ablation.

## Giai đoạn vừa xong
- S6b — Mô hình dự báo hướng (25/12/2026). Thiết kế, luật, kết quả, được nói gì: **`docs/09_forecast.md`** (đọc §1–4, §9–11).
- Mỗi thứ Hai, mỗi narrative: phân phối số tác giả và xác suất thị phần giảm rõ / chưa rõ / tăng rõ, h = 28, 14, 7. Bản 2 là bản chính (trung bình đều của phân phối, logistic, TabPFN).

## Giai đoạn tiếp theo
- **S7 — Phân tích và chốt kết quả.** Bắt đầu bằng `docs/s7_review_checklist.md`. Bảng chính nay là bảng S6b, không phải `s7_main.md`; đặt lại `07_analysis.md` quanh nó.

## Con số chính (bản 2, hướng, giảm RPS, h = 28, KTC khối 8)
| So với | Train | Validation | Test 2026 | Test, nhãn thứ hai |
|---|---|---|---|---|
| Trộn có hiệu chỉnh (P1) | +5,1% | +8,2% | **+11,5% (9,6 đến 13,0)** | +3,2% (1,3 đến 4,9) |
| Trộn + đặc trưng | +3,1% | +4,6% | +5,5% (4,0 đến 7,0) | +1,3% (−0,3 đến 2,4) |
| Tỉ lệ nền | +13,2% | +14,6% | +16,3% (11,7 đến 21,0) | +0,5%; kém hằng số tốt nhất 10,3% |
| Không ngữ nghĩa | +2,5% | +2,9% | +2,9% (2,0 đến 4,0) | +0,9% (KTC chạm 0) |

- Test: h = 14 hơn trộn 5,2%, h = 7 hơn 2,4%. Số người (CRPS, h = 28) hơn trộn 7,8%, hơn giữ nguyên 12,1%.
- Hệ thống tự nói (test, h = 28): "tăng" đúng 35/70, "giảm" 105/140. Hiệu chỉnh: `s6b_calibration_*.md`.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Hướng phụ thuộc bộ gán nhãn (nghiêm trọng, việc số một của S7).** Hai bộ gán gần như không đồng ý về hướng (κ 0,11). Khi n và c đều của bộ hai, mô hình **kém** trộn 5,4% ở h = 28, AUC tăng 0,46 (`s6b_ruler.md`, `09_forecast.md` §10). Chưa biết do bộ hai nhiễu hay do mô hình học thói quen của bộ chính; 450 cặp cho thấy bộ chính gán đúng hơn (0,76 so với 0,62) nhưng bỏ sót nhiều hơn, và phép đó không chấm hướng. Gợi ý: một trọng tài thứ ba mạnh hơn, chấm mù toàn bộ bài gần nghĩa của một mẫu narrative–tuần (đủ hai cửa sổ), rồi xem hướng của trọng tài khớp bộ nào và dự báo có hơn hằng số không; ghi luật trước. Tới khi xong, luôn viết "theo nhãn của bộ gán chính".
2. **Đoán "tăng" yếu và nói quá**: nhóm cao nhất nói 38%, thật 27%. Precision@k chỉ hơn đối thủ 3–4 điểm, KTC chứa 0. Demo nên hiện xác suất, không chỉ nhãn.
3. **Test không sạch**: đã bị xem cho giả thuyết khác (`07_disclosure.md`), chỉ gọi là mô tả. Bằng chứng sạch là dự báo đăng ký trước.
4. **Ngữ nghĩa**: đạt luật theo đúng chữ nhưng nhỏ, chưa loại được lợi thế sân nhà. Đừng viết "chắc chắn giúp".
5. **Phạm vi**: chỉ narrative đã có trong kho, chỉ 6–8% bài được gán, chưa dự báo narrative mới sinh. Hướng chỉ chấm khi n ≥ 3.
6. **TabPFN giúp cả đối thủ**, không phải lợi thế riêng. Phép "nhìn trộm" chỉ là gợi ý, không phải trần.
7. Kế thừa: nhãn máy precision 0,76 (bộ hai 0,62), giữ khoảng 49% cặp đúng (đủ 450 cặp, `s6b_log.md`); H1 và H8 vẫn âm, không được bỏ khỏi báo cáo.

## Trạng thái và lệnh
- `make direction` dựng lại train và validation. Test: `python -m narrativecast.direction.run test v2`, chỉ chạy khi mọi tệp trùng tag `s6b-lock`.
- **Không sửa** `src/narrativecast/{direction,forecast,narratives}/`, `config.py`, `configs/default.yaml`, `uv.lock`, `scripts/s6b_after.py`: khóa S6b và S6 phủ các tệp này. **`uv add` sẽ làm hỏng khóa**: S8 cần streamlit thì dùng môi trường hoặc nhóm riêng, hoặc chấp nhận và ghi lại.
- Dự báo từng dòng: `data/processed/direction/forecast_v2_{train,val,test}.parquet` (cột model, m, r, p0 giảm, p1 chưa rõ, p2 tăng, label; −1 là chưa chín). Tệp test đã đủ cho demo và case study, không cần chạy lại.
- Mã: `direction/{table,model,run}.py`; `scripts/s6b_{after,calls,robust,ruler}.py`; các thử nghiệm bỏ: `s6b_{early,ceiling,peek,tabpfn}.py`, `direction/early.py`.
- Không commit, nên chép ra ổ ngoài: `data/interim/s4`, `s5`, `s6`, `s6b`, `data/processed/direction`.
- pytest: 121 qua. `leakage-auditor` soát ba lần: không có rò rỉ, P1 tính lại độc lập ra cùng số; lần cuối bắt lỗi diễn giải ở mục 1, đã sửa.

## Việc dở dang
- **Chấm dự báo đăng ký trước** (`reports/registered/2026-12-25_h28.json`): chín 28/12/2026, 04/01, 11/01/2027. Luật chấm ở tệp `_scoring.md` cạnh đó. Cần tải bài mới và chạy bộ gán trên GPU. Nên làm trước khi nộp.
- Nội dung các bài trích trong `09_forecast.md` chưa đọc (mới kiểm mã và tên).

## Đang chờ từ công cụ ngoài
- Không còn. 450 cặp kiểm bộ gán đã chấm xong (`reports/tables/s7_audit.md`).
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung; đặt `OMP_NUM_THREADS=2`. Bản 2: train 4 phút, validation khoảng 7 phút; test lâu hơn, chạy nền.
- GitHub **công khai**: `origin` = `nguyenkyphuong/NarrativeCast`, `master` đẩy vào `main` bằng `git push` thường khi người dùng bảo. **Không ghi đè lịch sử `main`**: mốc 21:25 ngày 25/12/2026 là bằng chứng của dự báo đăng ký trước. Bản cũ của nhóm (18 nhánh) sao lưu ở `data/backup/github_cu/`.
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
