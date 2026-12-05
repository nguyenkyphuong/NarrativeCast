# NarrativeCast — Feature Dictionary (MVP, ver2)

**Cập nhật:** 05/12/2026 | **Phạm vi:** Nội dung ND5.1 (chốt feature) | **Contract hiện hành:** `data/features/forecast_feature_contract_ver2.json` (không đổi)

## 1. Kết luận

1. **Chốt 11 feature hiện có làm MVP.** Không làm lại, không đổi tên, không đổi công thức. Không phát hành contract mới.
2. **Không bổ sung** feature user/comment, centroid drift, dispersion, novelty vào MVP. Lý do ở mục 4. Các mục này ghi **N/A có lý do** và có điều kiện mở lại ở mục 5.
3. Nếu sau này có feature mới: tạo `forecast_feature_contract_ver3.json` và `build_forecast_dataset_ver3.py`; ver2 giữ nguyên để kết quả tái lập.

**Cơ sở của các quyết định ở mục 4.** Tài liệu bàn giao (`NarrativeCast_V2_Tong_hop.md`), `dataset_card.md`, code `build_forecast_dataset_ver2.py`, và **các thống kê độ thưa đo trên `forecast_dataset_ver2.parquet`** (bảng ở mục 4). Chưa đo: bảng assignments, `user_id`, embedding, và các kiểm tra cấu trúc ghi ở mục 6; các nhận định liên quan vẫn là suy luận từ tài liệu và code.

## 2. Ký hiệu và quy ước thời gian

- Origin `t`: đầu tuần UTC (thứ Hai 00:00), khoảng nửa mở `[start, end)`.
- `H = [t−7d, t)`: cửa sổ lịch sử. `P = [t−14d, t−7d)`: cửa sổ trước đó.
- `K` = tập bài đã biết tại `t`: `available_at ≤ t` và `timestamp < t`. Vì `available_at = window_end`, bài của tuần ngay trước `t` được phát hành đúng lúc `t` và được phép dùng (đây là quy ước của builder).
- Candidate `c`: mọi narrative xuất hiện trong `K` (cả PROVISIONAL và CONFIRMED). Membership cố định tại `t`.
- `N_{c,W}` = số bài trong `K` thuộc `c` có `timestamp ∈ W`. `N_W` = tổng bài hợp lệ trong `K ∩ W`.

## 3. Danh sách 11 feature (MVP)

| # | Feature | Kiểu | Định nghĩa | Nguồn → `max_source_time` | Lưu ý |
|---|---|---|---|---|---|
| 1 | `historical_post_count` | int ≥ 0 | `N_{c,H}` | `available_at` các bài của `c` trong `H` ≤ `t` | Phần lớn dòng bằng 0 (xem mục 4) |
| 2 | `historical_total_posts` | int ≥ 0 | `N_H` | `available_at` mọi bài trong `H` ≤ `t` | Hằng số trong cùng origin: không giúp xếp hạng candidate trong origin |
| 3 | `historical_prominence` | float [0,1] | `N_{c,H} / N_H`; 0.0 nếu `N_H = 0` | như #1, #2 | Là persistence baseline ở dạng share |
| 4 | `historical_prev_post_count` | int ≥ 0 | `N_{c,P}` | `available_at` bài của `c` trong `P` ≤ `t` | |
| 5 | `historical_growth_momentum` | float > −1 | `(N_{c,H} − N_{c,P}) / (N_{c,P} + 1)` | như #1, #4 | Không bị chia 0 nhờ +1 |
| 6 | `historical_cumulative_posts` | int ≥ 1 | số bài của `c` trong toàn bộ `K` | `available_at` ≤ `t` | Gồm cả bài trong `H` |
| 7 | `candidate_age_days` | int ≥ 0 | `floor(t − min available_at của c)` | `min(available_at)` ≤ `t` | Tính từ `available_at` (cuối tuần), nên là bội của 7; narrative mới thấy tuần trước có tuổi 0 |
| 8 | `candidate_confirmed_at_origin` | bool | tồn tại bài đã biết của `c` có `confirmed_at ≤ t` | `confirmed_at` ≤ `available_at` ≤ `t` (đã được assert) | Là tín hiệu đủ bằng chứng, không phải nhãn đúng ngữ nghĩa; không coi là feature semantic-only |
| 9 | `historical_confirmed_post_count` | int ≥ 0 | số bài CONFIRMED của `c` trong `H` | như #1 | Trạng thái theo thời điểm quan sát, không sửa ngược lịch sử |
| 10 | `historical_provisional_post_count` | int ≥ 0 | `N_{c,H}` − #9 | như #1 | |
| 11 | `has_complete_previous_window` | bool | `t−14d ≥ first_complete_week` | cấu hình, không dùng dữ liệu bài | Xem lưu ý bên dưới |

**Quan sát từ code và số liệu bàn giao** (không yêu cầu sửa gì; ghi để ND5 biết khi ablation):

- **#11 có khả năng là hằng số `True`.** TRAIN có 206 origin đưa vào + 1 origin bị purge (25/12/2017) = 207 origin, trong khi TRAIN có 208 tuần. Suy ra origin đầu là tuần thứ 2, tức `t−14d` đúng bằng `first_complete_week`. Cần xác nhận bằng `nunique()` trên TRAIN. Nếu đúng thì zero-variance, giữ trong contract nhưng có thể bỏ khỏi ma trận Ridge.
- **#2 là hằng số theo origin.** Hữu ích khi hồi quy share tuyệt đối, vô nghĩa cho xếp hạng trong origin.
- **Đa cộng tuyến có cấu trúc:** #1 = #9 + #10; #3 = #1 / #2; #5 là hàm của #1 và #4. Ridge xử lý được; khi đọc hệ số hoặc làm ablation cần tính đến.
- **Không dùng làm feature:** mọi cột `future_*`, `target_*`, `is_target_defined`, `candidate_id`, `split`, `forecast_origin_utc`, các cột `*_utc`, registry tổng cuối kỳ. `is_eligible_origin` và `is_target_defined` chỉ dùng để lọc mẫu đánh giá.

**Bằng chứng causality đã có cho 11 feature** (theo tài liệu bàn giao): 361/361 origin audit, 5/5 prefix audit, 5/5 future perturbation, 20/20 final checks. Kết luận này có điều kiện trên assignments đã cung cấp, không chứng minh upstream (scope, embedding) không leakage.

## 4. Đánh giá khả thi mở rộng

Tiêu chí: **có dữ liệu** và **không leakage**. Một mục chỉ được bổ sung khi đạt cả hai; ngược lại ghi N/A kèm lý do.

**Độ thưa đo được** (trên dòng `is_target_defined & is_eligible_origin`; phần trăm làm tròn 4 chữ số nên số dòng quy đổi chỉ là xấp xỉ):

| Split | Dòng | Origin | `hist > 0` | `hist ≥ 2` | `hist > 0` và `prev > 0` |
|---|---:|---:|---:|---:|---:|
| TRAIN | 44.959 | 164 | 3,77% (≈1.700 dòng) | 1,88% (≈850) | 0,83% (≈370) |
| VAL | 28.931 | 51 | 1,74% (≈500) | 0,89% (≈260) | 0,37% (≈110) |
| TEST | 14.143 | 23 | 0,81% (≈115) | 0,40% (≈57) | 0,08% (≈11) |

Ước lượng "≤ ~10%" trong bản trước chỉ là cận trên; thực tế thấp hơn nhiều. Mọi feature tính theo cửa sổ từ bài của candidate không xác định (hoặc suy biến về 0) ở hơn 96% dòng TRAIN và hơn 99% dòng TEST. Feature cần bài ở cả `H` và `P` chỉ có khoảng 370 dòng TRAIN, 110 dòng VAL, 11 dòng TEST (và các dòng cùng origin không độc lập).

| Mở rộng | Dữ liệu | Rủi ro leakage | Vấn đề chính | Quyết định |
|---|---|---|---|---|
| **User** (số tác giả duy nhất, tỷ lệ tác giả mới/cũ) | `user_id` có trong MADOC nhưng **không có** trong bảng assignments; phải join theo `post_id` với bảng POST đã làm sạch (chưa xác minh) | Thấp nếu chỉ dùng bài trong `K` và lịch sử tác giả trong scope | Với ~27 bài/tuần, số tác giả duy nhất của candidate gần như bằng `historical_post_count` (dư thừa); "tác giả cũ" cần định nghĩa phạm vi lịch sử | **N/A cho MVP** (thêm ít thông tin so với chi phí join + contract mới). Mở lại nếu qua điều kiện mục 5 |
| **Comment** (số comment, tỷ lệ comment/post) | COMMENT có trong MADOC nhưng **không thuộc target chính, không có assignment**; muốn gán cần lần theo `parent_id` về POST | **Cao nếu làm sai:** comment đến sau `window_end` của bài cha. Hợp đồng `available_at = window_end` không áp dụng cho comment; cần hợp đồng riêng và lọc `publish_date < t` | Cần dựng cây parent (comment lồng comment), kiểm tra xóa/thiếu, tạo contract và audit mới | **N/A cho MVP.** Chi phí và rủi ro cao, vượt phạm vi MVP |
| **Centroid drift** (`1 − cos(centroid_H, centroid_P)`) | Cần embedding bài (MiniLM 384 chiều) + assignment. **Không dùng centroid trong registry**: registry là EMA cập nhật liên tục, chưa có snapshot theo origin và registry cuối kỳ bị cấm | Embedding chỉ từ nội dung bài nên không leak; assignment đã past-only | Chỉ xác định khi `N_{c,H} ≥ 1` và `N_{c,P} ≥ 1`: **0,83% dòng TRAIN, 0,37% VAL, 0,08% TEST** (đo được). Không qua G1 và không thể đánh giá trên TEST. Imputation phải fit TRAIN | **N/A cho MVP** (không qua G1, thiếu snapshot) |
| **Dispersion** (độ phân tán quanh centroid trong `H`) | Như trên | Như trên | Cần `N_{c,H} ≥ 2` (khuyến nghị ≥ 3) mới có nghĩa: **1,88% dòng TRAIN, 0,89% VAL, 0,40% TEST** (đo được); ngưỡng ≥ 3 còn thưa hơn | **N/A cho MVP** (không qua G1) |
| **Novelty** (độ xa ngữ nghĩa so với narrative cũ) | Cần centroid mọi narrative tại `t` (chưa có snapshot) | Thấp nếu dựng từ snapshot past-only | Tracking đã ép tách biệt bằng ngưỡng 0,65 nên novelty bị chặn theo cấu trúc; phần còn lại trùng `candidate_age_days` và `historical_cumulative_posts` | **N/A cho MVP** (dư thừa) |

## 5. Điều kiện mở lại và cổng nghiệm thu feature mới

Một feature chỉ được vào contract ver3 khi qua đủ các cổng sau, theo thứ tự. Ngưỡng là đề xuất, nhóm duyệt trước khi chạy.

1. **G1 – Dữ liệu.** Nguồn point-in-time tồn tại, có hợp đồng `available_at`. Độ phủ không-null trên dòng `is_target_defined & is_eligible_origin` của TRAIN và VAL được báo cáo; nếu < 30% thì không đưa vào (đề xuất). Với mốc này, mọi feature cần bài trong `H` (drift, dispersion) đều không qua: độ phủ tối đa là 3,77% trên TRAIN.
2. **G2 – `max_source_time`.** Mỗi hàm feature trả thêm `max_source_time` = thời điểm lớn nhất của mọi nguồn được đọc. Yêu cầu: `max_source_time ≤ origin` ở 100% dòng (và `timestamp < origin` với dữ liệu bài), cộng thêm hai kiểm tra bất biến:
   - **Future perturbation:** xáo trộn hoặc xóa mọi bản ghi có `available_at > origin`; feature không được đổi.
   - **Prefix:** chạy với `data_as_of`/`max_origin` cắt sớm; giá trị tại origin đó không được đổi.
3. **G3 – Fit TRAIN.** Mọi thống kê học được (scaler, ngưỡng, giá trị impute, PCA, từ vựng) fit **chỉ trên TRAIN**; chọn cấu hình bằng VAL; không đụng TEST. Lưu tham số đã fit kèm manifest.
4. **G4 – Giá trị bổ sung.** Với user: `corr(unique_authors, historical_post_count)` trên TRAIN (nếu > 0,9 thì loại vì dư thừa). Với drift/dispersion/novelty: độ phủ ở G1 và cải thiện trên VAL so với 11 feature, đo theo origin vì các dòng cùng origin không độc lập.

Mẫu kiểm tra G2 cho một hàm feature mới (chưa chạy trên dữ liệu thật):

```python
def check_max_source_time(posts, origins, feature_fn):
    # feature_fn(posts_known, origin) -> (value_df, max_source_time Series)
    for origin in origins:
        known = posts[posts.available_at.le(origin) & posts.timestamp.lt(origin)]
        value, mst = feature_fn(known, origin)
        assert mst.le(origin).all()

        # future perturbation: scrambling post-origin records must not change values
        future = posts.available_at.gt(origin)
        perturbed = posts.copy()
        perturbed.loc[future, "narrative_id"] = (
            perturbed.loc[future, "narrative_id"].sample(frac=1, random_state=0).values
        )
        known_p = perturbed[perturbed.available_at.le(origin)
                            & perturbed.timestamp.lt(origin)]
        value_p, _ = feature_fn(known_p, origin)
        assert value.equals(value_p)
```

## 6. Việc ghi nhận cho nhóm

- **Đã đo:** tỷ lệ dòng có `historical_post_count > 0` và các giao điểm liên quan (bảng mục 4). Kết quả ủng hộ quyết định N/A cho drift và dispersion.
- **Chưa đo:** (a) `nunique()` của #11 (nghi hằng số `True`) và của #2 theo origin; (b) hai đẳng thức cấu trúc (#1 = #9 + #10, `candidate_age_days` chia hết 7); (c) G4 cho user (cần `user_id`).
- **Hệ quả cho ND5:** hơn 96% dòng TRAIN hợp lệ có `historical_post_count = 0`; với các dòng này prominence, momentum và count tuần trước gần như suy biến, nên tín hiệu phân biệt phần lớn đến từ #6, #7, #8. Popularity và persistence baseline sẽ gần như hòa ở đa số candidate; metric theo origin (Top-K, NDCG) cần xử lý hòa có chủ đích.
- **Cần thống nhất trước huấn luyện** (đã nêu trong tài liệu bàn giao): target dùng identity từ tracking tuần tương lai past-only, khác phương án registry đóng băng tuyệt đối tại `t`. Việc này ảnh hưởng nghĩa của target, không ảnh hưởng 11 feature.
- Không dùng kết quả F1 của tracking làm kết quả forecasting; `forecasting_authorized: false` vẫn giữ nguyên.
