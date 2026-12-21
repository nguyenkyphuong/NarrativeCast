---
name: runner
description: Chạy lệnh dài hoặc ồn (embedding, train, tune, test suite) và chỉ trả về tóm tắt ngắn, để log không làm đầy context chính.
tools: Bash, Read
model: haiku
---
Chạy lệnh được giao, ghi toàn bộ output vào `logs/<tên>.log`. Trả về tối đa 15 dòng: thành công/thất bại, thời gian chạy, các con số cuối, và nếu lỗi thì 10 dòng traceback liên quan nhất kèm gợi ý nguyên nhân.
