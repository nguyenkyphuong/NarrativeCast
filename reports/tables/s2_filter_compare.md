# S2 — So các bộ lọc chủ đề

Sinh bởi `python -m narrativecast.data.topic_compare`. Học nhãn trước kỳ, chấm nhãn của kỳ kế tiếp; 4,827 bài 04/2023–06/2025 có trọng số; KTC 95% bootstrap theo thread, ghép cặp với bộ lọc đầu tiên (`cũ`) và với bộ được chọn.

| Bộ lọc | AP | Hơn cũ (KTC AP) | Hơn bộ chọn (KTC AP) | Recall ở precision 0,85 / 0,90 | Precision / recall ở ngưỡng |
|---|---|---|---|---|---|
| Bộ lọc đầu tiên (nhãn cũ, ngưỡng 0,752) | 0,790 | – | -0,132 đến -0,090 | 0,51 / 0,40 | 0,882 / 0,445 |
| TF-IDF | 0,750 | -0,068 đến -0,013 | -0,181 đến -0,129 | 0,47 / 0,30 | 0,781 / 0,538 |
| MiniLM | 0,797 | -0,013 đến +0,027 | -0,130 đến -0,083 | 0,53 / 0,39 | 0,744 / 0,685 |
| DistilRoBERTa | 0,839 | +0,031 đến +0,067 | -0,082 đến -0,043 | 0,67 / 0,55 | 0,807 / 0,698 |
| DeBERTa-v3-base | 0,852 | +0,040 đến +0,083 | -0,066 đến -0,034 | 0,63 / 0,54 | 0,810 / 0,719 |
| MPNet | 0,866 | +0,055 đến +0,096 | -0,053 đến -0,023 | 0,69 / 0,64 | 0,790 / 0,781 |
| RoBERTa-large | 0,880 | +0,062 đến +0,114 | -0,034 đến -0,011 | 0,69 / 0,63 | 0,797 / 0,787 |
| RoBERTa-large + TF-IDF | 0,885 | +0,069 đến +0,118 | -0,026 đến -0,010 | 0,71 / 0,65 | 0,800 / 0,781 |
| MPNet + RoBERTa-large + TF-IDF | 0,893 | +0,081 đến +0,124 | -0,017 đến -0,004 | 0,73 / 0,69 | 0,813 / 0,773 |
| DeBERTa-v3-base + MPNet + RoBERTa-large + TF-IDF | 0,895 | +0,084 đến +0,125 | -0,013 đến -0,003 | 0,74 / 0,69 | 0,812 / 0,776 |
| DeBERTa-v3-large | 0,888 | +0,071 đến +0,124 | -0,024 đến -0,003 | 0,77 / 0,70 | 0,797 / 0,811 |
| **DeBERTa-v3-large + MPNet + RoBERTa-large + TF-IDF (chọn)** | 0,903 | +0,090 đến +0,132 | – | 0,76 / 0,69 | 0,811 / 0,790 |
