# S2 — Bộ phân loại học khái niệm hay chỉ bắt từ khóa?

Sinh bởi `python -m narrativecast.data.topic_check report`. 1.200 bài eval5, nhân về tập ứng viên, KTC 95% bootstrap phân tầng. Chấm lại khớp quyết định đã lưu: 100.0% số bài.

| Cách chấm | AUC | AP | AUC, bài có đủ cả hai nhóm từ khóa |
|---|---|---|---|
| Bộ lọc, văn bản nguyên vẹn | 0,977 (0,967–0,985) | 0,912 (0,883–0,938) | 0,978 (0,963–0,991) |
| Bộ lọc, xáo trộn thứ tự từ | 0,939 (0,923–0,954) | 0,808 (0,765–0,844) | 0,930 (0,898–0,958) |
| Bộ lọc, bỏ bài cha và tiêu đề | 0,917 (0,892–0,938) | 0,801 (0,765–0,839) | 0,964 (0,943–0,983) |
| Bộ lọc, che tên AI | 0,964 (0,949–0,975) | 0,874 (0,838–0,906) | 0,954 (0,933–0,973) |
| TF-IDF + hồi quy logistic (cùng nhãn) | 0,927 (0,908–0,944) | 0,752 (0,695–0,809) | 0,923 (0,891–0,951) |
| Luật từ khóa: lời tác giả có cả từ AI và từ lập trình | 0,667 (0,640–0,695) | 0,308 (0,276–0,343) | 0,500 (0,500–0,500) |

Chỉ 593 bài không bị cắt, nơi hai bản chắc chắn cùng bộ từ: AP nguyên vẹn 0,914 (0,870–0,954), xáo thứ tự từ 0,799 (0,738–0,858).

Bộ lọc trừ TF-IDF, AUC: KTC 95% ghép cặp +0.035 đến +0.067.

Bộ lọc trừ TF-IDF, AP: KTC 95% ghép cặp +0.104 đến +0.217.

Tỉ lệ đúng chủ đề trong tập ứng viên (AP của đoán bừa): 0.181.

| Nhóm bài | Số bài | Precision | Recall | AUC |
|---|---|---|---|---|
| Thread chưa có trong nhãn quá khứ | 1199 | 0.87 (399 bài) | 0.79 | 0.98 |
| Thread đã có | 1 | – | – | – |
| 2023-04 | 174 | 0.80 (51 bài) | 0.76 | 0.95 |
| 2023-07 | 215 | 0.90 (60 bài) | 0.84 | 0.99 |
| 2024-01 | 177 | 0.83 (54 bài) | 0.78 | 0.98 |
| 2024-07 | 215 | 0.81 (59 bài) | 0.73 | 0.98 |
| 2025-01 | 419 | 0.90 (176 bài) | 0.80 | 0.98 |

| Bài đúng chủ đề | Số bài | Độ dài trung vị | Lời tác giả có từ AI |
|---|---|---|---|
| được giữ | 346 | 318 ký tự | 71% |
| bị bỏ sót | 37 | 138 ký tự | 27% |

Cặp tối thiểu (12 cặp câu tự soạn, cùng từ khóa, khác nghĩa; mô hình kỳ 01/2025): bộ lọc cho câu đúng chủ đề điểm cao hơn ở 12/12 cặp, TF-IDF 12/12.

| Đúng chủ đề | Xác suất | Ngoài chủ đề | Xác suất |
|---|---|---|---|
| I use ChatGPT to write most of my Python code now. | 0.97 | I use Python code to call ChatGPT and summarize customer emails. | 0.02 |
| Our developers let the LLM fix bugs in our codebase. | 0.97 | Our developers fix bugs in our LLM inference codebase. | 0.07 |
| The AI wrote the software and the engineers only review it. | 0.94 | The engineers wrote the AI software that detects tumors in scans. | 0.02 |
| Copilot suggests code that has subtle bugs, so I turned it off. | 0.97 | The Copilot button in Windows has subtle bugs, so I turned it off. | 0.16 |
| Junior programmers will lose their jobs because AI can code. | 0.97 | Illustrators will lose their jobs because AI can draw, say programmers. | 0.32 |
| GPT-4 refactored my whole repository in one afternoon. | 0.95 | I cloned the GPT-4 evaluation repository in one afternoon. | 0.03 |
| I learned programming faster by asking an LLM to explain code. | 0.96 | I learned how an LLM works by reading its training code. | 0.02 |
| Maintainers are banning AI generated pull requests. | 0.93 | Maintainers merged a pull request adding GPU support to the AI library. | 0.02 |
| Is code written by an LLM covered by the GPL? | 0.94 | Is the code of this LLM runtime covered by the GPL? | 0.04 |
| Using AI to write unit tests saves our team hours. | 0.96 | Writing unit tests for our AI chatbot costs our team hours. | 0.12 |
| Language models are good at boilerplate code but bad at architecture. | 0.95 | Language models are good at poems but bad at facts, says a software engineer. | 0.02 |
| I asked the chatbot to debug my SQL script and it found the error. | 0.96 | I asked the developers to debug the support chatbot and they found the error. | 0.03 |
