# Câu lệnh mở đầu cho từng session Claude Code

Cách dùng: mở terminal trong thư mục dự án → `claude --chrome` (hoặc `/clear` nếu đang mở) → dán một khối bên dưới.
S1, S2, S4, S5, S6 dùng **Opus** (`/model`), còn lại Sonnet. Hoặc chạy tự động: `./scripts/run_all.sh S0 S10`.

## Mẫu chung (dùng cho mọi giai đoạn, chỉ đổi số)
```
Bắt đầu giai đoạn S<n>. Đọc CLAUDE.md, docs/HANDOFF.md và mục S<n> trong docs/PLAN.md.
Tự chọn cách làm tốt nhất để đạt tiêu chí "Done khi" và tiêu chuẩn ở CLAUDE.md; ghi lý do và nguồn vào docs/DECISIONS.md.
Tự dùng Codex, Antigravity, ChatGPT/Gemini web (/delegate, /web-llm) khi chúng giúp tiết kiệm token hoặc cho kết quả tốt hơn. Không dừng chờ tôi.
Lệnh dài giao subagent runner. Xong thì /handoff.
```

## S1 — Tổng quan tài liệu & phát biểu bài toán (Opus)
```
Bắt đầu giai đoạn S1. Đọc CLAUDE.md, DE_TAI.txt, docs/HANDOFF.md và mục S1 trong docs/PLAN.md.
Nghiên cứu các công trình gần đây (ưu tiên từ 2023, bài cũ hơn chỉ khi là nền tảng) sát nhất với bài toán. Dùng /web-llm nhờ Gemini Deep Research và ChatGPT mở rộng tìm kiếm và phản biện, tự kiểm tra từng paper có thật.
Từ đó tự chọn định nghĩa, dữ liệu, phương pháp, baseline, cách đánh giá; viết docs/01_literature.md, docs/01_problem.md, DECISIONS.md, refs.bib, và viết lại S2–S10 trong PLAN.md cho cụ thể.
Xong thì /handoff.
```

## S6 — Mô hình chính (Opus) — dán nguyên khối này
```
Bắt đầu giai đoạn S6. Đọc CLAUDE.md, docs/HANDOFF.md, mục S6 trong docs/PLAN.md và docs/05_design.md §12–15.
Bạn tự do chọn phương pháp tốt nhất cho phần ngữ nghĩa, không theo gợi ý có sẵn nào; tự nghiên cứu tài liệu mới, đạt "Done khi" và tiêu chuẩn ở CLAUDE.md; ghi lý do và nguồn vào docs/DECISIONS.md.
Viết thiết kế ngắn vào docs/06_design.md và tự phản biện trước khi code. Không dùng plan mode, không dừng chờ tôi.
Không đổi những gì đã khóa (tag s5-lock, s5-h1). Thử đặc trưng ngữ nghĩa chỉ trên train; khóa bằng commit có tag rồi mới mở test, đúng một lần.
Trước khi mở test: gọi leakage-auditor và sửa mọi lỗi nghiêm trọng.
Tự dùng Codex, Antigravity, ChatGPT/Gemini web (/delegate, /web-llm) khi có lợi. Lệnh dài chạy nền hoặc giao runner.
Cuối giai đoạn soát lại bằng leakage-auditor, rồi /handoff.
```

## S7 — Phân tích và chốt kết quả (Opus) — dán nguyên khối này
```
Bắt đầu giai đoạn S7. Đọc CLAUDE.md, docs/HANDOFF.md, mục S7 trong docs/PLAN.md và docs/09_forecast.md §9–11.
Làm trước tiên: soát theo docs/s7_review_checklist.md, rồi phân xử nhãn hướng (điểm yếu số 1 trong HANDOFF); ghi luật trước khi chấm.
Tự chọn cách làm tốt nhất, kết quả nào cũng báo thật, không dừng chờ tôi. Chỉ làm S7. Xong thì /handoff.
```
## S4 — giai đoạn khó (Opus)
Thêm vào mẫu chung: `Vào plan mode trước, trình bày thiết kế ngắn rồi mới làm. Cuối giai đoạn gọi subagent leakage-auditor và sửa mọi lỗi nghiêm trọng.`

## S8 — Chấm sơ bộ và demo (dán nguyên khối này)
```
Bắt đầu giai đoạn S8. Đọc CLAUDE.md, docs/HANDOFF.md, mục S8 trong docs/PLAN.md, docs/07_analysis.md (phần trả lời ngắn, §2, §3, §5) và hai tệp luật trong reports/registered/.
MỤC TIÊU LÀ ĐIỂM 10. Tự chọn cách làm tốt nhất để đạt "Done khi" và tiêu chuẩn ở CLAUDE.md; ghi lý do và nguồn vào docs/DECISIONS.md. Không dừng chờ tôi. Chỉ làm S8.

Việc 1 — Chấm sơ bộ dự báo đăng ký trước, chỉ đợt 30/11:
- Dùng bài đăng tới hết 25/12/2026 (UTC), tức 26/28 ngày. Nếu lúc chạy đã qua 07:00 ngày 28/12 giờ Việt Nam thì bỏ bước sơ bộ, chấm chính thức luôn.
- Ghi luật chấm sơ bộ vào một tệp mới trong reports/registered/ và commit TRƯỚC khi xem số. Không sửa tệp đăng ký và hai tệp luật cũ.
- Xem số rồi thì không đổi mô hình, dự báo hay cách chấm; sửa lỗi mã thì phải khai trong docs/07_disclosure.md.
- Chấm cả mức thảo luận và hướng, bằng cả hai bộ gán. Kết quả nào cũng báo thật, gọi là "sơ bộ, thiếu 2 ngày". Kết quả chính thức là lần chấm sau 07:00 ngày 28/12; báo cả hai lần.
- Chạy thử cỡ nhỏ và đo thời gian gán trước. Trên 1 giờ GPU thì báo tôi thuê, trong lúc đó làm việc 2.

Việc 2 — Demo từ dự báo đã lưu, làm song song khi việc 1 đang chạy:
- Mở đầu bằng câu hỏi của đề: narrative nào sẽ được bàn nhiều. Top-K theo mức thảo luận dự báo, kèm xác suất, khoảng số người và horizon 7/14/28 ngày.
- Thanh chọn tuần; bật/tắt "thực tế sau đó" để so dự báo với thực tế; bấm vào narrative thấy đường thời gian và bài bằng chứng đã ẩn danh; có ba case ở 07_analysis.md §5.
- Ghi rõ trên giao diện: hướng tăng/giảm tính theo cách đếm của hệ thống, trọng tài độc lập chưa xác nhận.
- Chạy bằng một lệnh, không cần GPU hay mạng; đẹp, dễ hiểu với người lần đầu xem; tự mở trong trình duyệt để kiểm và chụp màn hình.

Không uv add (dùng môi trường riêng cho demo), không sửa tệp khóa S6b, không tên người dùng thật trên giao diện.
Tự dùng Codex, Antigravity, ChatGPT/Gemini web (/delegate, /web-llm) và subagent khi có lợi; cấm GPT-6.3 Astra. Lệnh dài chạy nền hoặc giao runner.
Cuối giai đoạn gọi leakage-auditor, sửa mọi lỗi nghiêm trọng, chạy pytest, rồi /handoff. Trong HANDOFF nhắc lịch chấm chính thức: 28/12, 04/01, 11/01 sau 07:00 giờ Việt Nam.
```

## S9 — Báo cáo, slide, vấn đáp (dán nguyên khối này)
```
Bắt đầu giai đoạn S9. Đọc CLAUDE.md, docs/HANDOFF.md, mục S9 trong docs/PLAN.md, docs/07_analysis.md và docs/GRADING_CHECKLIST.md. Tệp khác chỉ mở khi cần.
MỤC TIÊU LÀ ĐIỂM 10 với hội đồng khó tính. Tự chọn cách làm tốt nhất để đạt "Done khi" và tiêu chuẩn ở CLAUDE.md; ghi lý do và nguồn vào docs/DECISIONS.md. Không dừng chờ tôi. Chỉ làm S9, không chạy thêm mô hình hay thí nghiệm mới.

Việc 0 — Nếu đã qua 07:00 giờ Việt Nam ngày 28/12/2026 (hoặc 04/01, 11/01/2027) mà đợt tới hạn chưa chấm: chấm chính thức trước, đúng lệnh trong HANDOFF, chạy nền và làm việc 1 trong lúc chờ. Báo tôi ngay khi có số. Báo cả lần sơ bộ lẫn chính thức, cả hai bộ gán. Không đổi luật, mô hình hay cách chấm.

Việc 1 — docs/report_facts.md, làm trước khi viết chữ nào: mọi con số sẽ dùng, kèm tệp bảng/hình nguồn, khoảng tin cậy và câu được phép nói. Đây là nguồn sự thật duy nhất. Số theo bộ gán hai của S6b đã sửa ở S8, chỉ lấy bản mới. Viết một script kiểm mọi số trong báo cáo và slide có trong tệp này.

Việc 2 — Báo cáo môn học, tiếng Việt, mẫu ACL, dạng bài báo (PDF):
- Trục bài: hệ thống dự báo mức thảo luận của từng narrative; và phát hiện rằng nhãn "tăng/giảm so với số vừa đếm" thổi phồng kết quả, đo được bằng trọng tài độc lập.
- Nói thẳng ngay ở phần kết quả, không giấu trong mục giới hạn: hướng không được trọng tài hay bộ gán hai xác nhận; mức thảo luận đợt 30/11 tốt theo bộ chính nhưng gần 0 theo bộ hai; Top-5 chỉ ngang chép lại 28 ngày trước; ngữ nghĩa thêm rất ít.
- Có đủ: định nghĩa hình thức, so sánh với công trình từ 2023, baseline, ablation, khoảng tin cậy, chống rò rỉ, chất lượng narrative, phân tích lỗi, ba case, đạo đức dữ liệu, bảng khai mọi lần xem test.
- Đọc toàn văn mọi bài dùng làm luận cứ chính; mỗi trích dẫn phải mở được link. Không bịa.
- Máy chưa có LaTeX: tự chọn cách cài nhẹ (ví dụ tectonic) hoặc cách khác ra được PDF; tự mở PDF xem từng trang.

Việc 3 — reports/QA.md và slide:
- QA gồm 10 câu khó trong docs/external/s1_critique_chatgpt.md, cộng các câu chắc chắn bị hỏi: "Top-5 không hơn chép lại thì hệ thống có ích gì?", "hai bộ gán trái nhau thì tin cái nào?", "ngữ nghĩa giúp gì khi tên đề tài là semantic?", "sao biết không rò rỉ tương lai?". Trả lời ngắn, thật, nói được bằng miệng, kèm số.
- Slide 12–15 trang cho người chưa biết đề tài: bài toán, hệ thống, demo, kết quả, điều phát hiện, giới hạn. Có lời nói gợi ý cho từng trang.

Việc 4 — Bản IEEE 6 trang tiếng Anh cho AITI 2027, rút từ báo cáo. Chỉ làm khi việc 1–3 đã đạt; nếu context sắp đầy thì /handoff và để session S9b làm (hạn abstract 19/02/2027, toàn văn 26/02/2027). Xem lại trang hội nghị trước khi viết. Ẩn danh hoàn toàn: không tên, trường, email, link repo. Kiểm chính sách khai báo dùng AI của IEEE. Tôi tự tạo tài khoản và tự nộp.

Hình và demo dùng trong báo cáo không được chứa trích bài nguyên văn hay tên tài khoản. Không commit demo/index.html. Không sửa tệp khóa S6b, tệp đăng ký và các tệp luật. Không uv add. Không đẩy lên GitHub nếu tôi chưa bảo.
Tự dùng Codex, Antigravity, ChatGPT/Gemini web (/delegate, /web-llm) và subagent khi có lợi, nhưng phải đối chiếu từng con số họ viết với report_facts.md; cấm GPT-6.3 Astra. Lệnh dài chạy nền hoặc giao runner.
Cuối giai đoạn: nhờ một mô hình khác họ đóng vai giảng viên khó tính đọc báo cáo và slide, sửa theo; gọi leakage-auditor soát số và câu nói quá, sửa mọi lỗi nghiêm trọng; chạy pytest; rồi /handoff, nhắc các đợt chấm chính thức còn lại.
```

## S10 — Kiểm toán cuối
Thêm vào mẫu chung: `Clone sạch ra thư mục tạm, chạy lại toàn bộ. Dùng leakage-auditor, /code-review và nhờ Codex review chéo. Tick docs/GRADING_CHECKLIST.md.`

## S6b — Xây mô hình dự báo (Opus)
Đọc CLAUDE.md, docs/HANDOFF.md và mục S6b trong docs/PLAN.md. Làm session 6b: xây hẳn hoi mô hình dự báo của đồ án. Mục tiêu là điểm 10 với hội đồng khó tính, đây là phần quyết định, đừng làm cho xong. Tự nghiên cứu và tự quyết mọi thứ. Dùng mọi công cụ trong docs/TOOLS.md, cần thêm plugin gì thì nói tôi. Chỉ làm S6b, xong thì chạy /handoff.
