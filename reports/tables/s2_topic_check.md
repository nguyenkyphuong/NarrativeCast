# S2 — Bộ phân loại học khái niệm hay chỉ bắt từ khóa?

Sinh bởi `python -m narrativecast.data.topic_check report`. 900 bài eval4, nhân trọng số về tập ứng viên, KTC 95% bootstrap phân tầng. Chấm lại khớp quyết định đã lưu: 100.0% số bài.

| Cách chấm | AUC | AP | AUC, bài có đủ cả hai nhóm từ khóa |
|---|---|---|---|
| Bộ lọc, văn bản nguyên vẹn | 0,960 (0,946–0,975) | 0,916 (0,893–0,940) | 0,949 (0,921–0,976) |
| Bộ lọc, xáo trộn thứ tự từ | 0,916 (0,897–0,936) | 0,807 (0,766–0,848) | 0,906 (0,866–0,941) |
| Bộ lọc, bỏ bài cha và tiêu đề | 0,905 (0,883–0,929) | 0,830 (0,800–0,865) | 0,931 (0,898–0,960) |
| Bộ lọc, che tên AI | 0,948 (0,931–0,965) | 0,895 (0,871–0,921) | 0,943 (0,912–0,971) |
| TF-IDF + hồi quy logistic (cùng nhãn) | 0,884 (0,860–0,908) | 0,733 (0,687–0,783) | 0,889 (0,849–0,931) |
| Luật từ khóa: lời tác giả có cả từ AI và từ lập trình | 0,668 (0,636–0,702) | 0,367 (0,330–0,407) | 0,500 (0,500–0,500) |

Chỉ 425 bài không bị cắt, nơi hai bản chắc chắn cùng bộ từ: AP nguyên vẹn 0,909 (0,875–0,943), xáo thứ tự từ 0,805 (0,745–0,861).

Bộ lọc trừ TF-IDF, AUC: KTC 95% ghép cặp +0.054 đến +0.098.

Bộ lọc trừ TF-IDF, AP: KTC 95% ghép cặp +0.137 đến +0.229.

Tỉ lệ đúng chủ đề trong tập ứng viên (AP của đoán bừa): 0.244.

| Nhóm bài | Số bài | Precision | Recall | AUC |
|---|---|---|---|---|
| Thread chưa có trong nhãn quá khứ | 899 | 0.89 (300 bài) | 0.77 | 0.96 |
| Thread đã có | 1 | – | – | – |
| 2023-04 | 141 | 0.79 (43 bài) | 0.86 | 0.97 |
| 2023-07 | 130 | 0.89 (35 bài) | 0.67 | 0.95 |
| 2024-01 | 147 | 0.91 (35 bài) | 0.81 | 0.96 |
| 2024-07 | 168 | 0.89 (62 bài) | 0.91 | 0.99 |
| 2025-01 | 314 | 0.92 (125 bài) | 0.71 | 0.95 |

| Bài đúng chủ đề | Số bài | Độ dài trung vị | Lời tác giả có từ AI |
|---|---|---|---|
| được giữ | 267 | 312 ký tự | 73% |
| bị bỏ sót | 43 | 233 ký tự | 44% |

Cặp tối thiểu (12 cặp câu tự soạn, cùng từ khóa, khác nghĩa; mô hình kỳ 01/2025): bộ lọc cho câu đúng chủ đề điểm cao hơn ở 12/12 cặp, TF-IDF 11/12.

| Đúng chủ đề | Xác suất | Ngoài chủ đề | Xác suất |
|---|---|---|---|
| I use ChatGPT to write most of my Python code now. | 0.97 | I use Python code to call ChatGPT and summarize customer emails. | 0.08 |
| Our developers let the LLM fix bugs in our codebase. | 0.97 | Our developers fix bugs in our LLM inference codebase. | 0.10 |
| The AI wrote the software and the engineers only review it. | 0.93 | The engineers wrote the AI software that detects tumors in scans. | 0.04 |
| Copilot suggests code that has subtle bugs, so I turned it off. | 0.97 | The Copilot button in Windows has subtle bugs, so I turned it off. | 0.80 |
| Junior programmers will lose their jobs because AI can code. | 0.97 | Illustrators will lose their jobs because AI can draw, say programmers. | 0.77 |
| GPT-4 refactored my whole repository in one afternoon. | 0.93 | I cloned the GPT-4 evaluation repository in one afternoon. | 0.05 |
| I learned programming faster by asking an LLM to explain code. | 0.97 | I learned how an LLM works by reading its training code. | 0.04 |
| Maintainers are banning AI generated pull requests. | 0.94 | Maintainers merged a pull request adding GPU support to the AI library. | 0.03 |
| Is code written by an LLM covered by the GPL? | 0.96 | Is the code of this LLM runtime covered by the GPL? | 0.06 |
| Using AI to write unit tests saves our team hours. | 0.96 | Writing unit tests for our AI chatbot costs our team hours. | 0.77 |
| Language models are good at boilerplate code but bad at architecture. | 0.91 | Language models are good at poems but bad at facts, says a software engineer. | 0.03 |
| I asked the chatbot to debug my SQL script and it found the error. | 0.95 | I asked the developers to debug the support chatbot and they found the error. | 0.09 |
