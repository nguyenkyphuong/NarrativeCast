# 08 — Bản đồ hướng thảo luận (khung mới của đồ án, 25/12/2026)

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

**Vì sao cả ngày thử mà ít tiến bộ: phần còn lại để cải thiện rất nhỏ.** Độ lệch Poisson của số tác giả tương lai, mỗi tuần quy về cùng tổng nên chỉ chấm cách chia giữa các narrative. 0% = coi mọi narrative như nhau; 100% = biết đúng cường độ, chỉ còn may rủi khi đếm (`reports/tables/s7_explained.txt`, `scripts/explore/s7_explained.py`).

| Phần giải thích được, h = 28 | Train | Validation |
|---|---|---|
| Giữ nguyên hiện tại | 86% | 87% |
| Nửa hiện tại, nửa dài hạn | 90% | 91% |
| C336 (học, không ngữ nghĩa) | 91% | 93% |
| V3 (học, có ngữ nghĩa) | 92% | 93% |

- V3 so với công thức nửa–nửa: sai số giảm 7,6% (4,4 đến 11,5) trên train, 9,3% (3,6 đến 12,8) trên validation; h = 14: 4,2% và 8,4%; h = 7: 2,2% (KTC chứa 0) và 5,2%. C336 trên validation 9,9%, nên **phần hơn này không quy được cho ngữ nghĩa**.
- Trần là ước lượng: giả sử nhiễu Gamma–Poisson, độ phân tán lấy từ sai số của C336. "Đều nhau" là mốc dễ nên phần trăm trông cao; phải luôn báo kèm mức của "giữ nguyên".

**AUC hướng bị loại khỏi thước đo chính (rút lại D1).** Bỏ ngẫu nhiên một nửa số tác giả làm AUC của công thức về trung bình ở h = 28 tăng từ 0,635 lên 0,683 (`s7_thin.py`): nhãn "tăng so với mức đang đo" thưởng cho nhiễu của mức hiện tại. Hướng vẫn được hiển thị trong demo, suy ra từ dự báo số tác giả, nhưng không dùng để so mô hình.

**Giả thuyết "đếm thiếu là điểm nghẽn" cũng chưa được ủng hộ** bởi phép thử trên. Bài đúng mà bộ chính bỏ sót (62 cặp trong mẫu chấm mù): 28 ngoài bán kính, 21 gần narrative khác rồi bị LLM loại, 10 đã gán cho narrative khác, 3 đúng narrative nhưng LLM loại.

Tài liệu: Patton 2011 (J. Econometrics; qua bản nháp và các bài nối tiếp, [2109.02432](https://arxiv.org/abs/2109.02432)): khi kết quả đo có nhiễu, chỉ một số hàm mất mát giữ đúng thứ hạng mô hình, trong đó có QLIKE; mới đọc qua kết quả tìm kiếm. Abeliuk và cs. 2020 ([2001.06547](https://arxiv.org/abs/2001.06547), tóm tắt): lấy mẫu thưa làm mất khả năng dự đoán và tín hiệu ngoài không bù được. Egami và cs. 2023 ([2306.04746](https://arxiv.org/abs/2306.04746)): sửa ước lượng bằng một mẫu nhãn chuẩn rút với xác suất biết trước. S9 phải đọc bản gốc.
