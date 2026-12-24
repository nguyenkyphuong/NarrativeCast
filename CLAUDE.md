# NarrativeCast — luật chung cho mọi agent (Claude Code, Codex, Antigravity)

Đồ án môn Khai thác dữ liệu truyền thông xã hội, mục tiêu **điểm 10** với hội đồng là giảng viên khó tính.
Đề gốc: `DE_TAI.txt` — *NarrativeCast: Predicting Emerging Narratives in Social Media Using Temporal Semantic Representations*.

File này chỉ ghi **mục tiêu, yêu cầu và tiêu chuẩn**. Mọi lựa chọn kỹ thuật (dữ liệu, định nghĩa cụ thể, phương pháp, baseline, mô hình, đặc trưng, chỉ số, ngưỡng) là việc của bạn: tự nghiên cứu, tự quyết, ghi lý do và nguồn vào `docs/DECISIONS.md`. Không có lựa chọn nào được áp sẵn.

## 0. Quy trình mỗi session (tiết kiệm token)
1. Đầu session: đọc `CLAUDE.md`, `docs/HANDOFF.md` và mục giai đoạn hiện tại trong `docs/PLAN.md`. Không đọc lan man cả repo.
2. Mỗi session làm một giai đoạn tới tiêu chí "Done khi", rồi chạy skill `/handoff`. **Cuối giai đoạn gọi subagent `leakage-auditor` và sửa mọi lỗi nghiêm trọng** trước khi `/handoff`.
   Trong HANDOFF phải có mục **"Điểm yếu có thể gặp ở session sau"**: đánh giá thật lòng, ngắn gọn, xếp theo mức đáng lo, kèm số liệu và gợi ý xử lý.
3. Lệnh chạy lâu: chạy bằng script, log vào `logs/`, chỉ đọc phần cuối log (hoặc giao subagent `runner`). Không in dữ liệu lớn ra màn hình.
   **Trước việc quan trọng hoặc chạy lâu phải kiểm kê để không làm lại**: đầu vào đúng phiên bản, mọi quyết định ảnh hưởng kết quả đã chốt, code đã được soát, chạy thử cả chuỗi lệnh ở cỡ nhỏ, có ước lượng thời gian.
4. **Dùng công cụ nào mạnh nhất cho từng việc**, kể cả chính Claude. Tự chọn và tự giao, không bắt người dùng dán tay. Gợi ý (được đổi khi có lý do):

   | Việc | Ưu tiên |
   |---|---|
   | Thiết kế phương pháp, quyết định, tích hợp code khó, soát rò rỉ, tổng hợp cuối | Claude Code (session chính) |
   | Việc tách riêng được: soát độc lập với context sạch, tìm trong repo, đọc tài liệu dài, chạy lệnh ồn | Subagent Claude (`leakage-auditor`, `runner`, `Explore`, `general-purpose`), chọn model vừa đủ: Haiku/Sonnet cho việc đơn giản, Opus cho việc khó |
   | Code có spec rõ, unit test, refactor cơ học, review chéo | Codex CLI |
   | Nghiên cứu web, xử lý văn bản hàng loạt | Antigravity CLI |
   | Phản biện phương pháp, suy luận toán | ChatGPT web (`/web-llm`) |
   | Tìm tài liệu diện rộng | Gemini Deep Research (`/web-llm`); chậm, nên gửi sớm và làm việc khác trong lúc chờ |

   - Được phép tự gọi subagent Claude khi có lợi để tránh việc agent chính "quên" nữa, không cần hỏi. Việc nhỏ thì làm thẳng, vì giao việc cũng tốn token.
   - **Tuyệt đối không dùng GPT‑6.3 Astra** (cả Codex CLI lẫn ChatGPT web). Model GPT khác đều được; mặc định là `gpt-6.2-astra`, ghim trong `scripts/codex_model.sh`. Gọi `codex` trực tiếp phải kèm `--model`, vì mặc định của CLI là 6.3 Astra.
   - Kết quả quan trọng cần ít nhất một mô hình **khác họ** với bên làm ra nó kiểm tra lại.
   - Kết quả ngoài lưu ở `docs/external/` và phải được kiểm chứng; session chính chịu trách nhiệm cuối. Cách giao: skill `/delegate`.
   - Không kết thúc giai đoạn khi còn việc đã giao chưa trả kết quả, trừ khi kênh đó bị chặn.
5. Tự quyết định, không hỏi người dùng. Chỉ dừng khi cần tài khoản, tiền, hoặc bị chặn đăng nhập.
6. `docs/PLAN.md` là kế hoạch khởi đầu, không phải ràng buộc: được phép viết lại các giai đoạn sau khi nghiên cứu cho thấy cách tốt hơn (ghi lý do vào DECISIONS.md).
7. **Mặc định chạy trên máy này (GPU `mps`). Chỉ dùng Google Colab Pro khi thật sự cần**: mô hình không vừa bộ nhớ máy, hoặc đo thử một phần nhỏ cho thấy chạy tại máy mất nhiều giờ (mốc gợi ý: trên 3 giờ). Trước đó thử cách nhẹ hơn: dùng lại cache, chỉ tính phần mới, mô hình nhỏ hơn. Khi dùng: ghi lý do và thời gian ước tính vào DECISIONS.md, gộp việc vào ít phiên, chọn GPU nhỏ nhất đủ dùng, xong thì tải kết quả về, `colab stop -s <tên phiên của mình>` và kiểm tra `colab sessions` không còn phiên do mình mở. Tài khoản Colab dùng chung với dự án khác: không tắt phiên lạ. Lệnh: `colab --help` (đã đăng nhập).

## 1. Yêu cầu từ đề (bắt buộc)
- **Input**: chuỗi bài đăng mạng xã hội theo thời gian, mỗi bài có text, timestamp và metadata nếu dataset có; dữ liệu chia thành các khoảng thời gian liên tiếp.
- **Output**: narrative có khả năng nổi bật trong tương lai, kèm xác suất hoặc độ tin cậy, horizon dự đoán (đề gợi ý 3, 7, 14 ngày), và Top‑K nếu được.
- **Pipeline theo đề**: tiền xử lý → embedding → phát hiện narrative → theo dõi narrative theo thời gian → đặc trưng ngữ nghĩa và thời gian → mô hình dự đoán.
- **Kiểm chứng được**: sau khi horizon kết thúc, phải xác định được dự đoán đúng hay sai.
- **Chủ đề và nền tảng dữ liệu tự chọn**: "AI in Education" trong đề chỉ là ví dụ minh họa, không phải phạm vi. Chọn chủ đề, nền tảng, dataset nào giúp đồ án mạnh nhất (đủ dài, đủ dày, có biến động narrative rõ, có thể kiểm chứng), có lý do trong DECISIONS.md.

## 2. Những điểm đề còn bỏ ngỏ — bạn phải tự định nghĩa, có dẫn chứng
"Narrative" là gì, "nổi bật" đo thế nào, tập narrative ứng viên tại thời điểm T, cách xử lý narrative chưa xuất hiện, độ dài cửa sổ, cách đánh giá. Mỗi định nghĩa cần: phát biểu hình thức, lý do, tài liệu tham khảo hoặc lập luận, và phương án đã loại.

## 3. Tài liệu tham khảo
- **Ưu tiên công trình mới, từ 2023 trở đi** (càng gần hiện tại càng tốt), vì phương pháp trong lĩnh vực này thay đổi nhanh.
- Chỉ dùng công trình cũ hơn khi đó là nền tảng không thể thiếu (bài gốc của phương pháp hoặc dataset đang dùng) và ghi rõ lý do; không dựa phần lớn tổng quan vào bài cũ.
- Mỗi trích dẫn phải kiểm tra được bằng DOI/arXiv/link. Không bịa.

## 4. Nguyên tắc không được vi phạm (giảng viên sẽ soi)
- **Không rò rỉ thông tin tương lai**: mọi thứ được học, gom, chuẩn hóa, chọn ngưỡng hay chọn siêu tham số tại thời điểm T chỉ dùng dữ liệu đến T. Có test tự động chứng minh điều này.
- **Đánh giá theo thời gian**: không trộn ngẫu nhiên quá khứ và tương lai; tập test nằm sau tập train.
- **Không chọn gì trên tập test.**
- **Trung thực**: không bịa số. Nếu phương pháp chính không thắng, báo cáo đúng và phân tích vì sao.

## 5. Tiêu chuẩn chất lượng "điểm 10" (cách đạt là do bạn chọn)
- Phương pháp và baseline được chọn **dựa trên tổng quan tài liệu gần đây**, so sánh với các cách làm đã công bố cho bài toán gần nhất.
- Có nhiều baseline hợp lý, từ đơn giản tới mạnh, và mô hình chính được so sánh công bằng với chúng.
- Kết quả có độ bất định (khoảng tin cậy hoặc kiểm định thống kê), xét nhiều horizon.
- Có ablation chứng minh giá trị của thành phần ngữ nghĩa so với chỉ dùng thời gian (luận điểm của tên đề tài).
- Có kiểm tra chất lượng và độ ổn định của narrative tìm được, phân tích lỗi, case study trên dữ liệu thật.
- Chạy lại được từ đầu bằng một lệnh, seed cố định, phiên bản thư viện khóa.
- Demo tương tác cho thấy Top‑K, xác suất, horizon và "dự đoán so với thực tế".
- Báo cáo dạng bài báo (tiếng Việt), slide, bộ câu hỏi vấn đáp kèm trả lời.
- Đạo đức dữ liệu: ẩn danh người dùng, ghi rõ nguồn và điều khoản dữ liệu.

## 6. Quy ước repo (để các agent và session phối hợp được)
- Code chính trong `src/narrativecast/`, test trong `tests/`, cấu hình trong `configs/`, kết quả trong `reports/` (bảng `reports/tables/`, hình `reports/figures/`).
- Dữ liệu trong `data/`, log trong `logs/`, không commit.
- Mọi quyết định vào `docs/DECISIONS.md`; bàn giao vào `docs/HANDOFF.md`.
- Không đưa API key vào repo; không gửi dữ liệu cá nhân ra dịch vụ ngoài.
- Commit nhỏ sau mỗi bước có ý nghĩa.
- Chỉ đọc và ghi trong thư mục dự án này. Các thư mục cạnh bên như `narrativecast-10diem`, `narrativecast-moi` là dự án riêng, có thể có agent khác đang chạy: không đọc, không sửa, không dừng tiến trình hay phiên Colab của chúng.

## Compact instructions
Khi compact, giữ: giai đoạn hiện tại, quyết định đã chốt, lệnh đang chạy, file đã sửa, lỗi chưa giải quyết. Bỏ: output log, nội dung file đã đọc.
