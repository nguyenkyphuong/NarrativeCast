# Tổng quan Tài liệu & Dữ liệu cho Đề tài **NarrativeCast**
*Predicting Emerging Narratives in Social Media Using Temporal Semantic Representations*

> **Ghi chú minh bạch về nguồn và phạm vi (đến 12/2026):**
> - Đã đọc `AGENTS.md` trước khi thực hiện. Toàn bộ công trình và tập dữ liệu dưới đây đều đã được kiểm chứng tồn tại thông qua tra cứu arXiv/DOI/ACL Anthology/Zenodo; không đưa vào nguồn không chắc chắn.
> - Ưu tiên công bố từ **2023 đến 12/2026**. Chỉ giữ **4 công trình nền tảng trước 2023** (Kleinberg 2003, Saito & Rehmsmeier 2015, Piper et al. 2021, Grootendorst 2022) và đều ghi rõ lý do không thể thiếu.
> - Trong mỗi mục, mọi thông tin được tách bạch rõ hai nhãn: **`[Trong bài]`** (điều xác minh trực tiếp từ bài báo/abstract/tài liệu gốc) và **`[Suy luận cho NarrativeCast]`** (liên hệ, đánh giá và thiết kế áp dụng của người tổng hợp).

---

## Nhóm 1. Dự đoán Narrative / Topic / Trend nổi lên hoặc bùng phát (mức cụm/chủ đề)

### 1.1. BERTrend: Neural Topic Modeling for Emerging Trends Detection
- **Tác giả:** Allaa Boutaleb, Jérôme Picault, Guillaume Grosjean (2024)
- **Venue:** FuturED Workshop @ EMNLP 2024 (preprint 11/2024)
- **Link:** [https://arxiv.org/abs/2411.05930](https://arxiv.org/abs/2411.05930)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo đề xuất BERTrend, một khung mô hình hóa chủ đề thần kinh trực tuyến để theo dõi sự tiến hóa của chủ đề theo cửa sổ thời gian và phát hiện sớm các xu hướng đang nổi. Hệ thống gán điểm phổ biến động có suy giảm theo hàm mũ để phân loại tự động từng chủ đề thành nhiễu (noise), tín hiệu yếu (weak signal) hoặc tín hiệu mạnh (strong signal).
- **Phương pháp:** `[Trong bài]` Áp dụng cụm embedding theo từng lát cắt thời gian, ghép cụm trực tuyến giữa các cửa sổ, tính điểm phổ biến động (dựa trên số văn bản và tần suất cập nhật) kết hợp cơ chế quên theo hàm mũ (exponential decay) và phân ngưỡng theo phân vị trượt (ví dụ bách phân vị thứ 10 và 50) để tách noise/weak/strong signal; tích hợp LLM để tóm tắt diễn biến chủ đề và hỗ trợ giám sát zero-shot.
- **Dataset:** `[Trong bài]` arXiv Computer Science (367.248 bài tóm tắt, 2017–2023) và New York Times (184.811 bài báo, 2019–2023).
- **Chỉ số:** `[Trong bài]` Điểm phổ biến động (dynamic popularity score), tỷ lệ phân loại trạng thái tín hiệu (noise / weak / strong) và phân tích tình huống hồi cứu (case study).
- **Kết quả chính:** `[Trong bài]` BERTrend tách được tín hiệu yếu sớm khỏi nhiễu nền trên cả hai tập dữ liệu; ví dụ trên NYT, hệ thống nhận diện COVID-19 đầu năm 2020 ở trạng thái tín hiệu yếu trước khi bùng lên thành tín hiệu mạnh.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Đây là **một trong các công trình gần pipeline NarrativeCast nhất** ở khâu online clustering + ghép cụm + chấm điểm tín hiệu yếu. Tuy nhiên, BERTrend chủ yếu *phát hiện* weak signal tại $T$ theo quy tắc ngưỡng chứ **không huấn luyện mô hình dự báo có xác suất cho horizon 3/7/14 ngày kèm kiểm chứng định lượng PR-AUC/Brier** — đó là chỗ NarrativeCast có thể mở rộng và so sánh trực tiếp (dùng BERTrend làm baseline phát hiện & xếp hạng weak signal).

### 1.2. Cross-Platform Narrative Prediction: Leveraging Platform-Invariant Discourse Networks
- **Tác giả:** Patrick Gerard, Luca Luceri, Leonardo Blas, Emilio Ferrara (2025)
- **Venue:** The Web Conference (WWW) / arXiv (10/2025)
- **Link:** [https://arxiv.org/abs/2510.09464](https://arxiv.org/abs/2510.09464)
- **Tóm tắt (2 câu):** `[Trong bài]` Nghiên cứu giải bài toán dự đoán narrative mới nổi và sự lan truyền narrative xuyên nền tảng bằng cách mô hình hóa bài toán như khoảng cách mạng trong "mạng diễn ngôn bất biến theo nền tảng". Cách tiếp cận này tránh phụ thuộc vào các dấu hiệu dễ gãy như URL hay hashtag dùng chung giữa các mạng xã hội.
- **Phương pháp:** `[Trong bài]` Biểu diễn người dùng thành vector tham gia narrative (trọng số TF-IDF trên mức độ gắn kết với các narrative) để xây dựng mạng diễn ngôn thống nhất giữa các nền tảng, từ đó dự đoán narrative nào sẽ nổi lên hoặc di cư sang nền tảng đích theo dòng thời gian thực mô phỏng.
- **Dataset:** `[Trong bài]` 5,7 triệu bài đăng từ 4 nền tảng (X/Twitter, TikTok, Truth Social, Telegram) thu thập liên tục trong kỳ bầu cử Tổng thống Mỹ 2024.
- **Chỉ số:** `[Trong bài]` ROC-AUC và tỷ lệ người dùng hoạt động tối thiểu cần quan sát để giữ độ chính xác.
- **Kết quả chính:** `[Trong bài]` Đạt trên 94% ROC-AUC trong nhận diện narrative mới nổi (bao gồm tin đồn khủng hoảng) với thời gian dẫn trước (lead time) đủ cho can thiệp, chỉ cần theo dõi dưới 3% (cụ thể 2,9%) người dùng hoạt động; vượt các mô phỏng lan truyền truyền thống khoảng +55% và baseline cấu trúc/nội dung kế tiếp khoảng +27% trong điều kiện ràng buộc.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Gợi ý đặc trưng mạnh ngoài chuỗi tần suất bài đăng: **mạng đồng tham gia (co-participation) giữa người dùng/cộng đồng và cụm narrative** (ví dụ giữa các subreddit trên Reddit hoặc giữa nhóm tác giả trên Bluesky). Lưu ý: bài dùng ROC-AUC, nên khi áp dụng vào NarrativeCast cần bổ sung PR-AUC và Brier/ECE để tránh lạc quan giả do mất cân bằng lớp.

### 1.3. Forecasting the Buzz: Enriching Hashtag Popularity Prediction with LLM Reasoning (BuzzProphet)
- **Tác giả:** Yifei Xu, Jiaying Wu, Herun Wan, Yang Li, Zhen Hou, Min-Yen Kan (2025)
- **Venue:** CIKM / arXiv (10/2025)
- **Link:** [https://arxiv.org/abs/2510.08481](https://arxiv.org/abs/2510.08481)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo đề xuất khung BuzzProphet kết hợp suy luận ngữ cảnh từ LLM với mô hình hồi quy dạng bảng để dự báo độ phổ biến tương lai của hashtag (mức chủ đề ngắn) trên mạng xã hội. Ý tưởng cốt lõi là giao phần lập luận ngữ nghĩa (tính lan truyền, độ rộng khán giả, lợi thế thời điểm) cho LLM rồi chuyển thành đặc trưng làm giàu cho bộ hồi quy số.
- **Phương pháp:** `[Trong bài]` Quy trình 3 bước: (1) dùng LLM sinh lập luận ngữ cảnh cho từng hashtag; (2) mã hóa lập luận thành đặc trưng bổ sung; (3) đưa vào mô hình hồi quy (như GBDT/MLP) dự báo lượt xem chuẩn hóa.
- **Dataset:** `[Trong bài]` HashView — 7.532 hashtag thu thập từ Weibo kèm tiêu đề, mốc thời gian và lượt xem (`browse_count`).
- **Chỉ số:** `[Trong bài]` RMSE và hệ số tương quan (correlation) giữa độ phổ biến dự đoán và thực tế.
- **Kết quả chính:** `[Trong bài]` Giảm RMSE tới 2,8% và tăng hệ số tương quan tới 30% so với các baseline hồi quy chuẩn trên nhiều cặp LLM–regressor, đồng thời cung cấp lời giải thích đọc được cho người dùng.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Minh chứng thực nghiệm rằng **đặc trưng ngữ nghĩa (embedding/LLM rationale) kết hợp bộ dự báo dạng bảng (GBDT)** hiệu quả hơn dùng LLM dự đoán số trực tiếp. Cảnh báo quan trọng cho NarrativeCast: nếu dùng LLM sinh đặc trưng trên dữ liệu lịch sử trước cutoff của LLM, sẽ phát sinh nguy cơ **rò rỉ thời gian** (xem Nhóm 5).

### 1.4. Investigating Forecasting Capabilities of Narrative Networks on Emerging Stories
- **Tác giả:** Ravi Teja Karumuri, Steven Corman, Huan Liu, Joshua Garland (2026)
- **Venue:** arXiv preprint (10/2026)
- **Link:** [https://arxiv.org/abs/2610.35628](https://arxiv.org/abs/2610.35628)
- **Tóm tắt (2 câu):** `[Trong bài]` Nghiên cứu kiểm định liệu cấu trúc của mạng narrative trích xuất từ dòng tin tức có thể dự báo các mối quan hệ mới xuất hiện vào ngày tiếp theo khi câu chuyện đang diễn tiến hay không. Các tác giả chuyển phân tích tự sự tính toán từ góc nhìn hồi cứu sang khung dự báo cửa sổ trượt (rolling window).
- **Phương pháp:** `[Trong bài]` Dùng bộ phân tích cạnh ngữ nghĩa dựa trên LLM (Semantic Edge Parser — SEP, kiểm chứng trên 3 cấu hình LLM độc lập) để dựng đồ thị narrative động theo cửa sổ trượt, sau đó đánh giá các thuật toán dự đoán liên kết (như Preferential Attachment) so với baseline ghi nhớ cạnh EdgeBank.
- **Dataset:** `[Trong bài]` Ba dòng sự kiện thực tế: Canadian Freedom Convoy (2022), Hurricane Melissa (2025) và biểu tình Iran (2025–2026).
- **Chỉ số:** `[Trong bài]` Mean ROC-AUC trên bài toán dự đoán cạnh mới xuất hiện ngày kế tiếp.
- **Kết quả chính:** `[Trong bài]` Preferential Attachment đạt hiệu năng cao nhất trong các bộ dự đoán liên kết chuẩn (mean ROC-AUC 0,76–0,79), vượt baseline ghi nhớ EdgeBank từ 11,3 đến 14,5 điểm trên mọi sự kiện; tuy nhiên lợi thế dự báo tập trung chủ yếu vào các thực thể xuất hiện thường xuyên và có bậc kết nối cao.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Cho thấy một bài học thiết kế rất giá trị: **cấu trúc đồ thị thực thể/khái niệm bên trong narrative** mang tín hiệu dự báo, và **baseline đơn giản** (như Preferential Attachment hay EdgeBank) là đối chuẩn bắt buộc để kiểm chứng mô hình phức tạp không chỉ đang "ghi nhớ quá khứ".

### 1.5. Tracking the Takes and Trajectories of English-Language News Narratives across Trustworthy and Worrisome Websites
- **Tác giả:** Hans W. A. Hanley, Emily Okabe, Zakir Durumeric (2025)
- **Venue:** USENIX Security Symposium / arXiv (01/2025)
- **Link:** [https://arxiv.org/abs/2501.09102](https://arxiv.org/abs/2501.09102)
- **Tóm tắt (2 câu):** `[Trong bài]` Công trình xây dựng hệ thống theo dõi quỹ đạo lan truyền và lập trường (stance) của các narrative tin tức xuyên qua hơn 4.000 trang web đáng tin cậy và trang tin biên/kém tin cậy trong 18 tháng. Nghiên cứu chỉ ra cách các narrative tuyên truyền hoặc sai lệch đi từ nguồn biên vào dòng chính và xác định các miền có vai trò dẫn dắt.
- **Phương pháp:** `[Trong bài]` Tách bài viết thành đoạn tối đa 100 từ, nhúng bằng `e5-base-v2` tinh chỉnh LoRA, gom cụm động không cần biết trước số cụm bằng **DP-Means**, phát hiện lập trường zero-shot bằng LLM dạng encoder, và suy luận mạng lan truyền bằng thuật toán **NETINF**.
- **Dataset:** `[Trong bài]` 29 triệu bài báo từ hơn 4.000 trang web tiếng Anh (01/01/2022–01/07/2023), rút trích được 146.000 câu chuyện/narrative riêng biệt.
- **Chỉ số:** `[Trong bài]` Đánh giá chất lượng gom cụm, độ chính xác phát hiện lập trường và cấu trúc ảnh hưởng mạng (NETINF).
- **Kết quả chính:** `[Trong bài]` Lập bản đồ thành công các mạng tuyên truyền có phối hợp (như mạng chống vắc-xin và chống Ukraine) và định lượng được vai trò khởi phát của các trang biên so với phản ứng từ báo chí dòng chính.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Hai mảnh ghép cực kỳ hữu ích: (1) **DP-Means** trên embedding chuẩn hóa là lựa chọn gọn, có ngưỡng bán kính rõ ràng để xử lý **narrative mới chưa từng xuất hiện** tại $T$ mà không cần cố định $K$; (2) tín hiệu **chuyển dịch từ cộng đồng ngách sang cộng đồng lớn** (tương tự trang biên → dòng chính) có thể là đặc trưng dẫn trước cho horizon 3/7/14 ngày.

### 1.6. `[Nền tảng — 2003]` Bursty and Hierarchical Structure in Streams
- **Tác giả:** Jon Kleinberg (2003)
- **Venue:** *Data Mining and Knowledge Discovery*, Vol. 7, pp. 373–397
- **Link:** [https://doi.org/10.1023/A:1024940629314](https://doi.org/10.1023/A:1024940629314)
- **Lý do giữ công trình trước 2023:** `[Suy luận cho NarrativeCast]` Đây là bài gốc định nghĩa hình thức hiện tượng "bùng phát" (burst) trong luồng văn bản bằng mô hình otomat trạng thái vô hạn (infinite-state automaton), làm chuẩn tham chiếu cho định nghĩa nhãn nổi bật/bùng phát và là baseline kinh điển khó bỏ qua khi hội đồng hỏi về lịch sử bài toán.
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo đề xuất mô hình otomat trạng thái vô hạn để nhận diện các đợt bùng phát (burst) hoạt động trong luồng tài liệu liên tục và trích xuất cấu trúc phân cấp lồng nhau theo thời gian. Mô hình xem sự xuất hiện văn bản như quá trình xác suất chuyển trạng thái với chi phí chuyển mức cường độ.
- **Phương pháp:** `[Trong bài]` Mô hình hóa khoảng thời gian giữa các văn bản (hoặc tỷ lệ tài liệu theo lô) bằng Markov automaton nhiều trạng thái và tìm chuỗi trạng thái tối ưu bằng quy hoạch động (Viterbi).
- **Dataset:** `[Trong bài]` Luồng email học thuật, tiêu đề bài báo hội nghị (SIGMOD, FOCS/STOC) và diễn văn Thông điệp Liên bang Hoa Kỳ.
- **Chỉ số:** `[Trong bài]` Trọng số burst (burst weight) và đánh giá định tính sự trùng khớp với sự kiện lịch sử.
- **Kết quả chính:** `[Trong bài]` Tự động phát hiện được các chủ đề bùng phát ở nhiều thang thời gian lồng nhau mà không phụ thuộc cứng vào một độ rộng cửa sổ đơn lẻ.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Có thể dùng **Kleinberg burst weight** làm (a) một phương án định nghĩa nhãn "nổi bật" (lưu ý: chỉ chạy trong từng cửa sổ hậu kiểm trên tập đánh giá hoặc so sánh với định nghĩa $z$-score/tăng trưởng tương đối thuần nhân quả để tránh rò rỉ tương lai khi gán nhãn train), và (b) đặc trưng cường độ bùng phát tính strictly trên lịch sử $\le T$.

---

## Nhóm 2. Phát hiện Narrative (Embedding / Clustering / LLM) & Định nghĩa "Narrative" vs "Topic"

> **Tổng hợp định nghĩa phân biệt Topic vs. Narrative (rút từ Nhóm 2):**
> - **Topic ("nói về cái gì"):** Miền đề tài hoặc cụm từ khóa đồng xuất hiện (ví dụ: *AI trong giáo dục*, *vắc-xin*). Hai bài đăng ủng hộ và phản đối gay gắt vẫn thuộc cùng một topic.
> - **Narrative ("kể câu chuyện gì / lập luận khung nào về đề tài đó"):** Cấu trúc diễn ngôn có hướng chứa chủ thể/vai trò (ai làm gì, nạn nhân/tác nhân), quan hệ nhân quả hoặc lập trường/khung diễn giải (framing) và tiến trình thời gian (ví dụ: *"AI làm xói mòn năng lực tư duy của sinh viên nên cần cấm trong thi cử"* vs. *"AI là gia sư cá nhân hóa giúp thu hẹp bất bình đẳng giáo dục"*).

### 2.1. A Survey on Event-based News Narrative Extraction
- **Tác giả:** Brian Felipe Keith-Norambuena, Tanushree Mitra, Chris North (2023)
- **Venue:** *ACM Computing Surveys*, Vol. 55, Issue 14s, Article 300
- **Link:** [https://doi.org/10.1145/3584741](https://doi.org/10.1145/3584741) | [https://arxiv.org/abs/2302.08351](https://arxiv.org/abs/2302.08351)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài tổng quan sàng lọc hơn 900 bài báo và hệ thống hóa 54 nghiên cứu cốt lõi về trích xuất narrative tin tức dựa trên sự kiện. Các tác giả xây dựng phân loại thống nhất theo mô hình biểu diễn (dòng thời gian, đồ thị, cây sự kiện), tiêu chí trích xuất (tính mạch lạc, phủ chủ đề, kết nối nhân quả) và phương pháp đánh giá.
- **Phương pháp:** `[Trong bài]` Tổng quan hệ thống (systematic survey) phân tích biểu diễn narrative, thuật toán trích xuất sự kiện/cụm và giao thức đánh giá định lượng lẫn con người.
- **Dataset:** `[Trong bài]` Tổng hợp các tập tin tức sự kiện (không đề xuất một tập duy nhất).
- **Chỉ số:** `[Trong bài]` Phân loại các nhóm chỉ số coherence, coverage, temporal smoothness và đánh giá thủ công trong văn liệu.
- **Kết quả chính:** `[Trong bài]` Chỉ ra sự thiếu chuẩn hóa trong định nghĩa tính toán của "narrative" và khoảng trống lớn ở đánh giá tự động tính mạch lạc xuyên thời gian.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Cung cấp nguồn trích dẫn uy tín (ACM Computing Surveys 2023) để **lập luận định nghĩa hình thức của "narrative"** trong `docs/DECISIONS.md` và giải thích rõ phạm vi: NarrativeCast vận hành hóa narrative bằng cụm ngữ nghĩa giàu ngữ cảnh (embedding câu/đoạn có thể kết hợp stance/framing hoặc nhãn tóm lược) thay vì túi từ khóa thuần túy.

### 2.2. SemEval-2025 Task 10: Multilingual Characterization and Extraction of Narratives from Online News
- **Tác giả:** Jakub Piskorski, Tarek Mahmoud, Nikolaos Nikolaidis, Ricardo Campos, Alípio Jorge, Dimitar Dimitrov, Purificação Silvano, Roman Yangarber, Shivam Sharma, Tanmoy Chakraborty, Nuno Guimarães, Elisa Sartori, Nicolas Stefanovitch, Zhuohan Xie, Preslav Nakov, Giovanni Da San Martino (2025)
- **Venue:** *Proceedings of the 19th International Workshop on Semantic Evaluation (SemEval-2025)*
- **Link:** [https://aclanthology.org/2025.semeval-1.331/](https://aclanthology.org/2025.semeval-1.331/)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo tổng kết bài toán chuẩn SemEval-2025 Task 10 về nhận diện, đặc trưng hóa và trích xuất các narrative thao túng/có ảnh hưởng từ tin tức trực tuyến đa ngôn ngữ. Tác vụ tách rõ cấu trúc narrative thành 3 bài toán con: gán vai trò thực thể (entity framing), phân loại phân cấp narrative/sub-narrative và trích xuất đoạn văn bản minh chứng.
- **Phương pháp:** `[Trong bài]` Thiết kế hệ phân loại (taxonomy) narrative hai tầng theo từng miền và đánh giá các hệ thống tham gia (từ encoder đa ngôn ngữ XLM-R đến LLM prompting phân cấp và RAG).
- **Dataset:** `[Trong bài]` Dữ liệu tin tức đa ngôn ngữ gồm 5 ngôn ngữ (Anh, Bulgaria, Hindi, Bồ Đào Nha, Nga) trên 2 miền phân cực: Chiến tranh Nga–Ukraine và Biến đổi khí hậu.
- **Chỉ số:** `[Trong bài]` Các chỉ số phân loại đa nhãn phân cấp và đánh giá chất lượng trích xuất đoạn văn bản giải thích theo từng subtask.
- **Kết quả chính:** `[Trong bài]` Chuẩn hóa được benchmark đa ngôn ngữ cho narrative ở cấp độ chi tiết hơn topic (gắn với framing thực thể và lập luận cụ thể), cho thấy phân loại phân cấp và bối cảnh hóa giúp cải thiện nhận diện sub-narrative.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Là minh chứng rõ ràng nhất (2025) về **sự khác biệt giữa topic (miền lớn như "Biến đổi khí hậu") và narrative/sub-narrative (khung lập luận cụ thể bên trong miền đó)**. Trong NarrativeCast, nên dùng taxonomy/mô tả kiểu "narrative = tuyên bố/góc nhìn cụ thể" khi gán nhãn hiển thị cho cụm để tránh cụm chỉ là 5 từ khóa rời rạc.

### 2.3. TopicGPT: A Prompt-based Topic Modeling Framework
- **Tác giả:** Chau Minh Pham, Alexander Hoyle, Simeng Sun, Philip Resnik, Mohit Iyyer (2024)
- **Venue:** NAACL 2024 (arXiv 11/2023)
- **Link:** [https://arxiv.org/abs/2311.01449](https://arxiv.org/abs/2311.01449)
- **Tóm tắt (2 câu):** `[Trong bài]` TopicGPT thay thế biểu diễn túi từ (bag-of-words) mơ hồ của LDA bằng khung prompting LLM sinh trực tiếp nhãn chủ đề bằng ngôn ngữ tự nhiên kèm mô tả và hỗ trợ phân cấp hai tầng. Khung cho phép cập nhật/ràng buộc chủ đề linh hoạt mà không cần huấn luyện lại mô hình từ đầu.
- **Phương pháp:** `[Trong bài]` Gồm các bước sinh chủ đề bằng LLM từ mẫu văn bản, tinh chỉnh/gộp chủ đề dư thừa, và gán nhãn văn bản kèm trích dẫn minh chứng.
- **Dataset:** `[Trong bài]` Wikipedia Articles (20 nhãn gốc) và Congressional Bills (18 lĩnh vực chính sách).
- **Chỉ số:** `[Trong bài]` Harmonic Mean Purity (HMP), Adjusted Rand Index (ARI), Normalized Mutual Information (NMI) so với nhãn chuẩn của con người, cộng đánh giá tỷ lệ chủ đề sai lệch/kém mạch lạc.
- **Kết quả chính:** `[Trong bài]` Trên tập Wikipedia, TopicGPT đạt HMP = 0,74, ARI = 0,60, NMI = 0,70, vượt baseline mạnh nhất là LDA (HMP = 0,64, ARI = 0,52, NMI = 0,67) cũng như SeededLDA và BERTopic; tỷ lệ chủ đề kém mạch lạc giảm từ 62,4% (LDA) xuống 30,3%.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Không nên dùng TopicGPT gán nhãn từng bài trên hàng trăm nghìn bài đăng vì chi phí cao và rủi ro rò rỉ mốc thời gian LLM, nhưng **cơ chế dùng LLM tóm lược đại diện cụm (cluster exemplar labeling)** hoặc đánh giá chất lượng nhãn narrative cho phần demo tương tác là rất phù hợp (chỉ dùng cho mô tả hiển thị, không đưa vào đặc trưng dự báo nếu có nguy cơ leakage).

### 2.4. Concept Induction: Analyzing Unstructured Text with High-Level Concepts Using LLooM
- **Tác giả:** Michelle S. Lam, Janice Teoh, James A. Landay, Jeffrey Heer, Michael S. Bernstein (2024)
- **Venue:** ACM CHI 2024
- **Link:** [https://arxiv.org/abs/2404.12259](https://arxiv.org/abs/2404.12259)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo giới thiệu LLooM và tác vụ *concept induction* — dùng LLM chắt lọc, gom cụm và tổng hợp văn bản phi cấu trúc thành các khái niệm bậc cao có tiêu chí bao gồm tường minh bằng ngôn ngữ tự nhiên thay vì chỉ nhóm từ khóa. Cách tiếp cận này nối liền phương pháp mã hóa định tính của khoa học xã hội với phân tích văn bản tự động.
- **Phương pháp:** `[Trong bài]` Chuỗi thao tác: chắt lọc ý chính (distill) → gom cụm theo embedding → tổng hợp khái niệm kèm tiêu chí (synthesize) → chấm điểm phủ văn bản (score), hỗ trợ người phân tích tương tác lặp.
- **Dataset:** `[Trong bài]` Các bài toán phân tích dữ liệu thực tế (như bình luận độc hại trực tuyến, diễn ngôn chính trị mạng xã hội) và tập kiểm chuẩn có nhãn khái niệm gốc.
- **Chỉ số:** `[Trong bài]` Độ phủ khái niệm chuẩn (ground-truth concept coverage), chất lượng khái niệm và thời gian chạy tương tác.
- **Kết quả chính:** `[Trong bài]` LLooM tăng độ phủ khái niệm chuẩn ít nhất 17,9% trên tập dữ liệu chưa thấy ($p < 0,02$) và 16,0% trên các khái niệm tinh tế/ẩn ý ($p < 0,0001$) so với các baseline như BERTopic và zero-shot GPT-4 trực tiếp.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Gợi ý bước **chắt lọc ý cốt lõi trước khi gom cụm** (distill → cluster): bài đăng mạng xã hội rất ồn (slang, cảm thán, trích dẫn lạc đề); ngay cả khi không dùng LLM cho toàn bộ dữ liệu, việc tách tiêu đề + thân bài hoặc dùng embedding được huấn luyện cho ngữ nghĩa câu/lập luận giúp cụm thu được gần "narrative" hơn là cụm từ vựng bề mặt.

### 2.5. `[Nền tảng — 2021]` Narrative Theory for Computational Narrative Understanding
- **Tác giả:** Andrew Piper, Richard Jean So, David Bamman (2021)
- **Venue:** EMNLP 2021
- **Link:** [https://doi.org/10.18653/v1/2021.emnlp-main.26](https://doi.org/10.18653/v1/2021.emnlp-main.26)
- **Lý do giữ công trình trước 2023:** `[Suy luận cho NarrativeCast]` Đây là bài lập trường (position paper) chuẩn mực nhất trong NLP nối tự sự học nhân văn với tính toán, được đa số công trình narrative 2023–2026 trích dẫn khi định nghĩa narrative.
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo đối chiếu lý thuyết tự sự học với các tác vụ xử lý ngôn ngữ tự nhiên để chỉ ra những yếu tố cốt lõi cấu thành một narrative (tác nhân, sự kiện, quan hệ thời gian–nhân quả, điểm nhìn). Các tác giả đề xuất khái niệm "tính tự sự tối thiểu" (minimal narrativity) giúp chuẩn hóa ranh giới giữa văn bản mang tính tự sự và văn bản thông tin/chủ đề thuần túy.
- **Phương pháp:** `[Trong bài]` Tổng hợp lý thuyết và phân tích khoảng trống hệ thống các tác vụ NLP liên quan đến tự sự.
- **Dataset:** `[Trong bài]` Bài lý thuyết/tổng hợp (không chạy một benchmark đơn lẻ).
- **Chỉ số:** `[Trong bài]` Khung khái niệm hóa và bộ tiêu chí đánh giá độ đầy đủ tự sự.
- **Kết quả chính:** `[Trong bài]` Thiết lập bộ tiêu chuẩn lý thuyết giúp các nghiên cứu NLP tránh đồng nhất nhầm lẫn giữa phân loại chủ đề, trích xuất sự kiện rời rạc và hiểu/phát hiện narrative.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Dùng để viết phần cơ sở lý thuyết phân biệt **Topic vs. Event vs. Narrative** chặt chẽ trước hội đồng khó tính, đồng thời thẳng thắn nêu giới hạn: ở quy mô lớn không giám sát, cụm embedding thời gian là **xấp xỉ vận hành (operational proxy)** cho narrative.

### 2.6. `[Nền tảng — 2022]` BERTopic: Neural topic modeling with a class-based TF-IDF procedure
- **Tác giả:** Maarten Grootendorst (2022)
- **Venue:** arXiv preprint (03/2022)
- **Link:** [https://arxiv.org/abs/2203.05794](https://arxiv.org/abs/2203.05794)
- **Lý do giữ công trình trước 2023:** `[Suy luận cho NarrativeCast]` Là bài gốc của kiến trúc mô-đun *Sentence Embedding → UMAP → HDBSCAN → c-TF-IDF* và mở rộng *Dynamic/Online Topic Modeling*, nền tảng trực tiếp của BERTrend (2024) và các benchmark DTM 2025.
- **Tóm tắt (2 câu):** `[Trong bài]` BERTopic tách rời bước tạo biểu diễn tài liệu bằng transformer, giảm chiều/gom cụm theo mật độ và bước trích xuất đại diện chủ đề bằng biến thể TF-IDF theo lớp (c-TF-IDF). Kiến trúc mô-đun này tạo ra các chủ đề mạch lạc hơn trên văn bản ngắn mà không đòi hỏi tiền xử lý mạnh tay như các mô hình túi từ cổ điển.
- **Phương pháp:** `[Trong bài]` Nhúng văn bản bằng Sentence-Transformers, giảm chiều UMAP, gom cụm mật độ HDBSCAN (có lớp nhiễu `-1`), biểu diễn cụm bằng c-TF-IDF; hỗ trợ theo dõi theo thời gian (`topics_over_time`) và cập nhật trực tuyến.
- **Dataset:** `[Trong bài]` 20 Newsgroups, dữ liệu tweet (Trump's tweets) và BBC News (cùng các đánh giá mở rộng trên Amazon Reviews trong văn liệu kế tiếp).
- **Chỉ số:** `[Trong bài]` Topic Coherence ($C_v$ / NPMI) và Topic Diversity.
- **Kết quả chính:** `[Trong bài]` Đạt độ mạch lạc chủ đề cao và cạnh tranh/vượt LDA, NMF, Top2Vec trên các tập thử nghiệm, đặc biệt hiệu quả với văn bản ngắn trên mạng xã hội.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` **Cảnh báo rò rỉ quan trọng** `[Suy luận cho NarrativeCast]`: hàm `topics_over_time` mặc định của BERTopic **gom cụm trên toàn bộ tập dữ liệu rồi mới chiếu lại theo thời gian — điều này VI PHẠM NGHIÊM TRỌNG nguyên tắc không rò rỉ tương lai** trong `AGENTS.md`! Trong NarrativeCast, nếu dùng BERTopic hoặc HDBSCAN/UMAP, bắt buộc phải fit **chỉ trên dữ liệu $\le T$** (theo cửa sổ trượt/tăng dần) và ghép cụm trực tuyến sang cửa sổ kế tiếp.

---

## Nhóm 3. Theo dõi cụm / Topic qua thời gian: Online/Dynamic Topic Model, ghép cụm & đánh giá độ ổn định

### 3.1. Evaluating Dynamic Topic Models
- **Tác giả:** Charu Karakkaparambil James, Mayank Kumar Nagda, Nooshin Haji Ghassemi, Marius Kloft, Sophie Fellenz (2024)
- **Venue:** ACL 2024 (Volume 1: Long Papers)
- **Link:** [https://arxiv.org/abs/2309.08627](https://arxiv.org/abs/2309.08627)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo chỉ ra rằng các chỉ số đánh giá chủ đề tĩnh (như coherence và diversity tại từng lát cắt riêng lẻ) không phản ánh được sự trơn tru và nhất quán tiến hóa của mô hình chủ đề động theo thời gian. Các tác giả đề xuất các thước đo định lượng mới cho chất lượng theo thời gian và độ nhất quán chuyển tiếp, đồng thời kiểm chứng sự tương quan với đánh giá của con người.
- **Phương pháp:** `[Trong bài]` Xây dựng **Temporal Topic Quality (TTQ)** đánh giá biến thiên chất lượng của từng chủ đề qua các mốc thời gian liên tiếp và **Dynamic Topic Quality (DTQ)** kết hợp chất lượng nội tại với độ nhất quán theo thời gian (temporal consistency/smoothness).
- **Dataset:** `[Trong bài]` Dữ liệu tổng hợp có kiểm soát độ trôi (synthetic drift) và các tập văn bản thực tế có mốc thời gian được chạy bằng DTM cổ điển và LLM.
- **Chỉ số:** `[Trong bài]` TTQ, DTQ, Temporal Topic Consistency (TTC) và độ tương quan với phán đoán của người đánh giá.
- **Kết quả chính:** `[Trong bài]` Các chỉ số đề xuất tương quan tốt hơn rõ rệt với trực giác con người về tiến hóa chủ đề so với các chỉ số tĩnh, và tách bạch được mô hình chỉ tốt ở từng lát cắt riêng lẻ với mô hình giữ quỹ đạo ổn định xuyên thời gian.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Đáp ứng trực tiếp yêu cầu trong `AGENTS.md` ("kiểm tra chất lượng và độ ổn định của narrative tìm được"). NarrativeCast nên báo cáo bộ 3 chỉ số cho tầng phát hiện–theo dõi: **Coherence/Diversity trong cửa sổ + Temporal Topic Consistency (cosine/Jaccard giữa $t-1$ và $t$) + độ ổn định khi đổi random seed** (đặc biệt vì UMAP ngẫu nhiên).

### 3.2. Modeling Dynamic Topics in Chain-Free Fashion by Evolution-Tracking Contrastive Learning and Unassociated Word Exclusion (CFDTM)
- **Tác giả:** Xiaobao Wu, Xinshuai Dong, Liangming Pan, Thong Nguyen, Anh Tuan Luu (2024)
- **Venue:** *Findings of the Association for Computational Linguistics: ACL 2024*
- **Link:** [https://arxiv.org/abs/2405.17957](https://arxiv.org/abs/2405.17957)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo giải quyết hai bệnh kinh niên của mô hình chủ đề động truyền thống dùng chuỗi Markov cứng nhắc: chủ đề lặp lại/suy biến và từ nhiễu không liên quan tích tụ theo thời gian. Mô hình CFDTM bỏ cấu trúc chuỗi cứng và thay bằng học tương phản theo dõi tiến hóa (evolution-tracking contrastive learning) cùng cơ chế loại từ không liên quan.
- **Phương pháp:** `[Trong bài]` Sử dụng embedding chủ đề động không xích cứng (chain-free), tối ưu hóa tương đồng tiến hóa giữa các lát cắt bằng contrastive loss và phạt các từ không liên quan ở từng lát cắt thời gian.
- **Dataset:** `[Trong bài]` NeurIPS Papers, UN General Debates và New York Times (NYT News) chia theo lát cắt thời gian.
- **Chỉ số:** `[Trong bài]` Topic Coherence (NPMI), Topic Diversity, cùng độ chính xác phân loại và gom cụm văn bản ở tác vụ hạ nguồn.
- **Kết quả chính:** `[Trong bài]` Vượt nhất quán các baseline DTM hiện đại về cả NPMI, Topic Diversity và hiệu năng hạ nguồn, đồng thời ít nhạy cảm hơn với siêu tham số cường độ tiến hóa.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Cho thấy rủi ro của việc ép cụm ở $t$ phải luôn nối cứng 1–1 với cụm ở $t-1$: trên mạng xã hội, narrative có thể **tách nhánh (split), gộp (merge), ngủ đông rồi sống lại (re-emerge)** hoặc chết hẳn. Do đó thuật toán ghép cụm giữa cửa sổ trong NarrativeCast (như Hungarian matching / ngưỡng cosine trên centroid có bộ nhớ trượt) cần hỗ trợ **ngưỡng sinh mới và trạng thái ngủ đông**, không ép ghép cứng 1–1.

### 3.3. Experimental Evaluation of Dynamic Topic Modeling Algorithms
- **Tác giả:** Ngozichukwuka Onah, Nadine Steinmetz, Hani Al-Sayeh, Kai-Uwe Sattler (2025)
- **Venue:** arXiv preprint (08/2025)
- **Link:** [https://arxiv.org/abs/2508.00710](https://arxiv.org/abs/2508.00710)
- **Tóm tắt (2 câu):** `[Trong bài]` Công trình thực hiện đánh giá thực nghiệm đa chiều đối với 4 thuật toán mô hình hóa chủ đề động phổ biến trong bối cảnh dữ liệu dẫn dắt bởi sự kiện. Các tác giả đề xuất thêm thước đo đánh giá mới cho tiến hóa chủ đề sự kiện và phân tích sự đánh đổi giữa chất lượng ngữ nghĩa, độ ổn định và chi phí tính toán.
- **Phương pháp:** `[Trong bài]` So sánh có hệ thống LDASequence, HDP, BERTopic (phiên bản động) và Top2Vec trên cùng khung đánh giá theo lát cắt thời gian.
- **Dataset:** `[Trong bài]` Tập dữ liệu COVID-19 (diễn biến nhanh theo sự kiện) và UN-Debate (chính sách dài hạn).
- **Chỉ số:** `[Trong bài]` Topic Quality, Topic Density, Topic Evolution, Topic Stability, thời gian chạy và mức tiêu thụ tài nguyên phần cứng.
- **Kết quả chính:** `[Trong bài]` Không có mô hình nào thắng tuyệt đối trên mọi tiêu chí: BERTopic đạt Topic Quality tốt nhất, Top2Vec mạnh về bắt độ tiến hóa (Topic Evolution), HDP nhanh nhất, còn LDASequence đòi hỏi tài nguyên và thời gian chạy lớn nhất.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Là bằng chứng thực nghiệm mới (2025) ủng hộ việc chọn **nhóm embedding + clustering (họ BERTopic / online centroid clustering)** thay vì LDASequence khi cần cân bằng giữa chất lượng ngữ nghĩa và chi phí tái huấn luyện lặp lại trên hàng chục/hàng trăm mốc rolling-origin $T$.

### 3.4. A Survey on Neural Topic Models: Methods, Applications, and Challenges
- **Tác giả:** Xiaobao Wu, Thong Nguyen, Anh Tuan Luu (2024)
- **Venue:** *Artificial Intelligence Review* / arXiv (01/2024)
- **Link:** [https://arxiv.org/abs/2401.15351](https://arxiv.org/abs/2401.15351)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài tổng quan toàn diện hệ thống hóa họ mô hình chủ đề thần kinh (Neural Topic Models — NTMs), bao gồm nhóm dựa trên VAE, học tương phản, tối ưu vận chuyển (optimal transport), cụm embedding và các biến thể động/trực tuyến. Bài cũng chỉ rõ các thách thức mở về độ ổn định, sụp đổ chủ đề, văn bản ngắn và chuẩn đánh giá.
- **Phương pháp:** `[Trong bài]` Phân loại kiến trúc, so sánh cơ chế huấn luyện và tổng hợp ứng dụng thực tiễn của NTM.
- **Dataset & Chỉ số:** `[Trong bài]` Tổng quan hệ thống các tập chuẩn văn bản ngắn/dài và hệ chỉ số coherence, diversity, stability.
- **Kết quả chính:** `[Trong bài]` Tổng hợp rõ ưu–nhược điểm giữa NTM sinh (VAE-based) và NTM dựa trên gom cụm embedding (embedding-clustering), nêu bật lý do nhóm embedding chiếm ưu thế trên văn bản ngắn mạng xã hội nhưng cần kiểm soát chặt độ ổn định cụm.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Làm tài liệu nền khi so sánh các họ thuật toán phát hiện narrative trong chương Tổng quan và chứng minh lựa chọn thiết kế trong `docs/DECISIONS.md`.

---

## Nhóm 4. Mô hình dự báo với dữ liệu hạn chế: GBDT, Time-Series Foundation Models, LLM Forecasting & Khi nào thua Baseline đơn giản

### 4.1. Chronos: Learning the Language of Time Series & Chronos-2: From Univariate to Universal Forecasting
- **Tác giả:** Abdul Fatir Ansari, Lorenzo Stella, Caner Türkmen et al. (2024); bản mở rộng **Chronos-2**: Abdul Fatir Ansari, Oleksandr Shchur, Jaris Küken et al. (2025)
- **Venue:** *Transactions on Machine Learning Research (TMLR)* 2024 (Chronos); arXiv 10/2025 (Chronos-2)
- **Link:** [https://arxiv.org/abs/2403.07815](https://arxiv.org/abs/2403.07815) | [https://arxiv.org/abs/2510.15821](https://arxiv.org/abs/2510.15821)
- **Tóm tắt (2 câu):** `[Trong bài]` Chronos (2024) lượng tử hóa giá trị chuỗi thời gian thành token rời rạc để huấn luyện kiến trúc Transformer (họ T5) bằng hàm mất mát cross-entropy, tạo ra mô hình nền tảng dự báo xác suất zero-shot. Chronos-2 (2025) mở rộng từ đơn biến sang dự báo đa biến và hỗ trợ trực tiếp các biến ngoại sinh quá khứ/tương lai (covariates) thông qua cơ chế group attention.
- **Phương pháp:** `[Trong bài]` Chuẩn hóa theo giá trị trung bình tuyệt đối, lượng tử hóa thành từ vựng cố định, huấn luyện trên tập chuỗi thực lớn kết hợp dữ liệu tổng hợp từ Gaussian Process (Chronos); Chronos-2 bổ sung cơ chế xử lý đa chuỗi và covariates.
- **Dataset:** `[Trong bài]` Chronos đánh giá trên 42 tập dữ liệu (15 in-domain + 27 zero-shot out-of-domain); Chronos-2 đánh giá trên `fev-bench` và GIFT-Eval.
- **Chỉ số:** `[Trong bài]` Weighted Quantile Loss (WQL / xác suất), MASE / MAE, Skill Score và Win Rate so với Seasonal Naive.
- **Kết quả chính:** `[Trong bài]` Chronos (20M–710M tham số) vượt rõ các mô hình thống kê (ARIMA, ETS) và deep learning chuyên biệt trên in-domain, đồng thời đạt hiệu năng zero-shot ngang hoặc vượt nhiều mô hình huấn luyện riêng trên 27 tập chưa thấy; Chronos-2 tăng mạnh hiệu năng trên các tác vụ có biến ngoại sinh nhờ tích hợp covariates.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Rất phù hợp làm **mô hình dự báo zero-shot cho các narrative mới nổi có lịch sử cực ngắn** (cold-start, chỉ mới tồn tại vài ngày). Đặc biệt, Chronos-2 cho phép đưa **đặc trưng ngữ nghĩa theo thời gian** (như độ trôi centroid, entropy cảm xúc/tác giả, tốc độ lan sang cộng đồng mới) làm *past covariates* — cho phép kiểm định công bằng giữa TSFM đơn biến, TSFM có covariate ngữ nghĩa và GBDT!

### 4.2. A Decoder-Only Foundation Model for Time-Series Forecasting (TimesFM)
- **Tác giả:** Abhimanyu Das, Weihao Kong, Rajat Sen, Yichen Zhou (2024)
- **Venue:** ICML 2024 (PMLR 235: 10148–10167)
- **Link:** [https://arxiv.org/abs/2310.10688](https://arxiv.org/abs/2310.10688)
- **Tóm tắt (2 câu):** `[Trong bài]` TimesFM là mô hình nền tảng chuỗi thời gian dạng decoder-only dựa trên patching các giá trị liên tục, được tiền huấn luyện trên kho chuỗi thời gian thực và tổng hợp quy mô lớn. Mô hình hướng tới dự báo zero-shot ở nhiều tần suất và horizon khác nhau mà không cần tinh chỉnh lại theo từng tập.
- **Phương pháp:** `[Trong bài]` Chia chuỗi liên tục thành các patch đầu vào/đầu ra cho Transformer decoder-only để dự báo trực tiếp nhiều bước tương lai.
- **Dataset:** `[Trong bài]` Đánh giá trên các bộ chuẩn công khai gồm Monash Time Series Forecasting Repository, GluonTS và M3/M4.
- **Chỉ số:** `[Trong bài]` Scaled/Normalized MAE (so với Naive) và msMAPE.
- **Kết quả chính:** `[Trong bài]` Ở chế độ zero-shot thuần túy, TimesFM đạt sai số tiệm cận (và một số tập vượt) các mô hình có giám sát huấn luyện riêng trên từng tập dữ liệu; hiệu năng cải thiện ổn định khi tăng quy mô mô hình và dữ liệu tiền huấn luyện.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Có thể dùng làm ứng viên/baseline TSFM đơn biến bổ trợ bên cạnh Chronos để kiểm tra tính ổn định của kết luận giữa các họ TSFM khác nhau.

### 4.3. Unified Training of Universal Time Series Forecasting Transformers (Moirai)
- **Tác giả:** Gerald Woo, Chenghao Liu, Akshat Kumar, Caiming Xiong, Silvio Savarese, Doyen Sahoo (2024)
- **Venue:** ICML 2024
- **Link:** [https://arxiv.org/abs/2402.02592](https://arxiv.org/abs/2402.02592)
- **Tóm tắt (2 câu):** `[Trong bài]` Moirai đề xuất kiến trúc Transformer mã hóa có mặt nạ phổ quát (masked-encoder) xử lý linh hoạt nhiều tần suất, chuỗi đa biến và biến ngoại sinh, đồng thời dự báo phân phối xác suất bằng hỗn hợp phân phối tham số. Mô hình được huấn luyện trên kho mở LOTSA gồm hơn 27 tỷ quan sát thuộc 9 lĩnh vực.
- **Phương pháp:** `[Trong bài]` Chiếu đa kích thước patch theo tần suất, Any-variate Attention xử lý số biến thay đổi, và đầu ra hỗn hợp phân phối (mixture of parametric distributions).
- **Dataset:** `[Trong bài]` Tiền huấn luyện trên LOTSA (>27 tỷ quan sát); đánh giá zero-shot trên tập Monash và các tập chuỗi thời gian chuẩn.
- **Chỉ số:** `[Trong bài]` CRPS (Continuous Ranked Probability Score) và MSIS (Mean Scaled Interval Score).
- **Kết quả chính:** `[Trong bài]` Moirai-Base và Moirai-Large thường xuyên đứng hạng nhất hoặc hạng nhì ở chế độ zero-shot trên các tập kiểm chuẩn, cạnh tranh ngang ngửa với mô hình full-shot huấn luyện riêng.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Cho thấy giá trị của **dự báo phân phối xác suất** (từ đó tính được xác suất vượt ngưỡng bùng phát $P(\hat{y}_{T+h} > \tau)$ một cách tự nhiên), thay vì chỉ dự báo điểm rồi cắt ngưỡng cứng.

### 4.4. From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting (TabPFN-TS)
- **Tác giả:** Shi Bin Hoo, Samuel Müller, David Salinas, Frank Hutter (2025/2026)
- **Venue:** *Transactions on Machine Learning Research (TMLR)* 2026 (arXiv 01/2025)
- **Link:** [https://arxiv.org/abs/2501.02945](https://arxiv.org/abs/2501.02945)
- **Tóm tắt (2 câu):** `[Trong bài]` TabPFN-TS mở rộng mô hình nền tảng dữ liệu bảng TabPFN-v2 (chỉ ~11 triệu tham số, tiền huấn luyện hoàn toàn trên dữ liệu bảng tổng hợp, chưa từng thấy chuỗi thời gian) sang bài toán dự báo chuỗi thời gian bằng cách biến đổi thành hồi quy bảng với đặc trưng lịch và biến ngoại sinh. Mô hình đạt kết quả đặc biệt mạnh ở chế độ dữ liệu nhỏ, horizon ngắn và có biến ngoại sinh (covariates).
- **Phương pháp:** `[Trong bài]` Trích xuất đặc trưng thời gian nhẹ (chỉ số thời gian, mùa vụ ngày trong tuần/sin-cos) cùng các covariates để suy luận học trong ngữ cảnh (in-context learning) bằng TabPFN-v2 mà không cần tinh chỉnh gradient.
- **Dataset:** `[Trong bài]` GIFT-Eval và `fev-bench` (cả tác vụ đơn biến và có biến ngoại sinh).
- **Chỉ số:** `[Trong bài]` MASE và WQL.
- **Kết quả chính:** `[Trong bài]` Dù rất nhỏ (~11M tham số), TabPFN-TS đạt SOTA ở dự báo có covariates và ngang/vượt nhiều TSFM lớn hơn nhiều (TimesFM, Chronos đời đầu, Moirai) trên GIFT-Eval; trên `fev-bench`, việc đưa covariates vào giúp tăng Skill Score của TabPFN-TS từ 34,1% lên 42,5%. Nghiên cứu ablation cho thấy thay TabPFN bằng CatBoost trong cùng pipeline không đạt kết quả tương đương khi dữ liệu từng chuỗi ít.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` **Ứng viên cực kỳ sáng giá cho NarrativeCast**: bài toán của ta thực chất là **phân loại/hồi quy bảng trên tập nhỏ–vừa** gồm *(cặp narrative $c$, mốc thời gian $T$)* với các đặc trưng thời gian + ngữ nghĩa phong phú. So sánh **LightGBM/CatBoost vs. TabPFN-v2/TabPFN-TS vs. Chronos-2** sẽ là điểm nhấn học thuật rất mới (2025–2026) và chạy được gọn trên máy cá nhân.

### 4.5. Are Language Models Actually Useful for Time Series Forecasting? *(Bằng chứng LLM thua baseline đơn giản)*
- **Tác giả:** Mingtian Tan, Mike A. Merrill, Vinayak Gupta, Tim Althoff, Thomas Hartvigsen (2024)
- **Venue:** NeurIPS 2024 (Spotlight)
- **Link:** [https://arxiv.org/abs/2406.16964](https://arxiv.org/abs/2406.16964)
- **Tóm tắt (2 câu):** `[Trong bài]` Công trình thực hiện loạt thí nghiệm ablation nghiêm ngặt trên 3 khung dùng LLM cho chuỗi thời gian (OneFitsAll, Time-LLM, CALF) để kiểm chứng xem lõi LLM có thực sự mang lại giá trị dự báo hay không. Kết quả gây chấn động: bỏ hẳn lõi LLM hoặc thay bằng một lớp attention đơn giản cho kết quả ngang bằng hoặc tốt hơn nhiều lần với chi phí tính toán thấp hơn hẳn.
- **Phương pháp:** `[Trong bài]` Ablation thay lõi LLM tiền huấn luyện bằng khối tuyến tính/một lớp attention (`PAttn`), huấn luyện từ đầu (không pretrain), và hoán vị thứ tự đầu vào (input shuffling) trên cùng pipeline.
- **Dataset:** `[Trong bài]` Các tập chuỗi thời gian chuẩn (ETT, Weather, Traffic, Electricity, v.v.) gồm cả kịch bản few-shot.
- **Chỉ số:** `[Trong bài]` MSE, MAE và thời gian huấn luyện/suy luận.
- **Kết quả chính:** `[Trong bài]` (1) Loại bỏ LLM thường *cải thiện* sai số dự báo; (2) tiền huấn luyện ngôn ngữ không tốt hơn khởi tạo ngẫu nhiên; (3) LLM không thực sự nắm bắt phụ thuộc tuần tự chuỗi số (ít nhạy khi xáo trộn thứ tự); (4) không có lợi thế thực chất trong thiết lập few-shot dù tốn tài nguyên gấp nhiều lần.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Là **chứng cứ khoa học cấp NeurIPS Spotlight** giải thích vì sao NarrativeCast **không nên dùng LLM dự báo số chuỗi thời gian trực tiếp**, mà chỉ nên dùng mô hình ngôn ngữ/embedding ở nơi nó thực sự mạnh: *trích xuất biểu diễn ngữ nghĩa của bài đăng/cụm*, còn phần dự báo số/xác suất giao cho GBDT, Logistic/Linear, TabPFN hoặc TSFM chuyên biệt.

### 4.6. Are Transformers Effective for Time Series Forecasting? *(Bằng chứng mô hình tuyến tính thắng Transformer)*
- **Tác giả:** Ailing Zeng, Muxi Chen, Lei Zhang, Qiang Xu (2023)
- **Venue:** AAAI 2023 (arXiv 05/2022)
- **Link:** [https://arxiv.org/abs/2205.13504](https://arxiv.org/abs/2205.13504)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo đặt nghi vấn về tính phù hợp của cơ chế self-attention vốn bất biến hoán vị (permutation-invariant) đối với dữ liệu chuỗi thời gian đòi hỏi thứ tự nghiêm ngặt. Các tác giả đề xuất họ mô hình tuyến tính một lớp cực đơn giản (LTSF-Linear: DLinear, NLinear) và chứng minh chúng vượt xa các Transformer chuỗi thời gian phức tạp thời điểm đó.
- **Phương pháp:** `[Trong bài]` DLinear tách chuỗi thành xu hướng và phần dư bằng trung bình trượt rồi chiếu tuyến tính trực tiếp đa bước (Direct Multi-Step); NLinear trừ giá trị cuối để xử lý dịch chuyển phân phối trước khi chiếu tuyến tính.
- **Dataset:** `[Trong bài]` 9 tập dữ liệu thực tế (ETT, Electricity, Traffic, Weather, Exchange Rate, ILI...).
- **Chỉ số:** `[Trong bài]` MSE và MAE trên nhiều horizon.
- **Kết quả chính:** `[Trong bài]` DLinear/NLinear vượt các Transformer phức tạp (Informer, Autoformer, FEDformer, Pyraformer) trên toàn bộ 9 tập dữ liệu, nhiều trường hợp với biên độ lớn, đồng thời nhanh và nhẹ hơn nhiều lần.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Nhắc nhở sống còn khi thiết kế thực nghiệm: **luôn đưa các baseline đơn giản nhưng sắc (Persistence/Naive, Moving Average/Momentum, Logistic Regression / Ridge / DLinear)** vào bảng đối chiếu. Nếu mô hình phức tạp không thắng được chúng một cách có ý nghĩa thống kê, phải báo cáo trung thực theo `AGENTS.md`.

### 4.7. GIFT-Eval & fev-bench *(Benchmark quy mô lớn đối chiếu TSFM vs. GBDT vs. Statistical/Naive)*
- **Tác giả & Venue:**
  - **GIFT-Eval:** Taha Aksu, Gerald Woo, Juncheng Liu, Xu Liu, Chenghao Liu, Silvio Savarese, Caiming Xiong, Doyen Sahoo (2024, arXiv / NeurIPS Workshop) — [https://arxiv.org/abs/2410.10393](https://arxiv.org/abs/2410.10393)
  - **fev-bench:** Oleksandr Shchur, Abdul Fatir Ansari, Caner Turkmen, Lorenzo Stella, Nick Erickson, Pablo Guerron, Michael Bohlke-Schneider, Yuyang Wang (2025, arXiv) — [https://arxiv.org/abs/2509.26468](https://arxiv.org/abs/2509.26468)
- **Tóm tắt (2 câu):** `[Trong bài]` GIFT-Eval (28 tập, >144.000 chuỗi, 177 triệu điểm dữ liệu) và `fev-bench` (100 tác vụ thuộc 7 miền, trong đó 46 tác vụ có biến ngoại sinh) cung cấp bộ chuẩn đánh giá không rò rỉ dữ liệu tiền huấn luyện để đối chiếu công bằng giữa mô hình thống kê, GBDT (LightGBM/CatBoost), deep learning và TSFM. Cả hai đều chuẩn hóa lỗi so với Seasonal Naive và nhấn mạnh vai trò quyết định của biến ngoại sinh cùng khoảng tin cậy bootstrap.
- **Phương pháp & Chỉ số:** `[Trong bài]` GIFT-Eval dùng CRPS và median MAPE chuẩn hóa theo Seasonal Naive; `fev-bench` dùng MASE, SQL, Skill Score và Win Rate kèm khoảng tin cậy bootstrap 95%.
- **Kết quả chính:** `[Trong bài]` `fev-bench` chỉ ra rằng nhiều TSFM thuần đơn biến bị tụt lại đáng kể khi tác vụ có covariates so với các mô hình khai thác được covariates (như Chronos-2, TabPFN-TS hoặc GBDT dạng bảng); đồng thời Seasonal Naive và mô hình thống kê/ML cổ điển vẫn là đối chuẩn khó vượt trên nhiều lát cắt tần suất/horizon ngắn.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Đưa thẳng quy chuẩn **báo cáo Skill Score so với Persistence/Seasonal Naive + khoảng tin cậy bootstrap 95%** vào bảng kết quả của NarrativeCast, đồng thời chứng minh bằng ablation rằng chính **covariates ngữ nghĩa** mới tạo ra khác biệt so với chuỗi đếm đơn biến.

---

## Nhóm 5. Đánh giá: Rolling-Origin, Rò rỉ tương lai (cả LLM/Embedding Cutoff), Sự kiện hiếm & Top-K, Hiệu chuẩn xác suất, Kiểm định có phụ thuộc

### 5.1. Forecast Evaluation for Data Scientists: Common Pitfalls and Best Practices
- **Tác giả:** Hansika Hewamalage, Klaus Ackermann, Christoph Bergmeir (2023)
- **Venue:** *Data Mining and Knowledge Discovery*, Vol. 37, pp. 788–832
- **Link:** [https://doi.org/10.1007/s10618-022-00894-5](https://doi.org/10.1007/s10618-022-00894-5) | [https://arxiv.org/abs/2203.10716](https://arxiv.org/abs/2203.10716)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài hướng dẫn chuẩn mực này hệ thống hóa các lỗi đánh giá chuỗi thời gian phổ biến mà giới ML/DL hay mắc phải do bê nguyên thói quen từ thị giác máy tính và NLP. Các tác giả thiết lập quy trình tốt nhất về phân chia dữ liệu theo thời gian (rolling-origin), chọn hàm sai số tương thích với thuộc tính thống kê của chuỗi không dừng và kiểm định ý nghĩa thống kê.
- **Phương pháp:** `[Trong bài]` Phân tích lý thuyết và minh họa thực nghiệm các sai lầm thường gặp: K-fold ngẫu nhiên gây rò rỉ, chuẩn hóa/scale trước khi chia tập, dùng MAPE cho chuỗi có số 0, chỉ đánh giá trên một điểm chia duy nhất.
- **Dataset & Chỉ số:** `[Trong bài]` Minh họa trên các chuỗi không dừng/có bước ngoặt cấu trúc; hệ thống hóa MAE, RMSE, MASE, RMSSE và proper scoring rules (như Brier score cho xác suất).
- **Kết quả chính:** `[Trong bài]` Chỉ ra nhiều tuyên bố "vượt trội" trong văn liệu ML chuỗi thời gian thực chất là giả tạo do rò rỉ dữ liệu tiền xử lý, chọn sai chỉ số hoặc đánh giá một cửa sổ test may mắn.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Là **cẩm nang bắt buộc** để thiết kế giao thức **rolling-origin backtesting** trong NarrativeCast: tại mỗi mốc $T$, mọi bước (embedding normalization/PCA/UMAP, gom cụm narrative, tính phân vị chuẩn hóa đặc trưng, chọn ngưỡng, hiệu chuẩn xác suất và chọn siêu tham số) chỉ được chạm dữ liệu $\le T$.

### 5.2. Detecting Lookahead Bias in LLM Forecasts
- **Tác giả:** Zhenyu Gao, Wenxi Jiang, Yutong Yan (2025/2026)
- **Venue:** arXiv preprint (12/2025, cập nhật 2026)
- **Link:** [https://arxiv.org/abs/2512.23847](https://arxiv.org/abs/2512.23847)
- **Tóm tắt (2 câu):** `[Trong bài]` Nghiên cứu đề xuất phương pháp định lượng và kiểm định thống kê *lookahead bias* khi dùng LLM dự báo trên dữ liệu văn bản lịch sử (nơi LLM có thể đã nhớ kết cục tương lai trong quá trình tiền huấn luyện). Các tác giả giới thiệu chỉ số Lookahead Propensity (LAP) và kiểm định tương tác hồi quy để phát hiện ô nhiễm thời gian một cách ít tốn kém.
- **Phương pháp:** `[Trong bài]` Truy vấn nhắc lại chỉ theo cặp (thực thể, ngày) để ước lượng xác suất LAP rằng LLM đã nội hóa kết cục tương lai; sau đó hồi quy độ chính xác dự báo theo tương tác giữa LAP và tín hiệu dự báo của LLM.
- **Dataset:** `[Trong bài]` Tiêu đề tin tức dự báo lợi suất cổ phiếu và bản ghi cuộc họp báo cáo tài chính (earnings call) dự báo chi tiêu vốn (CapEx).
- **Chỉ số:** `[Trong bài]` Lookahead Propensity (LAP) và hệ số tương tác thống kê trong hồi quy độ chính xác.
- **Kết quả chính:** `[Trong bài]` Trên cả hai ứng dụng tài chính, lợi thế dự báo biểu kiến của LLM tập trung mạnh vào các cặp thực thể–ngày có LAP cao trong giai đoạn trước cutoff, và tương tác này mất ý nghĩa thống kê trên mẫu nằm chặt sau ngày cutoff tiền huấn luyện.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` **Điểm ăn điểm 10 trước hội đồng khó tính**: giảng viên rất dễ hỏi *"Anh dùng embedding/LLM huấn luyện tới 2024 để chạy trên dữ liệu Reddit 2023 thì có bị rò rỉ tương lai không?"*. Hai giải pháp triệt để rút ra từ bài: (1) **chọn giai đoạn dữ liệu test hoàn toàn SAU mốc phát hành của embedding model** (ví dụ dùng `all-MiniLM-L6-v2` / `e5-base-v2` phát hành 2021–2023 để đánh giá trên dữ liệu Reddit Arctic Shift / Hacker News giai đoạn **2025–2026**!); (2) nếu thử nghiệm LLM, bắt buộc kiểm tra mốc cutoff chặt hoặc áp kiểm định LAP.

### 5.3. All Leaks Count, Some Count More (TimeSPEC) & Temporal Leakage in LLM Backtesting
- **Tác giả:** Zeyu Zhang, Ryan Chen, Bradly C. Stadie (02/2026); Zeyu Zhang, Bradly C. Stadie (08/2026)
- **Venue:** arXiv 02/2026 (`2602.17234`) & *Transactions on Machine Learning Research (TMLR)* 2026 (`2608.02985`)
- **Link:** [https://arxiv.org/abs/2602.17234](https://arxiv.org/abs/2602.17234) | [https://arxiv.org/abs/2608.02985](https://arxiv.org/abs/2608.02985)
- **Tóm tắt (2 câu):** `[Trong bài]` Hai công trình chứng minh rằng phép kiểm tra phổ biến "so sánh điểm trước và sau mốc cutoff" không đủ phân biệt năng lực dự báo thật với rò rỉ thời gian do hiệu ứng gần đây (recency effect). Các tác giả đề xuất thước đo Shapley-DCLR ở mức mệnh đề lập luận, khung lọc truy xuất có giám sát thời gian TimeSPEC và điểm số hiệu chỉnh rò rỉ (leakage-adjusted scores) dùng nhóm đối chứng sạch.
- **Phương pháp:** `[Trong bài]` Tách lập luận dự báo thành các mệnh đề nguyên tử, dùng giá trị Shapley tính tỷ trọng quyết định đến từ thông tin hậu-cutoff (Shapley-DCLR); ghép kiểm chứng nguồn trước cutoff trong quá trình suy luận (TimeSPEC); kiểm định độ hồi phục liều rò rỉ bằng mô hình song sinh tiêm rò rỉ nhân tạo.
- **Dataset:** `[Trong bài]` Dự đoán phán quyết pháp lý lịch sử, dự đoán lương cầu thủ NBA và xếp hạng lợi suất cổ phiếu.
- **Chỉ số:** `[Trong bài]` Shapley-DCLR và điểm độ chính xác hiệu chỉnh rò rỉ.
- **Kết quả chính:** `[Trong bài]` Prompting và RAG không lọc thời gian đều mang rò rỉ ẩn đáng kể, đặc biệt ở các sự kiện bất ngờ từng được phủ sóng rộng; cả hai lớp bảo vệ (lọc truy xuất theo thời gian + giám sát mệnh đề) đều cần thiết để triệt tiêu ô nhiễm.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Củng cố lập luận phòng thủ chống leakage: ngay cả khi dùng embedding tĩnh không sinh lập luận, bất kỳ thành phần nào học từ dữ liệu sau thời điểm $T$ (từ vựng subword, khái niệm mới như tên sự kiện 2025) đều có thể tạo lợi thế bất công — vì vậy **khóa ngày phát hành của mọi mô hình tiền huấn luyện strictly trước ngày bắt đầu tập đánh giá** là chuẩn vàng sạch nhất.

### 5.4. Testing for Equal Predictive Accuracy with Strong Dependence
- **Tác giả:** Laura Coroneo, Fabrizio Iacone (2025)
- **Venue:** *International Journal of Forecasting*, Vol. 41, Issue 3, pp. 1073–1092 (arXiv 09/2024)
- **Link:** [https://doi.org/10.1016/j.ijforecast.2024.11.003](https://doi.org/10.1016/j.ijforecast.2024.11.003) | [https://arxiv.org/abs/2409.12662](https://arxiv.org/abs/2409.12662)
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo phân tích lý thuyết và thực nghiệm hành vi của kiểm định Diebold–Mariano (DM) kinh điển khi chuỗi chênh lệch sai số có tự tương quan thời gian mạnh. Kết quả cho thấy khi phụ thuộc chuỗi tăng cao, kiểm định DM suy giảm lực kiểm định nghiêm trọng và thậm chí gây bác bỏ giả (spurious rejections).
- **Phương pháp:** `[Trong bài]` Phân tích tiệm cận phương sai dài hạn dưới phụ thuộc mạnh (strong serial dependence) và đề xuất phương pháp chuẩn hóa/kiểm định thích hợp hơn cho so sánh độ chính xác dự báo.
- **Dataset & Chỉ số:** `[Trong bài]` Mô phỏng Monte Carlo và ứng dụng chuỗi kinh tế vĩ mô; đánh giá empirical size (tỷ lệ sai lầm loại I) và statistical power.
- **Kết quả chính:** `[Trong bài]` Chỉ ra ngưỡng tự tương quan mà tại đó DM chuẩn mất hoàn toàn độ tin cậy — tình huống xảy ra **rất thường xuyên khi đánh giá dự báo đa bước (multi-step horizon $h = 3, 7, 14$ ngày) trên các cửa sổ trượt chồng lấn nhau**.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Trong NarrativeCast, dự báo tại $T$ và $T+1$ với horizon 7 hoặc 14 ngày **chồng lấn nhau mạnh theo thời gian** và các narrative cùng ngày cũng tương quan chéo (cluster dependence). Do đó **tuyệt đối không dùng t-test độc lập hay bootstrap i.i.d.**; phải dùng **Moving Block Bootstrap theo trục thời gian** (block length $\ge h$, giữ nguyên toàn bộ tập narrative trong cùng một ngày/khối) hoặc **Diebold–Mariano hiệu chỉnh HAC/Newey–West (trễ $\ge h-1$) trên loss gộp theo từng mốc origin $T$**.

### 5.5. Calibration Methods in Imbalanced Binary Classification & The Hidden Cost of Resampling
- **Tác giả & Venue:**
  - Théo Guilbert, Olivier Caelen, Andrei Chirita, Marco Saerens (2024), *Annals of Mathematics and Artificial Intelligence*, Vol. 92, pp. 1319–1352 — [https://doi.org/10.1007/s10472-024-09952-8](https://doi.org/10.1007/s10472-024-09952-8)
  - Ze-Wen Liu (06/2026), arXiv preprint — [https://arxiv.org/abs/2606.29720](https://arxiv.org/abs/2606.29720)
- **Tóm tắt (2 câu):** `[Trong bài]` Hai công trình nghiên cứu vấn đề hiệu chuẩn xác suất (probability calibration) trong phân loại nhị phân mất cân bằng nặng (sự kiện hiếm), phân tích tại sao các kỹ thuật lấy mẫu lại (undersampling, SMOTE) làm méo nghiêm trọng xác suất đầu ra của các mô hình cây (Random Forest, GBDT). Các tác giả đề xuất phương pháp hiệu chuẩn tham số chuyên biệt cho lớp thiểu số và chứng minh hiệu quả của tái hiệu chuẩn hậu kiểm (post-hoc recalibration).
- **Phương pháp:** `[Trong bài]` Guilbert et al. (2024) phân tích dịch chuyển tiên nghiệm (prior shift) và đề xuất phương pháp hiệu chuẩn tham số (polynomial positive / exponential calibration) cùng biến thể ECE cho lớp thiểu số; Liu (2026) khảo sát hệ thống tác động của RUS và SMOTE trên tree ensembles với tỷ lệ mất cân bằng IR 1,9–70, kèm tái hiệu chuẩn Platt/Isotonic trên tập kiểm định riêng.
- **Dataset & Chỉ số:** `[Trong bài]` Các tập phân loại nhị phân mất cân bằng đa lĩnh vực; dùng Brier Score, ECE, AUC.
- **Kết quả chính:** `[Trong bài]` Liu (2026) chỉ ra Random Undersampling (RUS) có thể làm ECE bùng nổ cực nặng (từ ~0,008 lên tới ~0,395 khi IR cao); SMOTE ít hại hiệu chuẩn hơn RUS; áp dụng tái hiệu chuẩn hậu kiểm (Platt scaling / Isotonic regression) trên tập validation tách biệt giúp giảm ECE tới 66% mà hầu như không tổn hại AUC. Ngoài ra, văn liệu gần đây cũng cảnh báo ECE chia ngăn đều (equal-width) che giấu lỗi hiệu chuẩn ở lớp dương hiếm vì phần lớn mẫu dồn về ngăn gần 0.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Vì narrative bùng phát là **sự kiện hiếm**, trong NarrativeCast: (1) ưu tiên **không undersample** (hoặc nếu cân bằng trọng số/resampling thì bắt buộc tái hiệu chuẩn hậu kiểm theo thời gian trên cửa sổ validation quá khứ $\le T$); (2) đánh giá hiệu chuẩn bằng **Brier Score + Brier Skill Score (so với base rate) + Adaptive/Positive-class ECE** kèm đường cong tin cậy (reliability diagram).

### 5.6. `[Nền tảng — 2015]` The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets
- **Tác giả:** Takaya Saito, Marc Rehmsmeier (2015)
- **Venue:** *PLOS ONE*, 10(3): e0118432
- **Link:** [https://doi.org/10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432)
- **Lý do giữ công trình trước 2023:** `[Suy luận cho NarrativeCast]` Là chứng minh toán học–trực quan kinh điển, được trích dẫn tiêu chuẩn khi biện luận chọn **PR-AUC (Average Precision)** thay vì chỉ dựa vào ROC-AUC cho bài toán mất cân bằng lớp.
- **Tóm tắt (2 câu):** `[Trong bài]` Bài báo chứng minh bằng mô phỏng và dữ liệu thực rằng đường cong ROC dễ tạo ấn tượng lạc quan giả trên tập dữ liệu mất cân bằng do tỷ lệ True Negatives áp đảo mẫu số của False Positive Rate. Ngược lại, đường cong Precision–Recall (PRC) phản ánh trực tiếp độ chính xác dự báo trên lớp dương hiếm.
- **Phương pháp, Dataset & Chỉ số:** `[Trong bài]` So sánh ROC-AUC và PR-AUC trên dữ liệu mô phỏng thay đổi tỷ lệ lớp và dữ liệu thực tế sinh học; chỉ ra baseline ngẫu nhiên của PR-AUC bằng đúng tỷ lệ lớp dương (prevalence), không phải 0,5.
- **Kết quả chính:** `[Trong bài]` Các mô hình khác biệt rất lớn về hiệu dụng thực tế ở vùng đầu danh sách (Top-K) có thể có ROC-AUC gần như giống hệt nhau nhưng tách biệt rõ rệt trên PR-AUC.
- **Điểm áp dụng được:** `[Suy luận cho NarrativeCast]` Bắt buộc đặt **PR-AUC, Precision@K, Recall@K, NDCG@K** (tính trên từng mốc $T$ rồi lấy trung bình theo thời gian) làm chỉ số chính song song với Brier Score/ECE; chỉ để ROC-AUC làm chỉ số phụ để đối chiếu với các bài cũ (như Gerard et al. 2025).

---

## Nhóm 6. Tập dữ liệu mạng xã hội công khai, tải miễn phí, đầy đủ văn bản ($\ge 6$ tháng liên tục, đủ dày theo ngày)

| Nền tảng / Bộ dữ liệu | Link / DOI chính thức | Khoảng thời gian | Kích thước & mật độ | Giấy phép / Điều khoản | Rủi ro & Đánh giá cho NarrativeCast |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Reddit — Arctic Shift** *(Kế thừa Pushshift)* | GitHub: `https://github.com/ArthurHeitmann/arctic_shift`<br>API/Web: `https://arctic-shift.photon-reddit.com`<br>Parquet HF: `open-index/arctic` | **2005 – đầu 2026** (liên tục >20 năm; dễ cắt lát 2024–2026 dài 12–24 tháng) | Hàng tỷ submissions & comments (nhiều TB toàn bộ; lọc theo 5–20 subreddit theo chủ đề cho **vài trăm – vài nghìn bài/ngày**, rất gọn cho máy cá nhân) | Dữ liệu công khai Reddit do cộng đồng lưu trữ; **có cơ chế opt-out/xóa dữ liệu theo yêu cầu người dùng** (Arctic Shift removal mechanism). Phục vụ nghiên cứu phi thương mại; cần ẩn danh tác giả (`author` hash) theo đạo đức dữ liệu. | **Rủi ro:** Điều khoản API chính thức của Reddit siết chặt thương mại/AI training; một số bài có `[deleted]`/`[removed]`.<br>**Ưu thế lớn nhất cho NarrativeCast:** `[Suy luận]` Có **dữ liệu 2025–2026** (sau cutoff của embedding 2022–2023 → **chống rò rỉ embedding tuyệt đối**), có cấu trúc subreddit/score/num_comments rất giàu metadata, và lọc theo miền (ví dụ AI/tech, tài chính, y tế, game) cho mật độ ngày cực đẹp. |
| **2. Bluesky — "I'm in the Bluesky Tonight"** *(Failla & Rossetti, 2024)* | Zenodo: [https://doi.org/10.5281/zenodo.11082878](https://doi.org/10.5281/zenodo.11082878)<br>Bài báo (PLOS ONE): [https://doi.org/10.1371/journal.pone.0310330](https://doi.org/10.1371/journal.pone.0310330)<br>arXiv: [https://arxiv.org/abs/2404.18984](https://arxiv.org/abs/2404.18984) | **~1 năm liên tục** đến 21/03/2024 | **235.567.116 bài đăng** của >4 triệu người dùng (~81% tài khoản Bluesky thời điểm thu thập), đầy đủ văn bản + replies/reposts/quotes/likes + 11 feed chủ đề + nhãn cảm xúc RoBERTa cho tiếng Anh | Phát hành mở cho nghiên cứu học thuật trên Zenodo (kèm bài peer-reviewed trên PLOS ONE 2024) | **Rủi ro:** Dung lượng tải lớn; mốc kết thúc 03/2024 nên **trùng trước cutoff của LLM/embedding 2024–2025** (phải dùng embedding phát hành $\le$ đầu 2023 để tránh rò rỉ); nền tảng đang tăng trưởng đột biến nên có xu hướng không dừng (non-stationary growth trend) cần chuẩn hóa tỷ trọng theo tổng volume ngày.<br>**Điểm mạnh:** Có cả **đồ thị tương tác** (reply/repost/quote) để thử đặc trưng mạng kiểu Gerard et al. (2025). |
| **3. Multi-platform — MADOC** *(Reddit + Bluesky + Voat + Koo; Mitrović Dankulov et al., 2025)* | Zenodo: [https://doi.org/10.5281/zenodo.14637314](https://doi.org/10.5281/zenodo.14637314)<br>arXiv: [https://arxiv.org/abs/2501.12886](https://arxiv.org/abs/2501.12886) | **2012 – 2024** (Reddit 2014–2020, Voat 2013–2020, Koo 2020–2023, Bluesky 2023–2024) | **18,9 triệu bài đăng**, **236 triệu bình luận**, 23,1 triệu người dùng duy nhất trên 4 nền tảng, chuẩn hóa schema chung | **CC BY 4.0** (cực kỳ rõ ràng, an toàn về mặt pháp lý học thuật) | **Rủi ro:** Các nền tảng không trùng hoàn toàn cùng một giai đoạn 2025–2026 (dễ vướng cutoff của mô hình tiền huấn luyện mới); Voat và Koo đã đóng cửa.<br>**Điểm mạnh:** Giấy phép CC BY 4.0 sạch tuyệt đối, có sẵn schema đồng nhất cho thử nghiệm kiểm tra độ tổng quát đa nền tảng. |
| **4. Hacker News — BigQuery Public Dataset / Hugging Face Parquet / ClickHouse** | BigQuery: `bigquery-public-data.hacker_news.full`<br>HF Parquet: `typedef-ai/hacker-news-dataset`<br>ClickHouse public demo archive | **2006 – hiện tại (2026)**, đồng bộ hằng ngày từ HN Firebase API | Hàng chục triệu stories & comments (mỗi ngày hàng nghìn stories + bình luận tiếng Anh, chất lượng văn bản cao, có `score`, `descendants`, `time`, `title`, `text`, `url`) | Cung cấp "AS IS" theo điều khoản HN API & Google Cloud Public Datasets (miễn phí trong hạn mức 1 TB query/tháng của BigQuery hoặc tải Parquet trực tiếp từ HF) | **Rủi ro:** Lệch nhân khẩu học mạnh về cộng đồng công nghệ/khởi nghiệp; nhiều story chỉ có tiêu đề ngắn + URL (không có body text trừ `Ask HN`/`Show HN` và comments).<br>**Điểm mạnh:** `[Suy luận]` **Tập phụ (secondary benchmark) xuất sắc** cho NarrativeCast để chứng minh độ tổng quát (generalization): tải cực nhanh, sạch, liên tục đến 2026 (zero embedding leakage), và biến động narrative công nghệ/AI cực rõ! |
| **5. Telegram — TGDataset** *(La Morgia et al., KDD 2025)* | Zenodo: [https://doi.org/10.5281/zenodo.7640712](https://doi.org/10.5281/zenodo.7640712)<br>KDD DOI: [https://doi.org/10.1145/3690624.3709397](https://doi.org/10.1145/3690624.3709397)<br>GitHub: `SystemsLab-Sapienza/TGDataset` | Ảnh chụp đa năm kéo dài tới ngưỡng phát hành (bài KDD 2025) | Hàng chục nghìn kênh công khai, hàng trăm triệu tin nhắn; ~460 GB giải nén (**~71 GB file nén** gồm 4 phần) | **CC BY 4.0** | **Rủi ro:** File nén 71 GB nặng lưu trữ; đa ngôn ngữ pha trộn mạnh (Nga, Anh, Ba Tư, Ả Rập...) đòi hỏi lọc ngôn ngữ chặt; nhiều kênh spam/crypto/tin giả; mốc dữ liệu cũ hơn 2025 nên cần cẩn trọng cutoff embedding. |
| **6. Mastodon / Fediverse** *(Đánh giá thực trạng 2024–2026)* | Ví dụ: *Bot Into The Fediverse* (Zenodo 2025) hoặc các tập hashtag hẹp (Zenodo record 8252443) | Đa số tập công khai học thuật chỉ kéo dài **1–6 tháng** (ví dụ 01–02/2025) | Phân mảnh theo từng instance; nhiều tập mới **chỉ phát hành embedding/metadata, loại bỏ raw text** | Thường CC BY nhưng chịu ràng buộc GDPR và quy tắc chống thu thập (opt-out / `robots.txt`) của từng quản trị viên instance | **Rủi ro cao — KHÔNG khuyến nghị làm tập chính:** `[Suy luận]` Khó tìm tập công khai dài $\ge 6$ tháng liên tục có đầy đủ raw text mà không vướng tranh cãi đạo đức/quyền riêng tư của cộng đồng Fediverse. |

> **Khuyến nghị chọn dữ liệu cho NarrativeCast (`[Suy luận]`):**
> - **Tập chính:** **Reddit (Arctic Shift)** giai đoạn **12–18 tháng gần đây (ví dụ 01/2025 – 06/2026)** trên một cụm subreddit liên thông theo chủ đề giàu biến động narrative (ví dụ hệ sinh thái AI/công nghệ hoặc chính sách/kinh tế), kết hợp với embedding model phát hành trước 2024 (như `intfloat/e5-base-v2` hoặc `BAAI/bge-base-en-v1.5` phát hành 2023) → đảm bảo **tuyệt đối không rò rỉ cutoff**, đủ dày theo ngày, đầy đủ metadata (subreddit, score, comments, ẩn danh tác giả).
> - **Tập kiểm chứng chéo (tùy chọn tăng điểm 10):** **Hacker News (2025–2026)** từ Hugging Face Parquet / BigQuery để kiểm tra pipeline trên nền tảng thứ hai không có cấu trúc subreddit, hoặc lát cắt 1 năm từ **Bluesky (Failla & Rossetti, 2024)** nếu muốn đánh giá thêm đặc trưng đồ thị lan truyền (khi dùng embedding phát hành $\le 2022$ như `all-MiniLM-L6-v2` để không rò rỉ).

---

## Tổng hợp Chiến lược cho NarrativeCast

### 1. Các Baseline thường dùng (từ đơn giản đến mạnh)

`[Suy luận tổng hợp từ 6 nhóm tài liệu]` Để đạt tiêu chuẩn hội đồng khó tính (`AGENTS.md`), cần tổ chức hệ thống baseline theo **2 tầng tách biệt**:

**Tầng A — Phát hiện & theo dõi Narrative (kiểm chứng chất lượng + độ ổn định):**
1. **Static-Window TF-IDF + K-Means / Online NMF** (baseline từ vựng cổ điển không dùng dense semantic representation).
2. **Online Embedding Clustering (BERTopic-style HDBSCAN / DP-Means theo Hanley et al. 2025) + Centroid Cosine/Hungarian Matching** (tạo chuỗi thời gian narrative không rò rỉ).
3. **BERTrend Weak-Signal Scoring (Boutaleb et al., 2024)** — đối chuẩn trực tiếp cho bài toán phát hiện tín hiệu yếu dựa trên điểm phổ biến động + exponential decay.

**Tầng B — Dự báo Narrative nổi bật ở horizon $h \in \{3, 7, 14\}$ ngày (đánh giá PR-AUC, Top-K, Brier, ECE):**
1. **Baseline tầm thường / Heuristic (bắt buộc phải thắng):**
   - *Persistence / Naive:* Xếp hạng theo mức độ nổi bật (volume/share) tại $T$.
   - *Momentum / Velocity Heuristic:* Xếp hạng theo tốc độ tăng trưởng 3–7 ngày gần nhất hoặc điểm weak-signal của **BERTrend** / trọng số **Kleinberg Burst** tính trên lịch sử $\le T$.
2. **Baseline chỉ dùng chuỗi thời gian (Temporal-only — cốt lõi cho Ablation):**
   - *Regularized Logistic Regression / Ridge* trên các đặc trưng trễ (lags, rolling mean/std, acceleration, mùa vụ ngày trong tuần).
   - *DLinear / NLinear* (Zeng et al., 2023) hoặc *AutoETS / Seasonal Naive* (quy chuẩn từ GIFT-Eval / `fev-bench`) chuyển sang xác suất vượt ngưỡng.
   - *GBDT (LightGBM / CatBoost) chỉ dùng đặc trưng thời gian + độ lớn (Temporal-only)*.
   - *Zero-shot TSFM đơn biến:* **Chronos / Chronos-2 (univariate)** (Ansari et al., 2024/2025) để xử lý narrative lịch sử ngắn.
3. **Mô hình chính kết hợp Temporal + Semantic (+ Network/Community nếu có):**
   - *GBDT (LightGBM / CatBoost)* trên đặc trưng **Temporal + Semantic** (độ trôi centroid $\Delta \mathbf{c}_t$, độ phân tán nội cụm / coherence nội tại, độ mới ngữ nghĩa so với nền lịch sử, tốc độ lan sang subreddit/nhóm tác giả mới, cảm xúc/độ tranh cãi), kèm **post-hoc calibration** (Platt/Isotonic fit trên validation quá khứ $\le T$).
   - *TabPFN-v2 / TabPFN-TS* (Hoo et al., 2025/2026) trên cùng bảng đặc trưng (đặc biệt mạnh ở chế độ ít mẫu).
   - *Chronos-2 với past covariates ngữ nghĩa* (Ansari et al., 2025) — đối chiếu TSFM đa biến/covariate với GBDT.

### 2. Khoảng trống nghiên cứu (Research Gaps)

`[Suy luận đối chiếu từ văn liệu 2023–2026]`
1. **Đứt gãy giữa "phát hiện tín hiệu yếu" và "dự báo có xác suất kiểm chứng được ở đa horizon":** Các hệ thống theo dõi narrative/xu hướng nổi bật như **BERTrend (2024)** và **Hanley et al. (2025)** chủ yếu dừng ở phát hiện/mô tả quỹ đạo hoặc đánh giá case study hồi cứu; thiếu khung học có giám sát/xác suất dự báo trước 3/7/14 ngày kèm kiểm chứng nhân quả đúng–sai bằng PR-AUC, Precision@K và hiệu chuẩn xác suất (Brier/ECE).
2. **Thiếu bằng chứng Ablation chặt chẽ về giá trị gia tăng của *động lực ngữ nghĩa* (temporal semantic dynamics):** Phần lớn công trình chỉ dùng embedding để *gom cụm* ra chuỗi đếm rồi dự báo bằng chuỗi số, hoặc chỉ dùng LLM sinh lý do cho từng hashtag tĩnh (**BuzzProphet, 2025**). Rất ít nghiên cứu tách bạch bằng ablation xem *các đặc trưng động lực ngữ nghĩa* (centroid drift, semantic dispersion/tightening, novelty so với nền, tốc độ lan tỏa xuyên cộng đồng) có thực sự cải thiện dự báo có ý nghĩa thống kê so với *temporal-only* hay không.
3. **Rò rỉ tương lai kép (Double Leakage) bị bỏ sót trong văn liệu mạng xã hội:** Nhiều nghiên cứu vẫn (a) chạy BERTopic/clustering trên toàn bộ tập dữ liệu rồi mới chia train/test cho bộ dự báo (rò rỉ cụm tương lai), và (b) dùng LLM/embedding có mốc tiền huấn luyện *sau* dữ liệu đánh giá (như Gao et al. 2025 và Zhang & Stadie 2026 mới chỉ ra).
4. **Đánh giá mất cân bằng & phụ thuộc thời gian còn lỏng lẻo:** Nhiều bài dự đoán narrative mới nổi (ví dụ Gerard et al. 2025, Karumuri et al. 2026) báo cáo chủ yếu ROC-AUC mà thiếu PR-AUC, thiếu hiệu chuẩn xác suất cho sự kiện hiếm (Guilbert et al. 2024; Liu 2026) và thiếu kiểm định thống kê chống tự tương quan đa bước (Coroneo & Iacone 2025).

### 3. Những công trình gần đề tài đến mức **phải so sánh trực tiếp**

1. **Boutaleb, Picault & Grosjean (2024) — *BERTrend* (`arXiv:2411.05930`):**
   - **Vì sao sát nhất:** Cùng bài toán phát hiện xu hướng/chủ đề mới nổi từ luồng văn bản theo thời gian bằng online neural topic modeling, ghép cụm qua cửa sổ, và phân loại weak/strong signal.
   - **Cách so sánh trực tiếp:** Cài đặt lại cơ chế chấm điểm phổ biến động + exponential decay + phân loại weak signal của BERTrend trên đúng tập dữ liệu và rolling-origin splits của NarrativeCast để làm baseline xếp hạng Top-K và dự báo narrative nổi bật ở $h = 3, 7, 14$ ngày.
2. **Gerard, Luceri, Blas & Ferrara (2025) — *Cross-Platform Narrative Prediction* (`arXiv:2510.09464`):**
   - **Vì sao sát nhất:** Trực tiếp dự đoán *emerging narratives* trên mạng xã hội mô phỏng dòng thời gian thực bằng tín hiệu tham gia diễn ngôn.
   - **Cách so sánh trực tiếp:** Khi làm trên Reddit (nhiều subreddit đóng vai trò các cộng đồng tương tự "nền tảng con"), có thể tái hiện phiên bản đơn nền tảng của đặc trưng **mạng đồng tham gia (co-participation / cross-community discourse proximity)** để đối chiếu trực tiếp với đặc trưng động lực ngữ nghĩa của NarrativeCast.
3. **Xu et al. (2025) — *BuzzProphet* (`arXiv:2510.08481`) & Tan et al. (2024) (`arXiv:2406.16964`):**
   - **Vì sao sát nhất:** Đại diện cho nhánh dự báo độ phổ biến ở mức chủ đề/hashtag bằng kết hợp ngữ nghĩa + GBDT và lời cảnh báo chống dùng LLM làm bộ dự báo số trực tiếp.
   - **Cách so sánh trực tiếp:** Đối chiếu kiến trúc *Temporal-only GBDT* vs. *Temporal + Embedding Semantic GBDT* vs. *TabPFN-TS* vs. *Chronos-2*, kiểm chứng rõ thành phần ngữ nghĩa thực sự mang lại lợi ích ở horizon nào (3, 7 hay 14 ngày).
4. **Hanley, Okabe & Durumeric (2025) — *Tracking News Narratives* (`arXiv:2501.09102`) & Onah et al. (2025) (`arXiv:2508.00710`):**
   - **Vì sao sát nhất:** Đại diện cho hai phương án mạnh nhất ở tầng phát hiện & theo dõi narrative không rò rỉ (**DP-Means online trên embedding** vs. **BERTopic/HDBSCAN theo cửa sổ trượt + centroid matching**).
   - **Cách so sánh trực tiếp:** So sánh trực tiếp độ ổn định cụm (TTQ/TTC theo James et al., 2024) và tác động hạ nguồn lên PR-AUC/Brier giữa 2 cơ chế gom cụm/theo dõi này.

---

## Phụ lục: Tài liệu tham khảo (BibTeX)

```bibtex
% ==================== NHÓM 1: EMERGING NARRATIVE / TOPIC / BURST PREDICTION ====================

@inproceedings{boutaleb2024bertrend,
  title     = {{BERTrend}: Neural Topic Modeling for Emerging Trends Detection},
  author    = {Boutaleb, Allaa and Picault, J{\'e}r{\^o}me and Grosjean, Guillaume},
  booktitle = {Proceedings of the Workshop on the Future of Event Detection (FuturED) at EMNLP 2024},
  year      = {2024},
  eprint    = {2411.05930},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2411.05930}
}

@article{gerard2025crossplatform,
  title     = {Cross-Platform Narrative Prediction: Leveraging Platform-Invariant Discourse Networks},
  author    = {Gerard, Patrick and Luceri, Luca and Blas, Leonardo and Ferrara, Emilio},
  journal   = {arXiv preprint arXiv:2510.09464},
  year      = {2025},
  url       = {https://arxiv.org/abs/2510.09464}
}

@article{xu2025forecasting,
  title     = {Forecasting the Buzz: Enriching Hashtag Popularity Prediction with {LLM} Reasoning},
  author    = {Xu, Yifei and Wu, Jiaying and Wan, Herun and Li, Yang and Hou, Zhen and Kan, Min-Yen},
  journal   = {arXiv preprint arXiv:2510.08481},
  year      = {2025},
  url       = {https://arxiv.org/abs/2510.08481}
}

@article{karumuri2026investigating,
  title     = {Investigating Forecasting Capabilities of Narrative Networks on Emerging Stories},
  author    = {Karumuri, Ravi Teja and Corman, Steven and Liu, Huan and Garland, Joshua},
  journal   = {arXiv preprint arXiv:2610.35628},
  year      = {2026},
  url       = {https://arxiv.org/abs/2610.35628}
}

@article{hanley2025tracking,
  title     = {Tracking the Takes and Trajectories of English-Language News Narratives across Trustworthy and Worrisome Websites},
  author    = {Hanley, Hans W. A. and Okabe, Emily and Durumeric, Zakir},
  journal   = {arXiv preprint arXiv:2501.09102},
  year      = {2025},
  url       = {https://arxiv.org/abs/2501.09102}
}

@article{kleinberg2003bursty,
  title     = {Bursty and Hierarchical Structure in Streams},
  author    = {Kleinberg, Jon},
  journal   = {Data Mining and Knowledge Discovery},
  volume    = {7},
  number    = {4},
  pages     = {373--397},
  year      = {2003},
  doi       = {10.1023/A:1024940629314}
}

% ==================== NHÓM 2: NARRATIVE DETECTION & TOPIC VS NARRATIVE ====================

@article{keithnorambuena2023survey,
  title     = {A Survey on Event-Based News Narrative Extraction},
  author    = {Keith-Norambuena, Brian Felipe and Mitra, Tanushree and North, Chris},
  journal   = {ACM Computing Surveys},
  volume    = {55},
  number    = {14s},
  pages     = {1--39},
  year      = {2023},
  doi       = {10.1145/3584741},
  url       = {https://arxiv.org/abs/2302.08351}
}

@inproceedings{piskorski2025semeval,
  title     = {{SemEval}-2025 Task 10: Multilingual Characterization and Extraction of Narratives from Online News},
  author    = {Piskorski, Jakub and Mahmoud, Tarek and Nikolaidis, Nikolaos and Campos, Ricardo and Jorge, Al{\'\i}pio and Dimitrov, Dimitar and Silvano, Purifica{\c{c}}{\~a}o and Yangarber, Roman and Sharma, Shivam and Chakraborty, Tanmoy and Guimar{\~a}es, Nuno and Sartori, Elisa and Stefanovitch, Nicolas and Xie, Zhuohan and Nakov, Preslav and Da San Martino, Giovanni},
  booktitle = {Proceedings of the 19th International Workshop on Semantic Evaluation (SemEval-2025)},
  year      = {2025},
  url       = {https://aclanthology.org/2025.semeval-1.331/}
}

@inproceedings{pham2024topicgpt,
  title     = {{TopicGPT}: A Prompt-based Topic Modeling Framework},
  author    = {Pham, Chau Minh and Hoyle, Alexander and Sun, Simeng and Resnik, Philip and Iyyer, Mohit},
  booktitle = {Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics (NAACL)},
  year      = {2024},
  eprint    = {2311.01449},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2311.01449}
}

@inproceedings{lam2024concept,
  title     = {Concept Induction: Analyzing Unstructured Text with High-Level Concepts Using {LLooM}},
  author    = {Lam, Michelle S. and Teoh, Janice and Landay, James A. and Heer, Jeffrey and Bernstein, Michael S.},
  booktitle = {Proceedings of the CHI Conference on Human Factors in Computing Systems (CHI 2024)},
  year      = {2024},
  eprint    = {2404.12259},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2404.12259}
}

@inproceedings{piper2021narrative,
  title     = {Narrative Theory for Computational Narrative Understanding},
  author    = {Piper, Andrew and So, Richard Jean and Bamman, David},
  booktitle = {Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
  pages     = {298--311},
  year      = {2021},
  doi       = {10.18653/v1/2021.emnlp-main.26}
}

@article{grootendorst2022bertopic,
  title     = {{BERTopic}: Neural Topic Modeling with a Class-Based {TF-IDF} Procedure},
  author    = {Grootendorst, Maarten},
  journal   = {arXiv preprint arXiv:2203.05794},
  year      = {2022},
  url       = {https://arxiv.org/abs/2203.05794}
}

% ==================== NHÓM 3: DYNAMIC/ONLINE TOPIC TRACKING & STABILITY ====================

@inproceedings{james2024evaluating,
  title     = {Evaluating Dynamic Topic Models},
  author    = {James, Charu Karakkaparambil and Nagda, Mayank Kumar and Ghassemi, Nooshin Haji and Kloft, Marius and Fellenz, Sophie},
  booktitle = {Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL)},
  year      = {2024},
  eprint    = {2309.08627},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2309.08627}
}

@inproceedings{wu2024chainfree,
  title     = {Modeling Dynamic Topics in Chain-Free Fashion by Evolution-Tracking Contrastive Learning and Unassociated Word Exclusion},
  author    = {Wu, Xiaobao and Dong, Xinshuai and Pan, Liangming and Nguyen, Thong and Luu, Anh Tuan},
  booktitle = {Findings of the Association for Computational Linguistics: ACL 2024},
  year      = {2024},
  eprint    = {2405.17957},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2405.17957}
}

@article{onah2025experimental,
  title     = {Experimental Evaluation of Dynamic Topic Modeling Algorithms},
  author    = {Onah, Ngozichukwuka and Steinmetz, Nadine and Al-Sayeh, Hani and Sattler, Kai-Uwe},
  journal   = {arXiv preprint arXiv:2508.00710},
  year      = {2025},
  url       = {https://arxiv.org/abs/2508.00710}
}

@article{wu2024survey,
  title     = {A Survey on Neural Topic Models: Methods, Applications, and Challenges},
  author    = {Wu, Xiaobao and Nguyen, Thong and Luu, Anh Tuan},
  journal   = {Artificial Intelligence Review},
  year      = {2024},
  eprint    = {2401.15351},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2401.15351}
}

% ==================== NHÓM 4: FORECASTING MODELS, TSFMs & SIMPLE BASELINES ====================

@article{ansari2024chronos,
  title     = {Chronos: Learning the Language of Time Series},
  author    = {Ansari, Abdul Fatir and Stella, Lorenzo and Turkmen, Caner and Zhang, Xiyuan and Mercado, Pedro and Shen, Huibin and Shchur, Oleksandr and Rangapuram, Syama Sundar and Arango, Sebastian Pineda and Kapoor, Shubham and Zschiegner, Jasper and Maddix, Danielle C. and Wang, Hao and Mahoney, Michael W. and Torkkola, Kari and Wilson, Andrew Gordon and Bohlke-Schneider, Michael and Wang, Yuyang},
  journal   = {Transactions on Machine Learning Research},
  year      = {2024},
  eprint    = {2403.07815},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2403.07815}
}

@article{ansari2025chronos2,
  title     = {Chronos-2: From Univariate to Universal Forecasting},
  author    = {Ansari, Abdul Fatir and Shchur, Oleksandr and K{\"u}ken, Jaris and Auer, Andreas and Han, Boran and Mercado, Pedro and Rangapuram, Syama Sundar and Shen, Huibin and Stella, Lorenzo and Zhang, Xiyuan and Goswami, Mononito and Kapoor, Shubham and Maddix, Danielle C. and Guerron, Pablo and Hu, Tony and Yin, Junming and Erickson, Nick and Desai, Prateek Mutalik and Wang, Hao and Rangwala, Huzefa and Karypis, George and Wang, Yuyang and Bohlke-Schneider, Michael},
  journal   = {arXiv preprint arXiv:2510.15821},
  year      = {2025},
  url       = {https://arxiv.org/abs/2510.15821}
}

@inproceedings{das2024timesfm,
  title     = {A Decoder-Only Foundation Model for Time-Series Forecasting},
  author    = {Das, Abhimanyu and Kong, Weihao and Sen, Rajat and Zhou, Yichen},
  booktitle = {Proceedings of the 41st International Conference on Machine Learning (ICML)},
  series    = {PMLR},
  volume    = {235},
  pages     = {10148--10167},
  year      = {2024},
  url       = {https://arxiv.org/abs/2310.10688}
}

@inproceedings{woo2024moirai,
  title     = {Unified Training of Universal Time Series Forecasting Transformers},
  author    = {Woo, Gerald and Liu, Chenghao and Kumar, Akshat and Xiong, Caiming and Savarese, Silvio and Sahoo, Doyen},
  booktitle = {Proceedings of the 41st International Conference on Machine Learning (ICML)},
  year      = {2024},
  eprint    = {2402.02592},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2402.02592}
}

@article{hoo2026tabpfnts,
  title     = {From Tables to Time: Extending {TabPFN}-v2 to Time Series Forecasting},
  author    = {Hoo, Shi Bin and M{\"u}ller, Samuel and Salinas, David and Hutter, Frank},
  journal   = {Transactions on Machine Learning Research},
  year      = {2026},
  eprint    = {2501.02945},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2501.02945}
}

@inproceedings{tan2024language,
  title     = {Are Language Models Actually Useful for Time Series Forecasting?},
  author    = {Tan, Mingtian and Merrill, Mike A. and Gupta, Vinayak and Althoff, Tim and Hartvigsen, Thomas},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2024},
  eprint    = {2406.16964},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2406.16964}
}

@inproceedings{zeng2023transformers,
  title     = {Are Transformers Effective for Time Series Forecasting?},
  author    = {Zeng, Ailing and Chen, Muxi and Zhang, Lei and Xu, Qiang},
  booktitle = {Proceedings of the AAAI Conference on Artificial Intelligence},
  volume    = {37},
  number    = {9},
  pages     = {11121--11128},
  year      = {2023},
  url       = {https://arxiv.org/abs/2205.13504}
}

@article{aksu2024gifteval,
  title     = {{GIFT-Eval}: A Benchmark For General Time Series Forecasting Model Evaluation},
  author    = {Aksu, Taha and Woo, Gerald and Liu, Juncheng and Liu, Xu and Liu, Chenghao and Savarese, Silvio and Xiong, Caiming and Sahoo, Doyen},
  journal   = {arXiv preprint arXiv:2410.10393},
  year      = {2024},
  url       = {https://arxiv.org/abs/2410.10393}
}

@article{shchur2025fevbench,
  title     = {fev-bench: A Realistic Benchmark for Time Series Forecasting},
  author    = {Shchur, Oleksandr and Ansari, Abdul Fatir and Turkmen, Caner and Stella, Lorenzo and Erickson, Nick and Guerron, Pablo and Bohlke-Schneider, Michael and Wang, Yuyang},
  journal   = {arXiv preprint arXiv:2509.26468},
  year      = {2025},
  url       = {https://arxiv.org/abs/2509.26468}
}

% ==================== NHÓM 5: EVALUATION, LEAKAGE, CALIBRATION & TESTING ====================

@article{hewamalage2023forecast,
  title     = {Forecast Evaluation for Data Scientists: Common Pitfalls and Best Practices},
  author    = {Hewamalage, Hansika and Ackermann, Klaus and Bergmeir, Christoph},
  journal   = {Data Mining and Knowledge Discovery},
  volume    = {37},
  pages     = {788--832},
  year      = {2023},
  doi       = {10.1007/s10618-022-00894-5},
  url       = {https://arxiv.org/abs/2203.10716}
}

@article{gao2025detecting,
  title     = {Detecting Lookahead Bias in {LLM} Forecasts},
  author    = {Gao, Zhenyu and Jiang, Wenxi and Yan, Yutong},
  journal   = {arXiv preprint arXiv:2512.23847},
  year      = {2025},
  url       = {https://arxiv.org/abs/2512.23847}
}

@article{zhang2026allleaks,
  title     = {All Leaks Count, Some Count More: Interpretable Temporal Contamination Detection and Mitigation in {LLM} Backtesting},
  author    = {Zhang, Zeyu and Chen, Ryan and Stadie, Bradly C.},
  journal   = {arXiv preprint arXiv:2602.17234},
  year      = {2026},
  url       = {https://arxiv.org/abs/2602.17234}
}

@article{zhang2026temporalleakage,
  title     = {Temporal Leakage in {LLM} Backtesting: Measurement, Validation, and Adjusted Scores},
  author    = {Zhang, Zeyu and Stadie, Bradly C.},
  journal   = {Transactions on Machine Learning Research},
  year      = {2026},
  eprint    = {2608.02985},
  archivePrefix = {arXiv},
  url       = {https://arxiv.org/abs/2608.02985}
}

@article{coroneo2025testing,
  title     = {Testing for Equal Predictive Accuracy with Strong Dependence},
  author    = {Coroneo, Laura and Iacone, Fabrizio},
  journal   = {International Journal of Forecasting},
  volume    = {41},
  number    = {3},
  pages     = {1073--1092},
  year      = {2025},
  doi       = {10.1016/j.ijforecast.2024.11.003},
  url       = {https://arxiv.org/abs/2409.12662}
}

@article{guilbert2024calibration,
  title     = {Calibration Methods in Imbalanced Binary Classification},
  author    = {Guilbert, Th{\'e}o and Caelen, Olivier and Chirita, Andrei and Saerens, Marco},
  journal   = {Annals of Mathematics and Artificial Intelligence},
  volume    = {92},
  pages     = {1319--1352},
  year      = {2024},
  doi       = {10.1007/s10472-024-09952-8}
}

@article{liu2026hidden,
  title     = {The Hidden Cost of Resampling: How Imbalance Correction Degrades Probability Calibration in Tree Ensembles},
  author    = {Liu, Ze-Wen},
  journal   = {arXiv preprint arXiv:2606.29720},
  year      = {2026},
  url       = {https://arxiv.org/abs/2606.29720}
}

@article{saito2015precision,
  title     = {The Precision-Recall Plot Is More Informative than the {ROC} Plot When Evaluating Binary Classifiers on Imbalanced Datasets},
  author    = {Saito, Takaya and Rehmsmeier, Marc},
  journal   = {PLOS ONE},
  volume    = {10},
  number    = {3},
  pages     = {e0118432},
  year      = {2015},
  doi       = {10.1371/journal.pone.0118432}
}

% ==================== NHÓM 6: PUBLIC SOCIAL MEDIA DATASETS ====================

@article{failla2024bluesky,
  title     = {"I'm in the Bluesky Tonight": Insights from a Year's Worth of Social Data},
  author    = {Failla, Andrea and Rossetti, Giulio},
  journal   = {PLOS ONE},
  volume    = {19},
  number    = {11},
  pages     = {e0310330},
  year      = {2024},
  doi       = {10.1371/journal.pone.0310330},
  url       = {https://doi.org/10.5281/zenodo.11082878}
}

@article{mitrovicdankulov2025madoc,
  title     = {Multi-Platform Aggregated Dataset of Online Communities ({MADOC})},
  author    = {Mitrovi{\'c} Dankulov, Marija and Toma{\v{s}}evi{\'c}, Aleksandar and Maleti{\'c}, Slobodan and An{\dj}elkovi{\'c}, Miroslav and Vrani{\'c}, Ana and Cvetkovi{\'c}, Darja and Stupovski, Boris and Vudragovi{\'c}, Du{\v{s}}an and Major, Sara and Bogojevi{\'c}, Aleksandar},
  journal   = {arXiv preprint arXiv:2501.12886},
  year      = {2025},
  url       = {https://doi.org/10.5281/zenodo.14637314}
}

@inproceedings{lamorgia2025tgdataset,
  title     = {{TGDataset}: A Collection of Over One Hundred Thousand Telegram Channels},
  author    = {La Morgia, Massimo and Mei, Alessandro and Mongardini, Alberto Maria and Wu, Jie},
  booktitle = {Proceedings of the ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD)},
  year      = {2025},
  doi       = {10.1145/3690624.3709397},
  url       = {https://doi.org/10.5281/zenodo.7640712}
}
```
