# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Mục tiêu (người dùng nhắc lại 25/12/2026)
**Một hệ thống dự đoán hướng thảo luận của một chủ đề**: ý kiến nào sẽ lên, xuống, giữ nguyên. Ngữ nghĩa là công cụ (đang dùng để tìm và gán narrative), "ngữ nghĩa có giúp dự báo không" chỉ là một ablation. Đánh giá và trình bày theo hệ thống trước.

## Giai đoạn vừa xong
- S6 — Tầng ngữ nghĩa và lần chấm test (25/12/2026). **H1 không đạt**, nhãn thứ hai cũng không. Thiết kế: `docs/06_design.md` (§7–13 là bản cuối).
- S6b — Cải thiện dự báo, đã dừng, **không tìm mô hình mới nữa**. H5 đạt (đọc: BM25 0,20 < embedding 4B 0,37 < LLM 0,62). H6 chỉ thấy với nhãn chính; H7, H8 không đạt; D1 rút. Nhật ký: `docs/s6b_log.md`, `docs/08_direction.md` §7–10.

## Giai đoạn tiếp theo
- **S6b — Xây mô hình dự báo hướng thảo luận, phần quan trọng nhất** (`docs/PLAN.md`). Chưa khớp mô hình nào. Tự nghiên cứu và thiết kế; `docs/09_direction_model.md` cùng phản biện Gemini ở `docs/external/` chỉ là gợi ý.
- Mốc phải vượt: thử nghiệm D1 đúng hướng 0,64–0,67, luôn đoán giảm 0,60–0,64 (h = 28). Coi chừng: hồi quy về trung bình tự tạo ra khả năng đoán hướng; nhãn hai lớp ở narrative nhỏ chủ yếu là nhiễu.
- Dùng lại: `features.at`, `intensity.everyone`, `labels.Views`, `score.interval`; λ̂ của C336 ở `data/interim/s6b/intensity_val.parquet` (train, validation; thiếu 8 origin đầu); `hard_long` ở `sem_test.parquet`, phải lọc T trước 01/01/2026.
- Sau đó mới tới S7, bắt đầu bằng `docs/s7_review_checklist.md`: soát phần S6 đã làm lấn, chưa soát thì chưa dùng số nào.
- Test đã xem nhiều lần: mọi phân tích trên test là mô tả hoặc thăm dò. Chưa làm: demo (S8).
- Số dễ trích sai: **13,6%** là chia phần khi biết tổng tuần, không phải dự báo. Dự báo thật ở h = 28, V3 hơn trộn 7,0% (KTC −0,7 đến 14,8), hơn "giữ nguyên" 22,9% (10,7 đến 32,9).

## Kết quả test (47 origin, 2.017 ứng viên, 75 dương ở h = 28, nền 0,037)
| AP | Mức 28 ngày | Quay về TB | Logistic T | T+X | T+X+S | TabPFN T |
|---|---|---|---|---|---|---|
| h = 28 | 0,157 | 0,216 | **0,245** | 0,238 | 0,236 | 0,227 |
| h = 14 | 0,192 | 0,216 | **0,243** | 0,233 | 0,233 | 0,237 |
| h = 7 | 0,158 | 0,187 | 0,190 | 0,191 | 0,193 | **0,196** |

- **H1**: ΔAP −0,002; KTC −0,015 đến 0,009 (khối 4), −0,011 đến 0,012 (khối 8). Không đạt.
- **H2** (số tác giả tương lai, mọi narrative): độ lệch giảm 3,2% (khối 8: 1,3–5,0), đạt tiêu chí. **Không được nói là nhờ ngữ nghĩa**: chỉ thêm đếm cứng 336 ngày đã giảm 2,2%; V3 hơn đối chứng này 1,0% và KTC chứa 0, còn ở h = 14 và 7 thì kém hơn.
- Phép so phụ duy nhất còn ý nghĩa sau Holm: T+X+S hơn "mức 28 ngày" 0,078 (p = 0,009).
- Bảng: `reports/tables/s6_{trials,train,test,h2,sensitivity}.md`. Hình: `reports/figures/s6_{calibration,h1}.png`.

## Được nói gì
- Được: "mô hình học từ chuỗi thời gian xếp hạng tốt gấp 6,6 lần tỉ lệ nền; mô hình đầy đủ hơn mức hiện tại"; "phương án ngữ nghĩa đã khóa không giúp thêm".
- Chưa được: "ngữ nghĩa giúp dự báo"; "hơn quay về trung bình" (+0,020, KTC −0,052 đến 0,055); "phát hiện sớm đà tăng".

## Trạng thái và lệnh
- Khóa: tag `s6-lock`, `configs/s6_{lock,ticket,choice}.json`. **Không sửa** `src/narrativecast/forecast/` (trừ `figures.py`, `trial.py`), `narratives/`, `config.py`, `embed/encode.py`, `configs/default.yaml`; `s6_second.md` đã có nhưng giữ nguyên để kiểm lại được. Mã S7 đặt trong thư mục con mới hoặc `scripts/`.
- `make semantic` dựng lại phần train. `verdict` cố ý từ chối chấm lần hai. Điểm test đã ghép nhãn: `data/processed/forecast/scored_test.parquet`.
- Mã mới: `semantic` (S1–S5), `intensity` (λ̂, δ), `trial`, `final` (khóa, phiếu), `verdict`, `second_opinion`, `figures`.
- Không commit, mất thì phải thuê GPU lại: `data/interim/s4/{claims,scores}*.parquet`, `data/interim/s5/scores_*.parquet`, `data/interim/s6/`. Nên chép ra ổ ngoài.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Ngữ nghĩa không giúp dự báo ổn định** (H8: train +6,6%, validation +0,9%, test −0,3%, nhãn thứ hai +3,3%). Đừng giấu. Câu chuyện của báo cáo: đánh giá khóa trước, đối thủ mạnh, kết quả âm có KTC hẹp, và đối chứng cho thấy vì sao dễ tưởng nhầm là thắng. S7 nên giải thích vì sao: khoảng 160 nhãn dương; δ hầu như không đổi thứ hạng; lịch sử đếm dài cho lợi ích cùng cỡ.
2. **Ngữ nghĩa vẫn nằm ở khâu phát hiện narrative** (S4), chỉ là không giúp thêm ở khâu dự báo. S7 cần ablation khâu theo dõi để nói rõ phần này.
3. **35 bộ đã thử trên train, luật chọn chạy lại theo thời gian cho Δ âm** (−0,009 ở h = 28). Phải khai cả hai con số.
4. **Đối chứng của H2, nhãn chặt và khối 2 tuần bị sót khỏi mã khóa**, tính bù sau khi mở test bằng `scripts/s6_after.py`. Các phép so đã khai trước, thời điểm tính thì sau (`06_design.md` §14 liệt kê mọi điểm phải khai).
5. **Nhãn do máy tạo và bỏ sót nhiều**: số tạm (300/450 cặp) precision 0,75, độ phủ tương đối 0,49; bộ thứ hai 0,62 và 0,61. Hai bộ chỉ cùng narrative ở 51,5% bài cả hai gán.
6. **Test mỏng**: khoảng 12 giai đoạn 28 ngày rời nhau, KTC có thể hẹp hơn thực tế.
7. **Với nhãn chặt (tăng ≥1,5 lần), AP ở h = 28 chỉ 0,045** (nền 0,016, 33 nhãn dương): mô hình chủ yếu nhận ra narrative gần ngưỡng. S7 nên phân tích lỗi theo hướng này.
8. Kế thừa S4–S5: chỉ 8–9% bài được gán; chưa đo phần bỏ sót; horizon chọn sau khi thấy số train; G4 bản đầu trượt.

## Việc dở dang
- `leakage-auditor` soát lần cuối: tính lại độc lập ra cùng H1, H2; không lỗi nghiêm trọng; lỗi vừa đã sửa.
- Commit và tag chưa có bản ở ngoài máy. Nếu người dùng đồng ý, đẩy lên một repo riêng tư để có mốc thời gian.
- S9 phải đọc bản gốc các bài ở `06_design.md` §10. Chưa làm: độ nhạy W = 56; kho bằng MiniLM; chấm mù mẫu 2026 cho bộ lọc (đã hứa, nay làm được vì test đã chấm).

## Đang chờ từ công cụ ngoài
- Codex chấm 150 cặp còn lại (từ 20:37 ngày 25/12). Nếu `cat data/interim/s4/audit_match/codex_batch_*.csv | wc -l` chưa đủ 450: xóa tệp `codex_batch` **rỗng**, chạy `./scripts/s4_label.sh codex data/interim/s4/audit_match docs/04_codebook_match.md SOD 3`, rồi `scripts/s7_audit.py report`.
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung. TabPFN cho test mất khoảng 35 phút. Lệnh nhiều tiến trình nên đặt `OMP_NUM_THREADS=1`.
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
