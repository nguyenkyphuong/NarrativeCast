# NarrativeCast V2 — Kiến trúc và kết quả thực nghiệm

**Cập nhật: 30/11/2026 | Tài liệu chung cho nhóm**

## 1. Bài toán và trạng thái hiện tại

NarrativeCast theo dõi các luồng thảo luận có nội dung/luận điểm tương đồng (narrative) trên Reddit và hướng tới dự báo narrative nào sẽ nổi bật trong tuần tiếp theo. Topic là chủ đề rộng; narrative là một cách diễn giải hoặc luồng thảo luận cụ thể trong chủ đề đó. Các cụm V2 là những ứng viên narrative được suy ra từ dữ liệu, không phải tất cả đều đã được con người xác nhận ý nghĩa.

Phạm vi: r/technology, Net Neutrality, 7.331 POST hợp lệ thuộc scope `expanded_v1`, 06/01/2014–28/12/2020 (mốc cuối không bao gồm). Scope mở rộng từ 7.244 POST, còn mang tính provisional AI-assisted. COMMENT không thuộc target chính.

**Đã hoàn thành:** discovery/tracking V2, thực nghiệm TRAIN/VAL/TEST, chuyển code sang module độc lập và xây dựng forecast dataset. **Chưa hoàn thành:** huấn luyện và đánh giá mô hình dự báo, demo và báo cáo cuối dự án. `forecasting_authorized: false` vẫn giữ nguyên, cần nhóm nghiệm thu trước khi chính thức chạy mô hình.

## 2. Kiến trúc hệ thống cuối cùng của phần đã triển khai

```mermaid
flowchart TD
 A[Reddit POST/COMMENT] --> B[Cleaning và scope Net Neutrality POST]
 B --> C[MiniLM embeddings 384 chiều]
 C --> D[Cosine gate + STS + NLI]
 D --> E[Penalized Average Linkage theo tuần]
 E --> F[Centroid, medoid, tối đa 3 prototypes]
 F --> G[Adaptive Prototype Matching many-to-one]
 R[Registry quá khứ] --> G
 G --> H[Identity, confidence, lifecycle]
 H -->|Cập nhật sau khi quyết định cả tuần| R
 H --> I[Availability-aware forecast dataset]
 I --> J[Baseline / Ridge / boosting - chưa huấn luyện]
 J --> K[Top-K, đánh giá, demo - kế hoạch]
```

### 2.1. Các phương pháp và vai trò

| Bước | Phương pháp | Giải thích ngắn gọn |
|---|---|---|
| Tiền xử lý | Cleaning, UTC, scope filtering | Giữ dữ liệu hợp lệ, xác định bài thuộc phạm vi Net Neutrality; chuẩn hóa thời gian. |
| Embedding | `all-MiniLM-L6-v2`, 384 chiều, chuẩn hóa, max length 256 | Chuyển bài đăng thành vector để máy so sánh nội dung. |
| Lọc cặp | Cosine ≥ 0,50 | Chỉ chạy mô hình ngữ nghĩa đắt hơn trên các cặp đủ gần trong cùng tuần. |
| Semantic scoring | STS RoBERTa + NLI DeBERTa (hai chiều) | STS đo độ giống nghĩa; NLI cung cấp tín hiệu hàm ý và mâu thuẫn. |
| Discovery | Penalized Average Linkage, threshold 0,35 | Gom các bài tương đồng trong từng tuần bằng phân cụm phân cấp, không cố định K; cặp chưa được chấm bị phạt để hạn chế nối cụm thiếu bằng chứng. |
| Representation | Centroid, medoid, tối đa 3 prototypes | Đại diện cụm bằng vector trung tâm và các bài tiêu biểu, thay vì chỉ dùng một tâm cụm. |
| Tracking | Adaptive Prototype Max, many-to-one, threshold 0,65 | So sánh cụm mới với registry trước tuần hiện tại; nhiều cụm có thể cùng nối một narrative. Không khớp thì sinh ID mới. |
| Registry | Standard EMA, alpha 0,30 | Cập nhật biểu diễn bằng dữ liệu mới nhưng vẫn giữ thông tin quá khứ; mọi quyết định ghép trong tuần được xác định trước khi cập nhật registry. |
| Confidence | Provisional → Confirmed | Xác nhận khi tích lũy ít nhất 3 bài hoặc xuất hiện ít nhất 2 tuần. Không đổi trạng thái lịch sử. Đây là đủ bằng chứng, không phải nhãn đúng ngữ nghĩa. |
| Lifecycle | Birth, confirmation; continuation/reappearance trong observations | Ghi nhận narrative xuất hiện, được xác nhận và quay trở lại sau gián đoạn. Không tuyên bố đã kiểm thử chính sách GAP/inactive riêng hay split/merge phức tạp. |
| Forecast builder | Rolling-origin, available_at, purged split | Tạo feature chỉ từ thông tin khả dụng ở origin, tạo nhãn từ tuần kế tiếp và không cho label vượt ranh giới split. |

Công thức ngữ nghĩa V2: `S = clip(0.4*C + 0.4*T + 0.2*E - 0.1*D, 0, 1)`, với C là cosine, T là STS trung bình hai chiều, E và D lần lượt là entailment và contradiction lớn nhất hai chiều. STS dùng `cross-encoder/stsb-roberta-base` (revision `d576534b67143e2c70ee9966d7fdbf5835728d13`); NLI dùng `cross-encoder/nli-deberta-v3-small` (revision `fa2804872c3b4bd748f38c0185cc85775361e735`). Điểm chưa biết được gán distance 2; điểm đã biết chuyển thành distance 1−S. EMA cập nhật centroid với trọng số 0,30 cho thông tin mới.

### 2.2. Vì sao chọn V2?

Baseline dùng MiniBatchKMeans K=24, cosine noise 0,65, Hungarian matching 0,85 và EMA. V1 thay discovery bằng complete linkage cosine 0,60 và tracking adaptive prototype max 0,65. V2 dùng hybrid semantic score + penalized average linkage, giữ adaptive matching như V1. Các thử nghiệm nghiên cứu cũng khảo sát single/average/complete linkage, graph kNN, semantic reranking xuyên tuần, anchored/hybrid memory và pending buffer. Những phương án này không được chọn cho production; không đưa graph hoặc TFT/LSTM vào kiến trúc như thành phần đã triển khai.

V2 được chọn trước TEST vì F1 tổng thể trên TRAIN cao nhất trong bốn cấu hình khóa và tạo ít ID hơn V1, đồng thời confirmed/multi-post coverage trên VAL tốt. V1 được giữ làm đối chứng nhẹ; V1 vẫn tốt hơn V2 về cross-week F1 TRAIN. Đây là lựa chọn kỹ thuật dựa trên trade-off, không phải chứng minh V2 vượt trội thống kê.

## 3. Kết quả thực nghiệm Tracking

### 3.1. Dữ liệu và giao thức

| Split | POST | Tuần lịch | Tuần trống |
|---|---:|---:|---:|
| TRAIN (2014–2017) | 5.649 | 208 | 0 |
| VAL (2018) | 1.290 | 52 | 0 |
| Boundary 31/12/2018–07/01/2019 | 9 | 1 | 0 |
| TEST (2019–2020) | 383 | 103 | 23 |
| Tổng | 7.331 | 364 | 23 |

Boundary gồm 2 bài cuối VAL và 7 bài đầu TEST, xử lý đúng một lần để nối lịch sử nhưng không tính vào tracking evaluation riêng. UTC, tuần bắt đầu thứ Hai, khoảng nửa mở `[start,end)`. Assignment khả dụng cuối tuần. V2 khóa trước TEST, không chỉnh tham số sau đó. Semantic inference đã chấm 169.127 cặp TRAIN, 10.580 VAL, 1.311 boundary+TEST (tổng 181.018 cặp).

### 3.2. Human review (TRAIN)

140 cặp được gán nhãn: 9 SAME, 113 DIFFERENT, 18 UNSURE. F1 tính trên 122 cặp xác định; không tính UNSURE. Cross-week có 86 cặp xác định (3 SAME). Các cặp đã được dùng nghiên cứu/chọn thuật toán, không phải tập đánh giá độc lập.

| Metric | Baseline | V1 | V2 |
|---|---:|---:|---:|
| Pairwise F1 | 0,1667 | 0,6316 | **0,6667** |
| Cross-week F1 | 0,0526 | **0,4000** | 0,3333 |

V2: TP=7, FP=5, FN=2, TN=108; precision 0,5833, recall 0,7778. Baseline: TP=5, FP=46, FN=4, TN=67. F1 V2 tăng khoảng 0,50 điểm tuyệt đối; không suy diễn thành accuracy tăng bốn lần hoặc F1 TEST.

### 3.3. Độ phủ và số narrative

| Chỉ số | V1 TRAIN | V2 TRAIN | V1 VAL | V2 VAL | V1 TEST | V2 TEST |
|---|---:|---:|---:|---:|---:|---:|
| Narrative hoạt động | 605 | 517 | 216 | 188 | 116 | 104 |
| Identity coverage | 100% | 100% | 100% | 100% | 100% | 100% |
| Confirmed coverage | 88,83% | 90,32% | 92,56% | 93,18% | 92,17% | 92,95% |
| Multi-post coverage | 93,45% | 94,37% | 91,78% | 93,02% | 86,16% | 87,99% |

| TEST (383 bài) | Baseline | V1 | V2 |
|---|---:|---:|---:|
| Narrative hoạt động | 28 | 116 | 104 |
| Identity coverage | 87,99% | 100% | 100% |
| Confirmed coverage | — | 92,17% | 92,95% |
| NOISE baseline được confirmed | — | 29/46 (63,04%) | 31/46 (67,39%) |
| Narrative mới | — | 26 | 25 |
| Narrative kế thừa | — | 90 | 79 |
| Multi-post coverage | 86,95% | 86,16% | 87,99% |

Coverage không đo độ chính xác ngữ nghĩa. V2 tạo nhiều ID hơn baseline; cần lưu ý nguy cơ phân mảnh. ARI V1 vs V2 trên TEST = 0,2965 (đo mức đồng thuận phân nhóm, không phải độ đúng).

### 3.4. Production equivalence

| Kiểm tra | Kết quả |
|---|---|
| Local clustering | V1 3.462 cụm; V2 2.857 cụm; 0 ID sai lệch |
| Tracking toàn kỳ | V1 722 ID; V2 630 ID; 0 ID và confidence sai lệch |
| Observation/lifecycle/registry summary | Khớp notebook |
| Smoke tests | 2/2 PASS |
| Local/Tracking final checks | 10/10 và 15/15 PASS |
| Tracking production prefix | 6/6 PASS |
| Runtime tracking CPU (không gồm semantic inference) | V1 53,83s; V2 46,53s |

V2 bàn giao 7.331 assignments, 2.857 observations, 856 lifecycle records, 364 tuần; 6.668 bài Confirmed và 663 Provisional tại thời điểm quan sát. 630 birth và 226 confirmation events. Production equivalence dùng cached semantic scores, chưa tái kiểm thử toàn bộ GPU inference trên dữ liệu thật.

## 4. Dữ liệu dự báo đã chuẩn bị

Tại origin t (đầu tuần UTC), lấy lịch sử `[t−7 ngày,t)`, chỉ dùng assignment có `available_at <= t`. Candidate gồm mọi narrative đã xuất hiện đến t, cả Provisional và Confirmed; membership cố định tại t. Label là số bài tương lai gán cho candidate trong `[t,t+7 ngày)` chia tổng POST hợp lệ trong cùng khoảng. Bài thuộc narrative mới cũng nằm trong mẫu số nhưng không được đưa ngược vào candidate set. Tuần có mẫu số 0 thì target NaN, không phải 0. Target dùng identity từ tracking tuần tương lai cập nhật past-only, **khác với phương án registry đóng băng tuyệt đối tại t ghi trong bảng phân công cũ**; nhóm cần thống nhất trước huấn luyện.

11 feature được phép dùng (chi tiết trong `forecast_feature_contract_ver2.json`): count, tổng count, prominence, count tuần trước, growth momentum, cumulative count, tuổi candidate, confirmed tại origin, confirmed/provisional count trong tuần lịch sử, cờ đủ tuần trước. Chưa có feature user/COMMENT, centroid drift, dispersion, novelty; không coi confidence là feature semantic-only. Nhãn chính prominence/rank/Top-K đã có; nhãn emerging riêng theo delta/min_support và tỷ lệ future-unknown cần chốt nếu sử dụng.

| Chỉ số | TRAIN | VAL | TEST | Tổng |
|---|---:|---:|---:|---:|
| Origins | 206 | 52 | 103 | 361 |
| Candidate-level rows | 56.886 | 29.534 | 64.214 | 150.634 |
| Origins target xác định | 206 | 52 | 80 | 338 |
| Origins đủ điều kiện (≥5 bài lịch sử) | 164 | 51 | 24 | 239 |
| Origins vừa đủ điều kiện vừa có target | 164 | 51 | 23 | 238 |
| Rows vừa đủ điều kiện vừa có target | 44.959 | 28.931 | 14.143 | 88.033 |

Hai origin bị purge: 25/12/2017 và 31/12/2018. 23 tuần tương lai trống, 14.414 dòng target undefined. Forecast builder chạy 7,966s trong lần audit. PASS 361/361 origin audits, 5/5 prefix, 5/5 future perturbation, 20/20 final checks. Chưa huấn luyện model. Các dòng cùng origin không độc lập; TEST chỉ có 23 origin đạt cả hai điều kiện, không phải 14.143 mẫu độc lập.

## 5. File chính thức và cách sử dụng

| File / thư mục | Nội dung |
|---|---|
| `src/narrative/semantic_scoring_ver2.py` | Semantic scoring |
| `src/narrative/discover_narratives_ver2.py` | Clustering |
| `src/narrative/narrative_representation_ver2.py` | Representation |
| `src/tracking/track_narratives_ver2.py` | Tracking/registry |
| `src/tracking/build_assignments_ver2.py` | Điều phối |
| `src/datasets/build_forecast_dataset_ver2.py` | Forecast dataset builder |
| `configs/tracking_ver2.yaml`, `configs/splits.yaml` | Cấu hình |
| `tests/test_tracking_ver2.py` | Smoke tests |
| `data/interim/narrative_assignments_task3_ver2.parquet` | Assignment từng bài |
| `data/interim/narrative_observations_task3_ver2.parquet` | Quan sát từng cụm |
| `data/interim/narrative_lifecycle_task3_ver2.parquet` | Lifecycle |
| `data/interim/narrative_calendar_task3_ver2.parquet` | Lịch tuần |
| `data/interim/narrative_handoff_manifest_ver2.json` | Hợp đồng bàn giao |
| `data/features/forecast_dataset_ver2.parquet` | Input mô hình dự báo |
| `data/features/forecast_feature_contract_ver2.json` | Feature allowlist và target contract |
| `data/features/forecast_origin_calendar_ver2.parquet` | Lịch origin |
| `data/features/forecast_dataset_manifest_ver2.json` | Audit/hash |

Nguồn số liệu thực nghiệm: dưới `reports/results/task3_improvement/`: `validation/experiments_ver1/production_selection_manifest_ver1.json`, `test/experiments_ver1/final_tracking_summary_ver1.parquet`, `final_test_baseline_comparison_ver1.parquet`, `final_cross_split_tracking_summary_ver1.parquet` (cùng thư mục test); `production_implementation/equivalence_ver1/production_tracking_equivalence_manifest_ver1.json` và `production_tracking_equivalence_ver1.parquet`; `production_implementation/forecasting_handoff_audit_ver1/forecast_summary_ver2.parquet`, `forecast_origin_audit_ver2.parquet`, `forecast_prefix_audit_ver2.parquet`, `forecast_future_perturbation_ver2.parquet`. Dữ liệu baseline giữ nguyên.

Cách dùng cho thành viên forecasting: đọc file contract và manifest trước; dùng đúng feature allowlist, không dùng `future_*`, `target_*`, registry tổng cuối kỳ hoặc ID như feature tùy tiện. Chỉ fit TRAIN, chọn cấu hình bằng VAL, TEST dùng sau khi khóa mô hình. Metric chính lọc `is_target_defined & is_eligible_origin`. Không chạy lại notebook 119 cell chỉ để huấn luyện từ bảng đã có.

## 6. Việc tiếp theo (Nội dung 5–7)

Giữ người phụ trách trong bảng phân công gốc. Nội dung 4 kết thúc ở phạm vi MVP đã hoàn thành (8/8 task sau khi tách phạm vi). Bắt đầu Nội dung 5 với ND5.1–5.3: thống nhất feature MVP (11 cột), protocol target rolling-weekly thay frozen registry nếu đồng ý, hỗ trợ Top-K/positive cases, future-unknown, nhãn emerging và gate. Đề xuất hoãn nhãn emerging classifier, semantic-only ablation và đa horizon nếu thiếu thời gian hoặc chưa đủ bằng chứng, ghi N/A có lý do sau nhóm duyệt.

| Giai đoạn | Người phụ trách | Công việc |
|---|---|---|
| ND5 | Huy, Đạt, Phước, Phương | Baseline persistence/moving average/growth; Ridge + boosting; ablation temporal vs temporal+confidence; inference Top-K; khóa model trước TEST. |
| ND6 | Huy, Phước, Đạt, Phương, Trung | Forecast TEST, MAE share, NDCG@K, Top-1/Hit@3; bất định theo origin/block, phân tích lỗi và tổng hợp kết quả thật. |
| ND7 | Huy, Trung, Phương và cả nhóm | Reproducibility, demo historical backtest, CI, GitHub, báo cáo/slide và nghiệm thu. |

Không dùng F1 của tracking làm kết quả forecasting; prediction score không mặc nhiên là xác suất. Không điều chỉnh TEST eligibility để tăng mẫu. Nếu báo cáo emerging riêng, cần định nghĩa nhãn và đánh giá support trước. Các kết quả forecasting hiện chưa có.

## 7. Giới hạn cần trình bày trong báo cáo

- Scope AI-assisted chưa human-verified đầy đủ; nguồn gốc scope/embedding upstream chưa được audit nhân quả độc lập. Mô phỏng hồi cứu, không phải dự báo live từ 2014.
- 122 cặp nhãn xác định dùng nghiên cứu TRAIN; lớp SAME ít, không có inter-annotator agreement và nhãn semantic VAL/TEST độc lập; VAL đã từng được khảo sát.
- Confirmed coverage không phải accuracy; V2 có nguy cơ phân mảnh và cross-week F1 thấp hơn V1 trên TRAIN.
- Causality audit có điều kiện trên assignments đã cung cấp; prefix/perturbation không chứng minh mọi thành phần upstream không leakage. Registry cuối kỳ không dùng làm feature lịch sử.
- Production equivalence dùng cached scores; chưa kiểm thử đầy đủ fresh GPU inference, GAP/inactive riêng, các sensitivity 3/14 ngày hoặc observation 14/28 ngày.
- TEST thưa (23 origin đủ điều kiện và target); đánh giá theo origin, thận trọng với CI và khả năng tổng quát.
- Chưa có model forecasting, forecast metrics, demo hoàn chỉnh hay release được nghiệm thu. Kiến trúc phần dự báo sau dataset là kế hoạch, không phải kết quả thực nghiệm.
