# S2 — So các bộ lọc chủ đề

Sinh bởi `python -m narrativecast.data.topic_compare`. Học nhãn trước kỳ, chấm nhãn của kỳ kế tiếp; 4,827 bài 04/2023–06/2025 có trọng số; KTC 95% bootstrap theo thread, ghép cặp với bộ lọc đầu tiên (`cũ`) và với bộ được chọn.

| Bộ lọc | AP | Hơn cũ (KTC AP) | Hơn bộ chọn (KTC AP) | Recall ở precision 0,85 / 0,90 | Precision / recall ở ngưỡng |
|---|---|---|---|---|---|
| Bộ lọc đầu tiên (nhãn cũ, ngưỡng 0,752) | 0,791 | – | -0,133 đến -0,091 | 0,51 / 0,40 | 0,882 / 0,444 |
| TF-IDF | 0,751 | -0,068 đến -0,013 | -0,181 đến -0,129 | 0,48 / 0,30 | 0,781 / 0,539 |
| MiniLM | 0,798 | -0,012 đến +0,027 | -0,129 đến -0,083 | 0,53 / 0,40 | 0,740 / 0,687 |
| DistilRoBERTa | 0,840 | +0,032 đến +0,067 | -0,082 đến -0,043 | 0,67 / 0,56 | 0,808 / 0,701 |
| DeBERTa-v3-base | 0,853 | +0,040 đến +0,084 | -0,067 đến -0,034 | 0,64 / 0,54 | 0,809 / 0,720 |
| MPNet | 0,867 | +0,055 đến +0,097 | -0,052 đến -0,023 | 0,69 / 0,64 | 0,791 / 0,781 |
| RoBERTa-large | 0,882 | +0,063 đến +0,115 | -0,034 đến -0,011 | 0,69 / 0,63 | 0,798 / 0,787 |
| RoBERTa-large + TF-IDF | 0,886 | +0,070 đến +0,118 | -0,026 đến -0,010 | 0,71 / 0,65 | 0,801 / 0,782 |
| MPNet + RoBERTa-large + TF-IDF | 0,893 | +0,081 đến +0,124 | -0,017 đến -0,004 | 0,73 / 0,69 | 0,814 / 0,780 |
| DeBERTa-v3-base + MPNet + RoBERTa-large + TF-IDF | 0,896 | +0,084 đến +0,125 | -0,014 đến -0,003 | 0,74 / 0,69 | 0,812 / 0,776 |
| DeBERTa-v3-large | 0,890 | +0,072 đến +0,125 | -0,023 đến -0,003 | 0,77 / 0,70 | 0,797 / 0,813 |
| **DeBERTa-v3-large + MPNet + RoBERTa-large + TF-IDF (chọn)** | 0,904 | +0,091 đến +0,133 | – | 0,76 / 0,69 | 0,811 / 0,791 |
