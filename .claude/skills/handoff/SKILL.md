---
name: handoff
description: Kết thúc một giai đoạn NarrativeCast - cập nhật HANDOFF.md, tick PLAN.md, ghi DECISIONS.md, commit. Dùng khi giai đoạn hiện tại đạt tiêu chí "Done khi" hoặc khi context sắp đầy.
---
Làm lần lượt, ngắn gọn:
1. Chạy `make test` (hoặc `uv run pytest -q`), chỉ xem dòng tóm tắt cuối. Nếu đỏ: ghi lỗi vào mục "Việc dở dang".
2. Ghi đè `docs/HANDOFF.md` theo đúng khung sẵn có (< 60 dòng): giai đoạn vừa xong, giai đoạn tiếp theo, lệnh chạy lại, vị trí dữ liệu/kết quả, con số chính, việc dở dang, việc đang chờ công cụ ngoài (đặt `WAITING_FOR_USER: yes` chỉ khi mọi kênh ngoài đều bị chặn, ví dụ phải đăng nhập lại hoặc CAPTCHA; ngược lại `no`), ghi chú cho session sau.
3. Tick các ô đã xong trong `docs/PLAN.md` (chỉ sửa mục giai đoạn hiện tại).
4. Thêm các quyết định mới vào `docs/DECISIONS.md` theo định dạng có sẵn.
5. Dọn dẹp: chạy `./scripts/cleanup.sh` (chỉ liệt kê) và đọc danh sách. Chỉ khi mọi mục đều thuộc loại được phép (phiên `narrativecast-*`, file tạm, cache Python, gói upload tạm, checkpoint đã kiểm tra, log cũ hơn 7 ngày) mới chạy `./scripts/cleanup.sh --apply`; có mục lạ thì không apply và báo người dùng. Mục "Không chắc" thì giữ và báo người dùng. Ghi một dòng kết quả vào `docs/HANDOFF.md` (ngày, số phiên đã tắt, số mục và dung lượng đã xóa, mục giữ lại).
6. `git add -A && git commit -m "<type>: <giai đoạn> - <tóm tắt>"`.
7. In ra cho người dùng đúng 3 dòng: (a) đã xong gì, (b) cần người dùng làm gì (thường là không; nếu có, ví dụ đăng nhập lại chatgpt.com), (c) câu lệnh mở đầu cho session sau, lấy từ `prompts/SESSION_PROMPTS.md`.
