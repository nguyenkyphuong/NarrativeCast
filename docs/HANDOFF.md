# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S5 — Nhãn, đặc trưng, baseline & khung đánh giá (25/12/2026). **Qua G4 bản sửa; G4 bản đầu trượt** và phải khai trong báo cáo. Test chưa mở. Thiết kế: `docs/05_design.md` (§12–15 là bản cuối; §2–9 có phần đã bị thay).

## Giai đoạn tiếp theo
- S6 — Mô hình chính (Opus). Câu hỏi: thêm ngữ nghĩa có dự báo tốt hơn không (H1). Phương pháp do session S6 tự chọn; chỉ luật đã khóa bên dưới là ràng buộc.

## Những điều đã chốt (tag `s5-lock`, commit 32dbc9f; không đổi)
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News. Origin 00:00 UTC thứ Hai. Train tới 06/2025, validation 07–12/2025 (đã chấm, **không chọn gì theo nó**), test khóa từ 05/01/2026.
- Horizon 28 ngày là chính; 14 và 7 phụ. Nổi bật: dưới 5 narrative có nhiều tác giả hơn hẳn, sàn tác giả/thread 4/3, 5/3, 5/3. Ứng viên: ≥2 tác giả trong 28 ngày và chưa nổi bật.
- **H1**: AP(T+X+S) > AP(T+X), h = 28, logistic, trên test; đạt khi KTC 95% trên 0 ở cả khối 4 và 8 tuần (`05_design.md` §15). Luôn báo kèm chênh so với "quay về trung bình" và "mức 28 ngày".
- Kho S4 khóa ở `configs/s4_lock.json`, điểm bù ở `configs/s5_lock.json`. Bộ lọc, embedding, luật gán không chỉnh thêm.
- **Không in thống kê nào của phần từ 01/2026** cho tới lần chấm khóa. Người thiết kế không đọc nội dung sau 06/2025.
- Được nói: "dự báo narrative nào sẽ lọt nhóm nổi bật". **Chưa** được nói "phát hiện sớm đà tăng".

## Trạng thái hiện tại
| h = 28 | Tỉ lệ nền | Mức 28 ngày | Quay về trung bình | Logistic T | Logistic T+X | TabPFN T |
|---|---|---|---|---|---|---|
| AP train (75 origin, 108 dương) | 0,085 | 0,142 | 0,202 | 0,225 | 0,226 | 0,216 |
| AP validation (22 origin, 45 dương) | 0,059 | 0,246 | 0,230 | 0,276 | 0,280 | 0,293 |

- **Người chấm 100 mục: xong, đạt** (`reports/tables/s4_human.md`): bài khớp đúng mệnh đề 0,94 (KTC 0,89–1,00), qua ngưỡng 0,80. Trùng với đa số mô hình 0,93 nhưng κ chỉ 0,33 vì gần hết là nhãn S; hai bên chỉ cùng chỉ ra 2 mục sai. Phải khai: một người chấm, là tác giả đồ án, trên bản dịch máy. Phiếu gốc: `data/interim/s4/accept2_match/human.csv`.
- MDE ở h = 28 khoảng 0,06 AP (`s5_mde.md`). Bảng khác: `reports/tables/s5_{horizon,labels,baselines_train,baselines_val}.md`.
- Mã: `src/narrativecast/forecast/` — `panel` (bài trong [T−28, T+28) theo kho T; cột `narrative` là đã xác nhận, `near` là gần nghĩa), `features` (`TIERS`, thêm tầng S ở đây), `models`, `run` (cuốn chiếu, chọn lồng), `score`, `report`, `extra` (điểm bù).
- Lệnh: `./scripts/s5_forecast.sh train|val`; `make forecast` (cả S5; phần val chỉ để dựng lại); `make test`. Trung gian: `data/processed/forecast/`.
- Không commit, mất thì phải thuê GPU lại: `data/interim/s4/{claims,scores}*.parquet`, `data/interim/s5/scores_*.parquet`. Bản sao cùng ổ đĩa ở `data/backup/`; **nên chép thêm ra ổ ngoài**.

## Điểm yếu có thể gặp ở session sau (xếp theo mức đáng lo)
1. **Ngữ nghĩa có thể không vượt MDE.** Cần thêm khoảng 0,06 AP, trong khi tầng X chỉ thêm 0,001 (train) và 0,004 (validation). Số liệu liên quan: thay đổi giữa hai nửa thread khác 0 khi đếm bài gần nghĩa (A = 0,079), chưa khác 0 với bài đã xác nhận (0,028, KTC chứa 0). Thử càng nhiều phương án thì càng dễ thắng do may rủi, nên phải ghi số lần thử.
2. **Công thức đơn giản rất mạnh và chưa bị vượt chắc chắn.** Validation: logistic T hơn "mức 28 ngày" 0,029 (KTC −0,017 đến 0,072). Train: hơn "quay về trung bình" 0,023 (KTC −0,008 đến 0,051). Ở h = 14 chúng ngang nhau.
3. **Test mỏng ở h = 28**: 47 origin, khoảng 12 giai đoạn rời nhau, nhãn chồng 3/4. Báo cả khối 8 tuần; KTC có thể hẹp hơn thực tế.
4. **Horizon chọn sau khi thấy số train**, G4 sửa sau khi bản đầu trượt. Hội đồng dễ hỏi; trả lời theo `05_design.md` §3 và §13, không gọi là đăng ký trước.
5. **Thời điểm nổi lên gần như không phân biệt được với nhiễu**: thật/null hoán vị khoảng 1,0 (null giữ ứng viên: 2,6). Phần dự báo được có lẽ là cường độ nền; đây là giả thuyết.
6. **Ngữ nghĩa vừa tạo nhãn vừa làm đặc trưng** nên có thể thắng ảo: phải chấm lại H1 bằng bộ gán độc lập (có thể cần GPU).
7. **Tỉ lệ nền và số ứng viên trôi**: 17 ứng viên/origin ở train, 35 ở validation. Báo tỉ lệ nền theo tháng trên test.
8. Kế thừa S4: chỉ 8–9% bài được gán; ARI hai seed 0,80 chỉ tính trên phần cả hai cùng gán; độ đúng validation 0,80, sát ngưỡng; vài narrative quá chung hoặc gần nghĩa.
9. **Mới đo độ đúng của bài đã gán, chưa đo phần bỏ sót.** Người chấm 0,94 chỉ nói bài được gán thì đa số gán đúng; người và mô hình chỉ cùng chỉ ra 2 mục sai. Gợi ý: chấm một mẫu nhỏ bài gần nghĩa nhưng không được gán (chỉ train).

## Việc dở dang / lỗi đã biết
- Chưa làm: độ nhạy W = 56; đổi embedding cho kho (MiniLM); bản ablation khâu theo dõi (S7).
- MDE đo cặp TX–T; S6 tính lại cho cặp của H1. Poisson–Gamma cộng tác giả theo tuần nên đếm trùng người.
- `leakage-auditor` soát trước khi khóa: không rò rỉ tương lai; 2 lỗi nặng, 4 lỗi vừa đã sửa. Soát lại lần hai: không còn lỗi nghiêm trọng, các điểm nhỏ đã sửa.
- Đã hứa: chấm mù một mẫu 2026 cho bộ lọc, chỉ để báo cáo, sau lần chấm khóa. Trọng số bộ lọc không có tại máy.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no

## Ghi chú cho session sau
- Apple M4, 16 GB, dùng chung. TabPFN trên `mps` mất khoảng 7 phút (train), 16 phút (val); các bước khác dưới khoảng 2 phút.
- Cần GPU ≥24 GB: người dùng thuê trên vast.ai rồi đưa lệnh SSH (`NC_SSH`). 32B 4-bit trên 24 GB chỉ chịu lô 2.000 token; 14B trên T4 thì 5.000.
- Cấm GPT-6.3 Astra; script ghim `gpt-6.2-astra`. Codex đang dùng được.
- Tác vụ nền phải có giới hạn thời gian và báo lỗi: một vòng chờ Kaggle từng kẹt 8 giờ qua đêm.
