# 08 — Bản đồ hướng thảo luận (khung mới của đồ án, 25/12/2026)

> Nhật ký thử nghiệm của session trước. Các quyết định "dừng" ở đây không ràng buộc S6b mới (`docs/PLAN.md`).

Người dùng xác nhận `DE_TAI.txt` chỉ là ý tưởng và giao quyền thiết kế. Đồ án xoay quanh một câu hỏi: **trong một chủ đề, máy đọc được mọi người đang bàn gì tới đâu, và đoán được thảo luận sẽ đi hướng nào tới đâu?**

## 1. Ba phần
1. **Đọc**: narrative là một luận điểm nhiều người cùng khẳng định. Bằng chứng: kho S4, kiểm định bộ gán (`s7_audit`), bậc thang hiểu nghĩa (H5).
2. **Đoán**: mỗi tuần, cho từng narrative: hướng (thị phần tác giả tăng hay giảm), số tác giả kèm khoảng, và khả năng vào Top-5. Horizon 7, 14, 28 ngày.
3. **Giới hạn**: vì sao đọc giỏi hơn không kéo theo đoán giỏi hơn (H1, H6 với hai bộ nhãn, H7).

## 2. Bài toán hướng (thêm vào nhãn nổi bật của S5, không thay)
- Thị phần tại T: số tác giả của narrative trong 28 ngày trước T chia tổng trên mọi narrative còn sống. Thị phần sau: tính tương tự trên [T, T+h). Nhãn "tăng" khi thị phần sau lớn hơn trước.
- Chấm trên narrative có ít nhất 3 tác giả trong 28 ngày trước T. Dưới mức đó thị phần chủ yếu là nhiễu đếm.
- Đo: AUC, tỉ lệ đúng hướng so với "luôn đoán giảm", Brier skill. KTC bootstrap khối 4 và 8 tuần.
- Đối thủ bắt buộc: luôn đoán giảm; về trung bình dài hạn (chỉ số đếm); logistic chỉ có mức hiện tại và mức dài hạn.
- Đã loại: đo hướng bằng số tuyệt đối, vì khối lượng chung của chủ đề tăng mạnh và lấn át mọi thứ.

## 3. Ngân sách thử nghiệm (hết thì dừng, chuyển sang hoàn thiện)
1. **D1**: học trực tiếp nhãn hướng, các tầng T, T+X, T+X+S; train và validation.
2. **D2**: thêm sự kiện bên ngoài đọc từ `data/raw` (bài lên trang đầu trước T).
3. **D3**: bộ nhãn gộp của hai bộ gán, có bên duyệt, để chốt H6.
Mỗi hướng ghi tiêu chuẩn trước. Chỉ cấu hình cuối cùng được đo trên test 2026, một lần, và phải khai test đã mở ở S6 và H6.

## 4. Sản phẩm
Demo là bản đồ: chọn ngày T → luồng ý kiến và độ lớn → mũi tên lên/xuống kèm xác suất → bấm xem thực tế. Kèm phân tích lỗi, 3 case study, báo cáo, slide, bộ hỏi đáp.

## 5. D1, ghi trước khi chạy
Mỗi origin học cuốn chiếu trên nhãn đã chín. Logistic và boosting với siêu tham số T đã chốt ở S5 (không dò thêm). So với "logistic 2 số" (log số tác giả hiện tại và đếm 336 ngày). **Đạt** khi AUC ở h = 28 cao hơn đối thủ này, KTC khối 4 trên 0 trên train và chênh dương trên validation. Ngữ nghĩa được tính là giúp khi T+X+dài hạn+S hơn T+X+dài hạn theo cùng luật.

### Kết quả D1 (`reports/tables/s7_d1.txt`, nhãn bộ chính)

> **ĐÃ RÚT** (xem §6, §7): đối thủ quá yếu. Không trích.

| AUC hướng, h = 28 | Train (1.405) | Validation (720) |
|---|---|---|
| 2 số | 0,629 | 0,666 |
| Về trung bình dài hạn | 0,668 | 0,671 |
| T+X+dài hạn, logistic | 0,663 | 0,696 |
| **T+X+dài hạn+S, logistic** | **0,699** | **0,708** |

- **Đạt theo luật ghi trước**: T+X+dài hơn "2 số" 0,034 (0,014 đến 0,051) trên train, 0,031 trên validation. Ngữ nghĩa thêm 0,036 (0,012 đến 0,064) trên train và 0,012 trên validation (KTC −0,021 đến 0,043).
- "2 số" yếu hơn công thức về trung bình trên train, nên thêm phép so này sau khi thấy số (phải khai): không có ngữ nghĩa thì mô hình **không** hơn công thức đó trên train (−0,005); có ngữ nghĩa thì hơn 0,031 (0,004 đến 0,054), validation 0,037 (−0,008 đến 0,084); chênh dương ở cả ba horizon và hai giai đoạn.
- **Chưa được kết luận**: với boosting ngữ nghĩa không giúp rõ (+0,013 và −0,009); tỉ lệ đúng hướng chỉ 0,64–0,67 so với luôn đoán giảm 0,60–0,64; hai khái niệm này cùng đi qua embedding Qwen nên có thể lặp lại chuyện H6. Phải qua D3 trước khi mở test.

## 6. Nghiên cứu lại (25/12/2026): đo trần trước, thay thước đo

> **ĐÃ BỊ THAY bởi §7.** "Giải thích 91–93%" là cách đọc sai. Không trích số nào ở mục này.

**Vì sao cả ngày thử mà ít tiến bộ: phần còn lại để cải thiện rất nhỏ.** Độ lệch Poisson của số tác giả tương lai, mỗi tuần quy về cùng tổng nên chỉ chấm cách chia giữa các narrative. 0% = coi mọi narrative như nhau; 100% = biết đúng cường độ, chỉ còn may rủi khi đếm (`reports/tables/s7_explained.txt`, `scripts/explore/s7_explained.py`, mã ở tag `truoc-don-dep-s7`).

| Phần giải thích được, h = 28 | Train | Validation |
|---|---|---|
| Giữ nguyên hiện tại | 86% | 87% |
| Nửa hiện tại, nửa dài hạn | 90% | 91% |
| C336 (học, không ngữ nghĩa) | 91% | 93% |
| V3 (học, có ngữ nghĩa) | 92% | 93% |

- V3 so với công thức nửa–nửa: sai số giảm 7,6% (4,4 đến 11,5) trên train, 9,3% (3,6 đến 12,8) trên validation; h = 14: 4,2% và 8,4%; h = 7: 2,2% (KTC chứa 0) và 5,2%. C336 trên validation 9,9%, nên **phần hơn này không quy được cho ngữ nghĩa**.
- Trần là ước lượng: giả sử nhiễu Gamma–Poisson, độ phân tán lấy từ sai số của C336. "Đều nhau" là mốc dễ nên phần trăm trông cao; phải luôn báo kèm mức của "giữ nguyên".

**AUC hướng bị loại khỏi thước đo chính (rút lại D1).** Bỏ ngẫu nhiên một nửa số tác giả làm AUC của công thức về trung bình ở h = 28 tăng từ 0,635 lên 0,683 (`s7_thin.py`, mã ở tag `truoc-don-dep-s7`): nhãn "tăng so với mức đang đo" thưởng cho nhiễu của mức hiện tại. Hướng vẫn được hiển thị trong demo, suy ra từ dự báo số tác giả, nhưng không dùng để so mô hình.

**Giả thuyết "đếm thiếu là điểm nghẽn" cũng chưa được ủng hộ** bởi phép thử trên. Bài đúng mà bộ chính bỏ sót (62 cặp trong mẫu chấm mù): 28 ngoài bán kính, 21 gần narrative khác rồi bị LLM loại, 10 đã gán cho narrative khác, 3 đúng narrative nhưng LLM loại.

Tài liệu: Patton 2011 (J. Econometrics; qua bản nháp và các bài nối tiếp, [2109.02432](https://arxiv.org/abs/2109.02432)): khi kết quả đo có nhiễu, chỉ một số hàm mất mát giữ đúng thứ hạng mô hình, trong đó có QLIKE; mới đọc qua kết quả tìm kiếm. Abeliuk và cs. 2020 ([2001.06547](https://arxiv.org/abs/2001.06547), tóm tắt): lấy mẫu thưa làm mất khả năng dự đoán và tín hiệu ngoài không bù được. Egami và cs. 2023 ([2306.04746](https://arxiv.org/abs/2306.04746)): sửa ước lượng bằng một mẫu nhãn chuẩn rút với xác suất biết trước. S9 phải đọc bản gốc.

## 7. Phản biện độc lập và quyết định (25/12/2026) — **thay các kết luận của §6**

Một Claude context sạch tự chạy lại (`scripts/explore/s7_review_*.py`, `reports/tables/s7_review_*.txt`; tôi chạy lại ra cùng số) và Gemini phản biện riêng (`docs/external/s7_bottleneck_critique_agy.md`, các bài trong đó chưa đọc toàn văn).

**Sửa sai ở §6**
- "Giải thích 91–93%, gần chạm trần" là **cách đọc sai**: mốc 0% quá dễ, và 5 narrative lớn chiếm 47% (train), 36% (validation) số tác giả. So với "giữ nguyên", mô hình chỉ thu hẹp 36–47% khoảng cách tới sàn lý tưởng; 36–37% sai số của C336 còn nằm trên sàn, gồm cả cú sốc không đoán được. Không dùng 91–93% làm kết quả.
- Công thức nửa–nửa quá yếu. **Đối thủ bắt buộc mới: trộn cuốn chiếu** (trọng số và làm trơn chọn từ nhãn đã chín). Giảm sai số so với nó, h = 28 (KTC khối 8):

| | Train | Validation (22 tuần, KTC khối kém tin) |
|---|---|---|
| TX boosting | −3,7% (−6,9 đến −1,1) | +7,4% (3,5 đến 10,1) |
| C336 | −2,3% (−5,4 đến −0,1) | +8,8% (6,6 đến 10,5) |
| V3 | +3,9% (1,0 đến 6,7) | +8,2% (4,6 đến 11,0) |
| V3 so với C336 | +6,0% (2,5 đến 10,0) | −0,6% (−2,5 đến 1,3) |

  V3 là mô hình duy nhất không thua ở h = 28; ở h = 14, 7 trên train KTC chứa 0. Lợi ích của ngữ nghĩa có ở train, không lặp lại ở validation.
- AUC hướng không "hỏng": trên cùng bộ nhãn nó vẫn xếp đúng, chỉ không so được giữa các mức nhiễu và bị hồi quy về trung bình thổi lên. Dùng làm thước đo phụ, luôn kèm công thức về trung bình.
- Phép làm thưa ở §6 đổi cả đầu vào lẫn nhãn nên không kết luận được. Giữ kết cục đủ, chỉ làm thưa đầu vào: còn 75% tác giả thì sai số tăng 7,6% (train), 5,2% (validation); còn 50% thì tăng 20% và 18%. **Đếm thiếu có hại, cỡ bằng hoặc hơn lợi ích của mô hình.**

**Quyết định**
- Câu hỏi trung tâm: *máy đọc nghĩa giỏi hơn có giúp đoán thảo luận sẽ đi đâu giỏi hơn không, so với chỉ đếm theo thời gian?* Trả lời: đọc giỏi hơn rõ rệt (0,20 → 0,37 → 0,62); lợi ích dự báo không lặp lại ổn định. Không viết "ngữ nghĩa vô ích".
- **Dừng tìm mô hình, đặc trưng và câu hỏi LLM mới. Bỏ D2.** D3 chỉ còn là đo sai số nhãn (chấm nốt 150 cặp). Không dựng lại kho để tăng độ phủ; báo cáo đường làm thưa như một giới hạn đã đo.
- Việc còn lại: bảng chính có đối thủ trộn cuốn chiếu; bảng khai mọi lần mở test; phân tích lỗi và 3 case study; demo; báo cáo, slide, hỏi đáp.

## 8. Bảng chính (ghi trước khi chạy, 25/12/2026)

Dự báo số tác giả tương lai của mọi narrative, mỗi tuần quy về cùng tổng, độ lệch Poisson; đối thủ là trộn cuốn chiếu. Ba giai đoạn, ba horizon; test chấm bằng cả hai bộ nhãn. λ̂ là bản niêm phong ở S6, công thức trộn chỉ học nhãn đã chín tại T. **Đây là lần xem test thứ tư** (S6, H6, H6 bằng nhãn thứ hai), phép so được nghĩ ra sau khi đã biết H1, H2, H6 nên chỉ là **mô tả**.
- Mô hình được nói là "hơn cách đếm đơn giản" ở h = 28 khi giảm dương ở cả ba giai đoạn và KTC khối 4, 8 trên 0 ở test với nhãn chính; nếu nhãn thứ hai không dương thì phải nói kèm.
- Ngữ nghĩa (V3 so với C336) được nói là "giúp ổn định" chỉ khi dương ở cả ba giai đoạn và cả hai bộ nhãn.

### Kết quả bảng chính (`reports/tables/s7_main.md`, `s7_main_robust.txt`)

> **CÁCH ĐỌC ĐÃ BỊ THAY bởi §10.** Các số dưới đây chia phần khi *biết tổng thật của tương lai*, không phải dự báo. "V3 so với C336" không lồng nhau. Câu "lợi ích đến từ việc học trên mọi narrative" đã rút. Bảng chính của đồ án nay là S6b (`09_forecast.md`).

Giảm sai số so với trộn cuốn chiếu, h = 28 (KTC khối 8):

| | Train | Validation | Test, nhãn chính | Test, nhãn thứ hai |
|---|---|---|---|---|
| Học, chỉ đếm (C336) | −2,3% (−5,4 đến 0,2) | +8,8% (6,7 đến 10,4) | +15,2% (11,1 đến 18,8) | +6,8% (4,4 đến 8,7) |
| Học, thêm ngữ nghĩa (V3) | +3,9% (0,7 đến 6,9) | +8,2% (4,7 đến 11,0) | +13,6% (9,8 đến 16,6) | +8,9% (6,7 đến 10,9) |
| V3 so với C336 | +6,0% (2,3 đến 10,1) | −0,6% (−2,5 đến 1,1) | −1,9% (−3,7 đến 0,1) | +2,2% (1,4 đến 3,1) |

- **V3 đạt tiêu chuẩn §8**: hơn cách đếm đơn giản ở cả ba giai đoạn, KTC trên 0 ở test. Bootstrap theo narrative 8,4 đến 18,4%; bỏ 5 narrative lớn nhất còn 14,4%, bỏ 5 narrative lợi nhất còn 10,6%. h = 14: 7,8%; h = 7: 4,3%. So với giữ nguyên: 25,8%, 18,3%, 11,8%. C336 không đạt vì âm trên train.
- **Ngữ nghĩa không đạt tiêu chuẩn "giúp ổn định"**: dấu đổi giữa các giai đoạn và giữa hai bộ nhãn. Lợi ích đến từ việc **học trên mọi narrative cùng lúc**, không phải từ ngữ nghĩa.
- **Giới hạn phải nói kèm**: (1) mô tả, vì test đã được xem ba lần trước; (2) với nhãn thứ hai, "giữ nguyên" lại hơn công thức trộn 5,9%, và V3 chỉ hơn "giữ nguyên" 3,1% (theo narrative −2,4 đến 9,4), tức chưa chắc; công thức trộn được chỉnh trên nhãn chính nên bất lợi ở nhãn thứ hai; (3) đây là độ chính xác về số người, không phải về Top-5 (H1 vẫn âm).

## 9. Phân tích lỗi và chọn case (ghi trước khi chạy, 25/12/2026)

Test, h = 28, dự báo V3 (niêm phong), chỉ mô tả.
- **Lỗi nằm ở đâu**: chia tổng độ lệch theo tuổi narrative (dưới 28 ngày, 28–84, trên 84) và theo n28 (0, 1–4, 5–19, từ 20); kèm mức giảm so với trộn cuốn chiếu.
- **Bất ngờ**: số thật nằm ngoài khoảng 95% Poisson quanh dự báo. Dự báo cho nhãn thứ hai là cùng dự báo đó, quy về tổng tuần của nhãn thứ hai. *Có dấu hiệu là sự kiện thật* nếu nhãn thứ hai cũng lệch cùng chiều (tỉ số thật/dự báo trên 1,25 hoặc dưới 0,8); *có dấu hiệu lỗi gán* nếu nhãn thứ hai không lệch hoặc lệch ngược. Đây là dấu hiệu, không phải chứng minh: hai bộ gán có thể cùng sai.
- **Case được máy chọn, không chọn tay** (dự báo chưa quy tổng, m; số thật c; mỗi loại lấy hàng đứng đầu): *đúng*: c ≥ 8 và c ≥ 1,5·n28, giảm lỗi nhiều nhất so với trộn; *báo động giả*: m ≥ 8, m ≥ 1,2·n28, c ≤ n28, lỗi V3 lớn nhất; *bỏ sót*: c ≥ 8 và c ≥ 1,5·n28, lỗi V3 lớn nhất. Nếu trùng narrative thì lấy hàng kế tiếp.

## 10. Sửa sau `leakage-auditor` (25/12/2026) — **thay cách đọc của §8**

Không thấy rò rỉ tương lai (cắt dữ liệu tại T rồi khớp lại C336, V3: trùng bản niêm phong; xáo nhãn chưa chín: công thức trộn không đổi). Ba chỗ diễn giải sai:
1. Bảng §8 quy mỗi tuần về **tổng thật của tương lai**, nên chỉ chấm việc *chia phần*, không phải dự báo số tác giả. Đặt mức bằng 8 origin gần nhất đã chín (`reports/tables/s7_level.md`; lần xem test thêm): V3 so với trộn ở h = 28 trên test còn **+7,0% (−0,7 đến 14,8), chưa chắc**; h = 14 là +5,1% (1,6 đến 8,8), h = 7 là +3,2% (1,2 đến 5,0); trên train không horizon nào chắc. So với "giữ nguyên" thì chắc ở mọi giai đoạn: 18,1% (5,6 đến 28,5) ở h = 28 (bản đầu ghi 22,9% vì làm trơn "giữ nguyên" ở mức yếu hơn bảng chính; sửa ở S7). Cột "để nguyên" ở h = 14, 7 không so được với trộn, vì trộn khi đó ở mức 28 ngày.
2. V3 không có `hard_long` còn C336 có, nên "V3 so với C336" không phải ablation lồng nhau.
3. "Lợi ích đến từ việc học trên mọi narrative" chưa được chứng minh: rút câu này.

**Ablation lồng nhau (ghi trước khi chạy; chỉ train và validation)**: boosting như V3, đặc trưng TX + `hard_long` (C336) so với TX + `hard_long` + S1–S5 (C336+S), ba horizon, cùng mức phạt, seed cố định. Ngữ nghĩa "có thêm thông tin" ở h = 28 khi giảm dương ở cả hai giai đoạn và KTC khối 8 trên 0 ở train.

**Kết quả train, validation** (`reports/tables/s7_nested.md`): h = 28: +6,6% (3,1 đến 10,5) và +0,9% (−0,5 đến 2,5). **Đạt tiêu chuẩn trên**; ở validation nhỏ và KTC chứa 0. h = 14: +4,0%, +0,9%; h = 7: +3,1%, +1,6%.

### H8 (ghi trước khi chạy trên test, 25/12/2026)
*Khi mô hình đã có đủ số đếm gần và dài hạn, thêm S1–S5 vẫn giảm sai số.* C336+S so với C336, h = 28, test 2026, cùng mã, không chỉnh gì. Test đã được xem nhiều lần cho giả thuyết khác, riêng cặp này chưa từng chấm.
- **Đạt** khi, với nhãn chính, giảm dương và KTC khối 4 và 8 đều trên 0 (chia phần theo tổng thật), đồng thời dương với hệ số đã chín. **Được nhãn thứ hai ủng hộ** khi dấu dương và KTC khối 8 trên 0 với nhãn thứ hai.
- Giả dược: S1–S5 xáo giữa các narrative trong cùng tuần; phải không giúp.
- h = 14, 7 là phụ. Chạy một lần; đạt hay không đều báo, và không thử thêm biến thể.

**Kết quả H8: không đạt** (`reports/tables/s7_nested_test.md`; h = 28, KTC khối 8):

| | Nhãn chính | Nhãn thứ hai |
|---|---|---|
| C336+S so với C336, chia phần | **−0,3% (−1,2 đến 0,8)** | +3,3% (2,3 đến 4,2) |
| Như trên, hệ số đã chín | +4,4% (1,2 đến 7,9) | không tính được |
| Giả dược, chia phần | −0,2% (−0,4 đến 0,0) | +0,1% (0,0 đến 0,3) |

- Phép so chính với nhãn chính không dương nên H8 trượt, dù ba ô còn lại nghiêng về ngữ nghĩa. Không được chọn ô đẹp để báo.
- Nhãn thứ hai dương ở cả ba horizon (2,5–3,3%), giả dược thì không: có thể có tín hiệu nhỏ, phụ thuộc cách gán. Đây là câu để mở, không phải kết luận.
- Bản chạy đầu có in hệ số đã chín cho nhãn thứ hai (0,8 đến 1,8%); số đó sai vì nhãn thứ hai không có trước 2026, đã bỏ.
- **Trả lời cuối**: khi đã có số đếm gần và dài hạn, ngữ nghĩa giúp rõ ở train (3 đến 7%), nhỏ dần ở validation (khoảng 1%) và không thấy ở test với nhãn chính. Dừng ở đây.
