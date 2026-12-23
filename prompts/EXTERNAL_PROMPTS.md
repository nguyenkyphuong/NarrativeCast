# Mẫu prompt giao việc cho công cụ ngoài

Claude tự viết prompt cụ thể cho từng việc và tự gửi (💬 qua `/web-llm`, 🟢 `scripts/ask_codex.sh`, 🔵 `scripts/ask_agy.sh`). Các mẫu dưới đây chỉ là khung; Claude tự điền nội dung, không bị ràng buộc bởi chúng.

| Loại việc | Thường hợp với |
|---|---|
| Phản biện phương pháp, suy luận toán | 💬 ChatGPT (GPT‑6.2 Astra, suy luận cao; không dùng 6.3 Astra) |
| Tìm paper, dataset, so sánh cách làm | 💬 Gemini Deep Research hoặc 🔵 `agy` |
| Viết văn báo cáo, slide, câu hỏi vấn đáp | 💬 ChatGPT hoặc Gemini |
| Code có spec rõ, unit test, review chéo | 🟢 Codex CLI |
| Xử lý văn bản hàng loạt | 🔵 `agy -p` |
| Chạy tiếp một giai đoạn khi hết quota Claude | 🔵 Antigravity (có Claude Sonnet/Opus trên quota Google AI Pro) |

## Khung: tìm tài liệu
```
Bối cảnh: [tóm tắt bài toán từ DE_TAI.txt]
Tìm các công trình sát nhất với bài toán này. Ưu tiên công bố từ 2023 đến nay; chỉ đưa bài cũ hơn nếu là nền tảng không thể thiếu, và ghi rõ vì sao.
Mỗi công trình: tiêu đề, tác giả, năm, venue, link arXiv/DOI, tóm tắt 2 câu, phương pháp, dataset, chỉ số đánh giá, điểm áp dụng được cho bài toán.
Cuối cùng: những cách làm phổ biến nhất hiện nay, các baseline thường được so sánh, và khoảng trống nghiên cứu. Xuất BibTeX.
```

## Khung: phản biện
```
Bối cảnh: [bài toán] + [đề xuất hiện tại từ docs/01_problem.md hoặc DECISIONS.md]
Đóng vai giảng viên phản biện khó tính. Chỉ ra điểm yếu, rủi ro rò rỉ dữ liệu, lựa chọn thiếu căn cứ, và đề xuất cải thiện có dẫn chứng (ưu tiên nguồn từ 2023).
Kèm 10 câu hỏi khó hội đồng có thể hỏi.
```

## Khung: giao code cho Codex
```
Đọc AGENTS.md. Việc: [mô tả]. Đầu vào: [file]. Đầu ra: [file, định dạng]. Tiêu chí chấp nhận: [test phải xanh…].
Không sửa file ngoài phạm vi. Báo lại những gì đã làm và vấn đề phát hiện.
```

## Khung: viết văn
```
Đây là "sự thật" của dự án (không được bịa thêm số liệu): [docs/report_facts.md]
Viết chương [tên], tiếng Việt học thuật, Markdown, công thức LaTeX, chỗ đặt hình dạng ![Hình X](đường_dẫn). Cuối chương liệt kê chỗ thiếu dữ liệu.
```
