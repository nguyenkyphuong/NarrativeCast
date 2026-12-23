# S2 — So các bộ lọc chủ đề

Sinh bởi `python -m narrativecast.data.topic_compare`. Học nhãn trước kỳ, chấm nhãn của kỳ kế tiếp; 4,827 bài 04/2023–06/2025 có trọng số; KTC 95% bootstrap theo thread, ghép cặp với bộ lọc đầu tiên.

| Bộ lọc | AP | KTC của chênh AP | Recall ở precision 0,85 / 0,90 | Precision / recall ở ngưỡng |
|---|---|---|---|---|
| Bộ lọc đầu tiên (nhãn cũ, ngưỡng 0,752) | 0,790 | – | 0,51 / 0,40 | 0,882 / 0,445 |
| TF-IDF | 0,750 | -0,068 đến -0,013 | 0,47 / 0,30 | 0,781 / 0,538 |
| MiniLM | 0,797 | -0,013 đến +0,027 | 0,53 / 0,39 | 0,744 / 0,685 |
| DistilRoBERTa | 0,839 | +0,031 đến +0,067 | 0,67 / 0,55 | 0,807 / 0,698 |
| DeBERTa-v3-base | 0,852 | +0,040 đến +0,083 | 0,63 / 0,54 | 0,810 / 0,719 |
| MPNet | 0,866 | +0,055 đến +0,096 | 0,69 / 0,64 | 0,790 / 0,781 |
| RoBERTa-large | 0,880 | +0,062 đến +0,114 | 0,69 / 0,63 | 0,797 / 0,787 |
| RoBERTa-large + TF-IDF | 0,885 | +0,069 đến +0,118 | 0,71 / 0,65 | 0,800 / 0,781 |
| **MPNet + RoBERTa-large + TF-IDF (chọn)** | 0,893 | +0,081 đến +0,124 | 0,73 / 0,69 | 0,813 / 0,773 |
| DeBERTa + MPNet + RoBERTa-large + TF-IDF | 0,895 | +0,084 đến +0,125 | 0,74 / 0,69 | 0,812 / 0,776 |
