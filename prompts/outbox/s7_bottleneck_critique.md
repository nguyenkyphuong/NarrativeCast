Bạn là phản biện độc lập, khó tính, về phương pháp. Hãy tìm trên web và phản biện kế hoạch dưới đây. Trả lời bằng tiếng Việt, Markdown, tối đa 900 từ. Mỗi trích dẫn phải có link arXiv/DOI thật mà bạn đã mở; không chắc thì ghi "chưa kiểm". Ưu tiên bài từ 2023.

BÀI TOÁN. Từ bình luận trên một diễn đàn công nghệ, hệ thống tìm các "narrative" (một luận điểm nhiều người cùng khẳng định), đếm số tác giả mỗi narrative theo tuần, rồi dự đoán thị phần của từng narrative trong 7, 14, 28 ngày tới sẽ tăng hay giảm. Khoảng 40 tháng dữ liệu, khoảng 200 narrative.
CÁCH ĐẾM. Embedding chọn narrative gần nhất trong một bán kính, rồi LLM 14B kiểm bài có khẳng định luận điểm không.
SỐ ĐO.
- AUC hướng ở h = 28: công thức về trung bình 0,67; mô hình học không ngữ nghĩa 0,66 (train), 0,70 (validation); có ngữ nghĩa 0,70 và 0,71.
- Trần do nhiễu đếm: nếu biết đúng cường độ thật nhưng số tác giả vẫn là Poisson thì AUC tối đa khoảng 0,87 (h = 28), 0,82 (h = 14), 0,78 (h = 7). Trung vị chỉ 6 tác giả mỗi narrative. Nếu đếm được gấp đôi số tác giả, trần thành 0,93, 0,89, 0,85.
- Chấm mù: bộ gán chính đúng 75%, nhưng chỉ giữ khoảng 49% số bài đúng mà hai bộ gán cùng tìm được. Bộ gán thứ hai đúng 62%, giữ 61%.
- Một lợi ích của ngữ nghĩa thấy ở nhãn chính (sai số giảm 8%) gần như biến mất ở nhãn thứ hai (0,5%).
- Phép thử bác bỏ: bỏ ngẫu nhiên một nửa số tác giả rồi làm lại, AUC của công thức về trung bình ở h = 28 TĂNG từ 0,64 lên 0,68; ở h = 7 giữ 25% tác giả thì giảm từ 0,58 xuống 0,55. Tôi hiểu là nhãn "tăng so với mức hiện tại đo được" thưởng cho nhiễu của mức hiện tại (hồi quy về trung bình), nên AUC hướng là thước đo hỏng.
- Bài đúng mà bộ chính bỏ sót (62 cặp): 28 ngoài bán kính, 21 gần một narrative khác rồi bị LLM loại, 10 đã gán cho narrative khác, 3 đúng narrative nhưng LLM loại.
KẾ HOẠCH ĐANG CÂN NHẮC. (0) Bỏ AUC hướng, chuyển sang dự báo phân bố số tác giả tương lai, chấm bằng độ lệch Poisson và báo "phần giải thích được trên phần có thể giải thích"; (1) Ngừng thử thêm mô hình dự báo; (2) nâng độ phủ của bộ gán: hỏi LLM nhiều narrative gần nhất thay vì một, chỉnh ngưỡng trên mẫu có nhãn; (3) làm lại đếm, đặc trưng, nhãn; (4) so các mô hình như cũ, rồi đo test một lần; (5) trình bày kết quả kèm trần dự đoán.

CÂU HỎI.
1. Lập luận "đếm thiếu là điểm nghẽn" có sai ở đâu? Cách tính trần có lỗ hổng gì?
2. Nâng độ phủ có thể làm dự đoán tệ đi trong trường hợp nào? Nên đo gì trước để biết sớm, rẻ nhất?
3. Có cách nào hiệu quả hơn cho cùng công sức không? Chọn đúng một cách và nói vì sao.
4. Đánh giá dự báo thế nào cho đúng khi nhãn tương lai có sai số đo?
5. Một hội đồng khó tính sẽ tấn công đồ án này ở ba điểm nào?
