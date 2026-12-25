# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S6 — Tầng ngữ nghĩa và lần chấm test (25/12/2026). **H1 không đạt.** Test đã mở, đúng một lần. Thiết kế và kết quả: `docs/06_design.md` (§7–13 là bản cuối; §2, §3, §5 có phần đã bị thay).

## Giai đoạn tiếp theo
- **S6b trước S7** (người dùng yêu cầu 25/12): cải thiện dự báo và kiểm lại ngữ nghĩa, theo `docs/07_design.md`. Mô phỏng Top-5 thắng trên train nhưng **trượt validation** (`docs/s6b_log.md`), nên không chấm test. Validation đã dùng hết. **H6 đạt**: ngữ nghĩa giảm 8,0% sai số dự báo số tác giả ở narrative dưới 28 ngày tuổi (lần xem test thứ hai, đã khai; giới hạn ở `docs/s6b_log.md`). Cơ chế: embedding dựng lại lịch sử, khớp từ thì không. **Nhưng nhãn thứ hai không xác nhận H6** (+0,5%, KTC chứa 0; h = 14, 7 không dương): chỉ được viết là đúng với bộ gán chính. **H7 không đạt** (LLM đọc rồi đoán), test không mở. **H5 đạt** (`docs/07_ladder.md`): nhận ra cùng mệnh đề, BM25 0,20 < embedding 4B 0,37 < LLM 0,62.
- S7 — Ablation, phân tích lỗi, case study. Test đã lộ: mọi phân tích mới trên test là **thăm dò**, phải ghi như vậy; không chọn phương pháp theo test.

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
- Khóa: tag `s6-lock`, `configs/s6_{lock,ticket,choice}.json`. **Không sửa** `src/narrativecast/forecast/` (trừ `figures.py`, `trial.py`), `narratives/`, `config.py`, `embed/encode.py`, `configs/default.yaml` cho tới khi có `s6_second.md`: sửa là `verdict second` từ chối chạy. Mã S7 đặt trong thư mục con mới hoặc `scripts/`.
- `make semantic` dựng lại phần train. `verdict` cố ý từ chối chấm lần hai. Điểm test đã ghép nhãn: `data/processed/forecast/scored_test.parquet`.
- Mã mới: `semantic` (S1–S5), `intensity` (λ̂, δ), `trial`, `final` (khóa, phiếu), `verdict`, `second_opinion`, `figures`.
- Không commit, mất thì phải thuê GPU lại: `data/interim/s4/{claims,scores}*.parquet`, `data/interim/s5/scores_*.parquet`, `data/interim/s6/`. Nên chép ra ổ ngoài.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Luận điểm của tên đề tài không được ủng hộ.** Đừng giấu. Câu chuyện của báo cáo: đánh giá khóa trước, đối thủ mạnh, kết quả âm có KTC hẹp, và đối chứng cho thấy vì sao dễ tưởng nhầm là thắng. S7 nên giải thích vì sao: khoảng 160 nhãn dương; δ hầu như không đổi thứ hạng; lịch sử đếm dài cho lợi ích cùng cỡ.
2. **Ngữ nghĩa vẫn nằm ở khâu phát hiện narrative** (S4), chỉ là không giúp thêm ở khâu dự báo. S7 cần ablation khâu theo dõi để nói rõ phần này.
3. **35 bộ đã thử trên train, luật chọn chạy lại theo thời gian cho Δ âm** (−0,009 ở h = 28). Phải khai cả hai con số.
4. **Đối chứng của H2, nhãn chặt và khối 2 tuần bị sót khỏi mã khóa**, tính bù sau khi mở test bằng `scripts/s6_after.py`. Các phép so đã khai trước, thời điểm tính thì sau (`06_design.md` §14 liệt kê mọi điểm phải khai).
5. **Bộ gán thứ hai yếu**: MiniLM top-2 chứa đúng narrative ở 18% cặp mẫu, AUC phi-4 0,75. Quy tắc đọc đã chốt ở §12; không dùng nó để cứu H1.
6. **Test mỏng**: khoảng 12 giai đoạn 28 ngày rời nhau, KTC có thể hẹp hơn thực tế.
7. **Với nhãn chặt (tăng ≥1,5 lần), AP ở h = 28 chỉ 0,045** (nền 0,016, 33 nhãn dương): mô hình chủ yếu nhận ra narrative gần ngưỡng. S7 nên phân tích lỗi theo hướng này.
8. Kế thừa S4–S5: chỉ 8–9% bài được gán; chưa đo phần bỏ sót; horizon chọn sau khi thấy số train; G4 bản đầu trượt.

## Việc dở dang
- `leakage-auditor` soát lần cuối: tính lại độc lập ra cùng H1, H2; không lỗi nghiêm trọng; lỗi vừa đã sửa.
- Commit và tag chưa có bản ở ngoài máy. Nếu người dùng đồng ý, đẩy lên một repo riêng tư để có mốc thời gian.
- Các bài mới ở `06_design.md` §10 mới đọc qua tóm tắt; S9 phải đọc bản gốc và thêm vào `reports/refs.bib`.
- Chưa đo độ trùng của bộ gán thứ hai trên train (`second_opinion overlap`; bảng việc đã có, cần khoảng 2 giờ Kaggle).
- Chưa làm: độ nhạy W = 56; kho bằng MiniLM; chấm mù mẫu 2026 cho bộ lọc (đã hứa, nay làm được vì test đã chấm).

## Đang chờ từ công cụ ngoài
- Kaggle (phi-4, 4 phần): `.venv/bin/python scripts/s6_second.py` tự nhận kết quả, gửi phần 2 và 3, rồi ghi `reports/tables/s6_second.md`. Máy tắt thì chạy lại đúng lệnh đó. Log: `logs/s6_second_kaggle.log`. Hạn mức làm mới 07:00 ngày 26/12.
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Phần 2, 3 của phi-4 đang thử ở Colab (`scripts/s6_colab.sh "2 3"`, phiên `nc-s6-second`, script tự tắt phiên). Colab hết GPU thì chờ Kaggle: chạy `scripts/s6_second.py` không kèm `NC_ELSEWHERE`.
- Apple M4, 16 GB, dùng chung. TabPFN cho test mất khoảng 35 phút. Lệnh nhiều tiến trình nên đặt `OMP_NUM_THREADS=1`.
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`.
