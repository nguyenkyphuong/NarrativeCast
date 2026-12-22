# S2 — Bộ phân loại học khái niệm hay chỉ bắt từ khóa?

Sinh bởi `python -m narrativecast.data.topic_check`. 500 bài eval3, nhân trọng số về tập ứng viên, KTC 95% bootstrap phân tầng. Chấm lại khớp quyết định đã lưu: 100.0% số bài.

| Cách chấm | AUC | AP | AUC, bài có đủ cả hai nhóm từ khóa |
|---|---|---|---|
| Bộ lọc, văn bản nguyên vẹn | 0,898 (0,859–0,935) | 0,809 (0,759–0,860) | 0,940 (0,893–0,979) |
| Bộ lọc, xáo trộn thứ tự từ | 0,849 (0,803–0,895) | 0,738 (0,678–0,801) | 0,887 (0,819–0,944) |
| Bộ lọc, bỏ bài cha và tiêu đề | 0,842 (0,795–0,888) | 0,740 (0,677–0,801) | 0,928 (0,877–0,972) |
| Bộ lọc, che tên AI | 0,864 (0,818–0,908) | 0,743 (0,683–0,806) | 0,898 (0,837–0,949) |
| TF-IDF + hồi quy logistic (cùng nhãn) | 0,894 (0,856–0,927) | 0,778 (0,714–0,843) | 0,930 (0,883–0,970) |
| Luật từ khóa: lời tác giả có cả từ AI và từ lập trình | 0,650 (0,603–0,698) | 0,378 (0,316–0,446) | 0,500 (0,500–0,500) |

Bộ lọc trừ TF-IDF, AUC: KTC 95% ghép cặp -0.033 đến +0.043.

Bộ lọc trừ TF-IDF, AP: KTC 95% ghép cặp -0.031 đến +0.094.

Tỉ lệ đúng chủ đề trong tập ứng viên (AP của đoán bừa): 0.273.

| Nhóm bài | Số bài | Precision | Recall | AUC |
|---|---|---|---|---|
| Thread chưa có trong nhãn quá khứ | 498 | 0.91 (200 bài) | 0.38 | 0.90 |
| Thread đã có | 2 | – | – | – |
| 2023-04 | 65 | 0.79 (28 bài) | 0.52 | 0.95 |
| 2023-07 | 96 | 0.95 (37 bài) | 0.43 | 0.93 |
| 2024-01 | 79 | 0.94 (32 bài) | 0.60 | 0.93 |
| 2024-07 | 107 | 0.87 (47 bài) | 0.40 | 0.85 |
| 2025-01 | 153 | 0.95 (56 bài) | 0.27 | 0.90 |

| Bài đúng chủ đề | Số bài | Độ dài trung vị | Lời tác giả có từ AI |
|---|---|---|---|
| được giữ | 181 | 366 ký tự | 78% |
| bị bỏ sót | 57 | 236 ký tự | 53% |

Cặp tối thiểu (12 cặp câu tự soạn, cùng từ khóa, khác nghĩa; mô hình kỳ 01/2025): bộ lọc cho câu đúng chủ đề điểm cao hơn ở 12/12 cặp, TF-IDF 12/12.

| Đúng chủ đề | Xác suất | Ngoài chủ đề | Xác suất |
|---|---|---|---|
| I use ChatGPT to write most of my Python code now. | 0.90 | I use Python code to call ChatGPT and summarize customer emails. | 0.15 |
| Our developers let the LLM fix bugs in our codebase. | 0.83 | Our developers fix bugs in our LLM inference codebase. | 0.73 |
| The AI wrote the software and the engineers only review it. | 0.61 | The engineers wrote the AI software that detects tumors in scans. | 0.04 |
| Copilot suggests code that has subtle bugs, so I turned it off. | 0.84 | The Copilot button in Windows has subtle bugs, so I turned it off. | 0.72 |
| Junior programmers will lose their jobs because AI can code. | 0.88 | Illustrators will lose their jobs because AI can draw, say programmers. | 0.43 |
| GPT-4 refactored my whole repository in one afternoon. | 0.56 | I cloned the GPT-4 evaluation repository in one afternoon. | 0.44 |
| I learned programming faster by asking an LLM to explain code. | 0.84 | I learned how an LLM works by reading its training code. | 0.06 |
| Maintainers are banning AI generated pull requests. | 0.62 | Maintainers merged a pull request adding GPU support to the AI library. | 0.07 |
| Is code written by an LLM covered by the GPL? | 0.87 | Is the code of this LLM runtime covered by the GPL? | 0.60 |
| Using AI to write unit tests saves our team hours. | 0.89 | Writing unit tests for our AI chatbot costs our team hours. | 0.68 |
| Language models are good at boilerplate code but bad at architecture. | 0.43 | Language models are good at poems but bad at facts, says a software engineer. | 0.00 |
| I asked the chatbot to debug my SQL script and it found the error. | 0.75 | I asked the developers to debug the support chatbot and they found the error. | 0.15 |
