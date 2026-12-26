# S1 — Tổng quan tài liệu

Cập nhật 2026-12-21. BibTeX: `reports/refs.bib` (lấy tự động từ arXiv, doi.org và ACL Anthology).

**Cách kiểm chứng.** Mỗi công trình dưới đây được đối chiếu tiêu đề và tác giả với API arXiv, doi.org hoặc trang của hội nghị. Cột "Đọc" ghi mức độ đọc thật:
**P** = đọc các phần phương pháp/kết quả trong toàn văn; **A** = chỉ đọc tóm tắt; **M** = chỉ xác minh siêu dữ liệu.
Các khẳng định bên dưới không vượt quá mức đã đọc. Trước khi viết báo cáo (S9), mọi bài được dùng làm luận cứ chính phải lên mức P.

## 1. Công trình gần đề tài nhất

| Công trình | Đọc | Họ làm gì | Khác NarrativeCast ở đâu | Dùng được gì |
|---|---|---|---|---|
| Zve và cs. 2026, *Predicting Emerging Topics from Outliers* (Findings AACL-IJCNLP 2026), [2609.29183](https://arxiv.org/abs/2609.29183) | P | Dự đoán bài báo đang là outlier có trở thành thành viên sáng lập của topic mới không. Nhãn từ quỹ đạo về sau, đặc trưng chỉ tại lúc đăng. XGBoost F1 0,912/0,969 khi cross-validation, còn 0,762/0,800 khi đánh giá theo thời gian | Đơn vị là **bài báo**, không phải narrative; hai tập tin tức tiếng Pháp nhỏ (1.616 và 2.445 bài, 2–3 tháng); không có xác suất theo horizon | Mẫu thiết kế "nhãn từ tương lai, đặc trưng từ quá khứ"; bằng chứng cross-validation **thổi phồng** kết quả; đặc trưng hình học ngữ nghĩa mạnh nhất trong bài toán của họ |
| La Gatta và cs. 2026, *DEEP* (AAAI-26, IAAI), [10.1609/aaai.v40i47.41469](https://doi.org/10.1609/aaai.v40i47.41469) | P | Dự báo khối lượng và cảm xúc của một phong trào (#MeToo) trên Reddit và báo chí bằng time-series transformer; nhãn tăng/giảm khi vượt μ ± 2σ của 28 ngày | Chủ đề **biết trước**, không phát hiện narrative; phần đã đọc không so với baseline đơn giản; dùng cả sự kiện do người dự kiến | Tiền lệ cho cửa sổ lịch sử 28 ngày, horizon 7 ngày, và nhãn tương đối với lịch sử |
| Boutaleb và cs. 2024, *BERTrend* (FuturED @ EMNLP), [2411.05930](https://arxiv.org/abs/2411.05930) | P | BERTopic theo lát thời gian, gộp topic theo cosine, "độ phổ biến" có suy giảm mũ, chia noise/weak/strong theo phân vị 10 và 50 | **Phát hiện** trạng thái hiện tại, không cho xác suất tương lai | Baseline trực tiếp: chuyển điểm phổ biến và độ dốc thành điểm xếp hạng |
| Gerard và cs. 2025, *Cross-Platform Narrative Prediction*, [2510.09464](https://arxiv.org/abs/2510.09464) | P (một phần) | 5,7 triệu bài trên 4 nền tảng; dự đoán narrative có xuất hiện ở nền tảng khác không, dựa trên mạng người dùng cùng tham gia narrative | "Nổi lên" nghĩa là **xuất hiện ở nền tảng khác**, không phải trở nên nổi bật | Định nghĩa narrative ở mức mệnh đề (claim); gợi ý đặc trưng lan tỏa qua tác giả |
| Farr và cs. 2026, *Temporal Narrative Monitoring*, [2603.17617](https://arxiv.org/abs/2603.17617) | P | Embedding + HDBSCAN + nối cụm giữa các cửa sổ khi cosine tâm cụm > 0,85, trong một sự kiện khủng hoảng | Theo dõi, **không dự báo** | Khung phát hiện và theo dõi; khái niệm danh tính narrative bền vững |
| Xu và cs. 2025, *BuzzProphet* (CIKM), [2510.08481](https://arxiv.org/abs/2510.08481) | A | LLM viết lập luận, bộ hồi quy dùng làm đặc trưng để dự báo độ phổ biến hashtag; RMSE giảm tối đa 2,8% | Mức hashtag; LLM có thể đã biết kết cục | Mức cải thiện từ ngữ nghĩa trong công trình đã công bố cũng khá nhỏ |
| Wu và cs. 2025, *Predicting emerging trends* (PeerJ CS), [10.7717/peerj-cs.3245](https://doi.org/10.7717/peerj-cs.3245) | M | So sánh nhiều mô hình học máy cho độ phổ biến topic | Trang chặn truy cập tự động nên chưa đọc | Chỉ dẫn là liên quan, **không dùng làm luận cứ** cho tới khi đọc được |
| Karumuri và cs. 2026, [2610.35628](https://arxiv.org/abs/2610.35628) | A | Dự đoán liên kết mới ngày hôm sau trong mạng narrative | Đơn vị là cạnh trong đồ thị | Baseline đơn giản (preferential attachment) đứng đầu: phải so với baseline đơn giản |
| Gracia 2026, *Sealed bets*, [2610.34245](https://arxiv.org/abs/2610.34245) | A | Giao thức chấm hệ thống phát hiện topic mới: đóng băng ngày, tập ứng viên, luật phán quyết và phép so với ngẫu nhiên trước khi biết kết quả | Lĩnh vực nghiên cứu, horizon nhiều năm | Mẫu cho "phiếu dự đoán niêm phong" trong demo và đánh giá |

## 2. Narrative là gì, khác topic thế nào

| Công trình | Đọc | Điểm chính | Dùng được gì |
|---|---|---|---|
| Piskorski và cs. 2025, *SemEval-2025 Task 10*, [bài](https://aclanthology.org/2025.semeval-1.331/) | M | Nhiệm vụ chung về phân loại narrative và narrative con trong tin tức nhiều ngôn ngữ | Bằng chứng cộng đồng coi narrative là tầng mịn hơn topic |
| Upravitelev và cs. 2026, [2609.11128](https://arxiv.org/abs/2609.11128) | A | Narrative là khuôn diễn giải lặp lại gom nhiều văn bản; khung đánh giá 3 tầng cho việc tự khám phá nhãn narrative | Cách đánh giá khi không có danh mục chuẩn |
| Chua và cs. 2026, [2609.37408](https://arxiv.org/abs/2609.37408) | A | Biểu diễn narrative bằng cặp (thực thể, đánh giá) vì embedding chỉ bắt nghĩa bề mặt | Ủng hộ định nghĩa có **lập trường** |
| Ghafouri và cs. 2024 (EMNLP), [bài](https://aclanthology.org/2024.emnlp-main.1171/) | M | Sentence transformer nhận biết lập trường ("I love/hate pineapple on pizza") | Rủi ro: hai ý trái ngược nằm chung cụm |
| Fraile-Hernández và cs. 2026, [2609.17310](https://arxiv.org/abs/2609.17310) | A | LLM nhận diện narrative zero-shot tốt hơn khi có mô tả do người viết; mô tả tự sinh thường làm giảm độ chính xác | Mô tả narrative do LLM sinh phải được kiểm tra |
| Hanley và cs. 2025 (USENIX Security), [2501.09102](https://arxiv.org/abs/2501.09102) | A | Theo dõi 146 nghìn câu chuyện tin tức kèm lập trường qua hơn 4.000 trang | Tiền lệ ghép "nội dung + lập trường" ở quy mô lớn |
| Gerard và cs. 2024 (ICWSM 2025), [2409.07684](https://arxiv.org/abs/2409.07684); Zhao và cs. 2023, [2307.08541](https://arxiv.org/abs/2307.08541) | A | Tiến hóa narrative trên Telegram; phát hiện chuyển dịch narrative trên Twitter | Narrative thay đổi theo thời gian, cần định danh thích nghi |
| Lam và cs. 2024, *LLooM* (CHI), [2404.12259](https://arxiv.org/abs/2404.12259); Pham và cs. 2024, *TopicGPT* (NAACL), [2311.01449](https://arxiv.org/abs/2311.01449) | A | LLM sinh khái niệm có tiêu chí thu nhận rõ ràng | Mỗi narrative cần câu mệnh đề và tiêu chí, không phải túi từ khóa |
| Norambuena và cs. 2023 (ACM CSUR), [2302.08351](https://arxiv.org/abs/2302.08351); Santana và cs. 2023, [10.1007/s10462-022-10338-7](https://doi.org/10.1007/s10462-022-10338-7) | A / M | Hai tổng quan về trích xuất narrative | Bối cảnh lý thuyết |
| *Nền tảng*: Piper và cs. 2021 (EMNLP), [bài](https://doi.org/10.18653/v1/2021.emnlp-main.26) | M | Lý thuyết narrative cho NLP | Giữ vì là gốc của cách phân biệt narrative trong NLP |

## 3. Phát hiện và theo dõi theo thời gian

| Công trình | Đọc | Điểm chính | Dùng được gì |
|---|---|---|---|
| Oliveira & Figueira 2026, *BERTilda* (ECML PKDD), [2608.18101](https://arxiv.org/abs/2608.18101) | P (một phần) | Nối topic bằng độ tương đồng (≥ 0,70) **và** độ phủ tài liệu hai chiều (≥ 0,30); nhận ra tách/nhập. Precision vòng đời 0,775, so với 0,571 khi chỉ dùng độ tương đồng | Luật tách/nhập cho kho narrative; ablation khâu theo dõi |
| Granese và cs. 2025, *StreamETM* (ECML PKDD), [2504.07711](https://arxiv.org/abs/2504.07711); James và cs. 2025, *CoNTM*, [2508.15612](https://arxiv.org/abs/2508.15612) | A | Mô hình topic trực tuyến: gộp bằng optimal transport; học liên tục có trí nhớ dài hạn | Ủng hộ kho bền vững, cập nhật bằng dữ liệu quá khứ |
| Zve và cs. 2025, 2026, [2509.22030](https://arxiv.org/abs/2509.22030), [2603.18358](https://arxiv.org/abs/2603.18358) | A | Outlier có thể là tín hiệu sớm của topic mới | Giữ vùng "chưa khớp" làm tín hiệu yếu |
| Rahimi và cs. 2023, *ANTM*, [2302.01501](https://arxiv.org/abs/2302.01501) | A | Cửa sổ trượt chồng lấp để căn chỉnh cụm | Lý do dùng cửa sổ chồng lấp |
| James và cs. 2023, [2309.08627](https://arxiv.org/abs/2309.08627); Onah và cs. 2025, [2508.00710](https://arxiv.org/abs/2508.00710) | A | Độ đo chất lượng và tính nhất quán theo thời gian của topic | Bộ chỉ số chất lượng ở S4 |
| Stammbach và cs. 2023 (EMNLP), [2305.12152](https://arxiv.org/abs/2305.12152); Li và cs. 2025 (ACL), [2502.14748](https://arxiv.org/abs/2502.14748) | A | LLM chấm topic tương quan với người tốt hơn chỉ số tự động; nhưng LLM hay sinh nhãn quá chung chung | Dùng LLM chấm, kèm kiểm tra chéo |
| *Nền tảng*: Grootendorst 2022, *BERTopic*, [2203.05794](https://arxiv.org/abs/2203.05794) | M | Embedding + gom cụm + c-TF-IDF | Gốc của họ phương pháp đang dùng |

## 4. Mô hình dự báo

| Công trình | Đọc | Điểm chính | Hệ quả |
|---|---|---|---|
| Hollmann và cs. 2025 (*Nature*), [10.1038/s41586-024-08328-6](https://doi.org/10.1038/s41586-024-08328-6); Grinsztajn và cs. 2025, *TabPFN-2.5*, [2511.08667](https://arxiv.org/abs/2511.08667) | M / A | Mô hình nền cho bảng cỡ nhỏ và vừa | Baseline mạnh hợp cỡ dữ liệu của ta |
| Hoo và cs. 2025, *TabPFN-TS*, [2501.02945](https://arxiv.org/abs/2501.02945) | A | Coi dự báo là bài toán bảng | Ủng hộ khung (narrative, T) → đặc trưng → xác suất |
| Ansari và cs. 2025, 2026, *Chronos-2*, [2510.15821](https://arxiv.org/abs/2510.15821), [2610.41956](https://arxiv.org/abs/2610.41956) | A | Dự báo zero-shot đa biến, có biến đồng hành | Baseline chuỗi thời gian hiện đại |
| Adler và cs. 2026 (ICLR), [2510.16060](https://arxiv.org/abs/2510.16060); Michael và cs. 2026 (ADBIS), [2609.25788](https://arxiv.org/abs/2609.25788) | A | Hiệu chuẩn của mô hình nền chuỗi thời gian: bài đầu thấy tốt, bài sau thấy đánh đổi | Phải tự kiểm tra hiệu chuẩn |
| Tan và cs. 2024 (NeurIPS), [2406.16964](https://arxiv.org/abs/2406.16964) | A | Bỏ LLM khỏi bộ dự báo chuỗi thường không làm kém đi | Không dùng LLM để dự báo số |
| Brigato và cs. 2025 (TMLR), [2502.14045](https://arxiv.org/abs/2502.14045); Shchur và cs. 2025, *fev-bench*, [2509.26468](https://arxiv.org/abs/2509.26468) | A | Thay đổi nhỏ trong thiết lập làm đổi bảng xếp hạng; cần khoảng tin cậy bootstrap | Mọi so sánh phải có độ bất định |
| **Utushkin & D'yakonov 2026** (poster ở workshop của NeurIPS 2026, mới đọc tóm tắt), [trang bài](https://neurips.cc/virtual/2026/poster/175143) | A | Xếp hạng 20 nghìn mục mới theo tương tác 1/3/7 ngày tới: không mô hình nền chuỗi thời gian nào hơn cách lấy số đếm gần nhất quá 0,003 NDCG@100 ở đầu bảng; ngoài top-100 vẫn có cải thiện nhỏ | "Mức hiện tại" là baseline rất khó thắng; loại narrative đang nổi bật khỏi ứng viên |
| Upadhyay 2026, [2611.12141](https://arxiv.org/abs/2611.12141) | A | Đánh giá đăng ký trước, tập mù mở một lần: 0/160 ô thắng dự báo "không đổi"; luật quay về trung bình tầm thường vẫn tạo ra điểm xếp hạng trông có vẻ tốt | Baseline quay về trung bình, mô phỏng null, mở test một lần |
| **Lin và cs. 2026**, [2611.04354](https://arxiv.org/abs/2611.04354) | A | Thêm đặc trưng văn bản từ LLM vào boosting: chưa xác lập được lợi ích; nhóm tác giả không tách được phần do **hiệu chuẩn lại** khỏi phần thật sự phân biệt tốt hơn (sửa ở S9 sau khi đọc toàn văn); tỉ lệ nền tụt từ 14,0% xuống 1,56% ở tập giữ lại, quá ít ca dương để kết luận | Hai cảnh báo trực tiếp cho H1: phải hiệu chuẩn như nhau ở mọi tầng, và phải theo dõi số ca dương trong test |
| *Nền tảng gần*: Ng và cs. 2021 (ASONAM), [10.1145/3487351.3488344](https://doi.org/10.1145/3487351.3488344) | M | Dự báo hoạt động theo topic trên Twitter | Tiền lệ trực tiếp của dự báo mức topic |
| *Nền tảng*: Kleinberg 2003, [10.1023/A:1024940629314](https://doi.org/10.1023/A:1024940629314) | M | Mô hình burst kinh điển | Gốc của khái niệm bùng phát |

## 5. Đánh giá và rò rỉ

| Công trình | Đọc | Điểm chính | Hệ quả |
|---|---|---|---|
| Hewamalage và cs. 2023 (DMKD), [10.1007/s10618-022-00894-5](https://doi.org/10.1007/s10618-022-00894-5) | A | Các bẫy khi đánh giá dự báo | Rolling-origin, baseline đơn giản |
| Kapoor & Narayanan 2023 (*Patterns*), [10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804) | M | Rò rỉ dữ liệu và khủng hoảng tái lập | Bảng rà soát rò rỉ |
| Zhang & Stadie 2026 (TMLR), [2608.02985](https://arxiv.org/abs/2608.02985); Paleka và cs. 2025, [2506.00723](https://arxiv.org/abs/2506.00723); Gao và cs. 2025, [2512.23847](https://arxiv.org/abs/2512.23847); He và cs. 2025, [2502.21206](https://arxiv.org/abs/2502.21206); Kelly và cs. 2026, [2607.11889](https://arxiv.org/abs/2607.11889) | A | LLM có thể đã biết tương lai; chỉ so điểm trước/sau mốc huấn luyện là **không đủ** để loại trừ | Không đưa đầu ra LLM vào đặc trưng; mô hình embedding phải phát hành trước tập test |
| McDermott và cs. 2024 (NeurIPS), [2401.06091](https://arxiv.org/abs/2401.06091) | A | **Bác bỏ** quan niệm "lớp lệch thì AUPRC luôn hơn AUROC" | Chọn AP vì mục đích sử dụng, và báo cáo cả AUROC, Brier |

## 6. Tổng hợp

**Cách làm phổ biến:** embedding → gom cụm theo cửa sổ → nối cụm bằng cosine → theo dõi tần suất. Phần dự báo, nếu có, thường là mô hình cây hoặc chuỗi thời gian.

**Khoảng trống mà đề tài nhắm tới** (trong phạm vi tài liệu đã tìm được, không khẳng định là duy nhất):
1. Các bài phát hiện/theo dõi narrative (BERTrend, Farr) không đưa ra xác suất tương lai có thể chấm đúng sai.
2. Các bài dự báo (DEEP, BuzzProphet) nhận chủ đề hoặc hashtag cho trước, hoặc dự báo ở mức bài đăng (Zve).
3. Chưa thấy bài nào cô lập giá trị của ngữ nghĩa so với **thời gian + xã hội** ở mức narrative, có kiểm định theo khối thời gian.

**Đóng góp dự kiến:** một giao thức dự báo mức narrative, kiểm chứng được, chống rò rỉ, và câu trả lời trung thực cho câu hỏi "ngữ nghĩa có giúp không".

**Nguồn ngoài đã dùng**
- `docs/external/s1_literature_agy.md` (Antigravity, Gemini Neon High): 21/21 mã arXiv kiểm tra đều có thật. Đề xuất Reddit.
- `docs/external/s1_literature_gemini.md` (Gemini Deep Research): 13/13 mã arXiv mới đem kiểm tra đều có thật; nhiều bài về tài chính và điện không liên quan nên không đưa vào. Xếp kho Hacker News là lựa chọn số 1, trùng với quyết định của ta.
- `docs/external/s1_critique_chatgpt.md` (GPT-6.3 Astra): phản biện thiết kế.
