# Câu hỏi vấn đáp

Mỗi câu có phần trả lời để nói thành lời, khoảng nửa phút. Mọi con số lấy từ `docs/report_facts.md`.

## 1. Làm sao biết đây là narrative chứ không phải chủ đề?

Em phân biệt bằng một phép thử đơn giản: narrative phải là một câu mà người ta đồng ý hoặc phản đối được. "AI viết code" thì không, còn "mã do AI viết không đáng tin" thì được. Để kiểm, em đưa bài và câu mệnh đề cho các mô hình khác họ chấm mù trên nửa sau 2025, chấm đúng một lần sau khi đã khóa hệ thống. Có 0,800 số bài thật sự nói đúng mệnh đề và 0,800 số phần tử là narrative thật. Nghĩa là cứ năm phần tử thì có một cái chưa đạt, và em tính cả trường hợp hai bên chấm bất đồng là sai. Em cũng tự chấm mù 100 mục ở lần nghiệm thu trước đó, được 0,94, nhưng em là người làm nên con số ấy chỉ để tham khảo.

## 2. Mô hình ngôn ngữ có tự bịa ra narrative không?

Nó không được quyền tạo narrative từ hư không. Một narrative chỉ sinh ra khi có một vùng bài đủ nhiều tác giả khác nhau, mô hình chỉ viết câu tóm lại vùng đó. Sau đó từng bài phải được hai mô hình khác đọc lại cùng câu mệnh đề, đủ điểm mới được đếm, nên một câu bịa khó gom được người, dù câu quá chung chung thì vẫn có thể lọt. Trong lần chấm trên validation không có bài nào bị gán vào mệnh đề trái lập trường với nó. Cái giá là hệ thống rất kén, chỉ khoảng 8% số bài được gán.

## 3. Vì sao lấy 28 ngày?

Vì với khoảng ngắn hơn, nhãn dễ chạy theo lượng bài chung hơn là theo narrative. Trên dữ liệu học, mối liên hệ đó là 0,38 ở 14 ngày và gần bằng không, −0,06, ở 28 ngày. Em vẫn báo cả 7 và 14 ngày. Em cũng xin nói rõ là quyết định này đưa ra sau khi đã xem số của giai đoạn học, và em chưa thử cửa sổ hai tháng. Đề gợi ý 3, 7 và 14 ngày; em bỏ 3 ngày vì khi đó quá ít trường hợp để chấm.

## 4. Nếu một thread dài tạo ra cả đợt bùng lên thì sao?

Chuyện đó có thật: có tuần một thread chiếm 45,2% số bài. Vì vậy em đếm người chứ không đếm bài, một người viết ba mươi bình luận vẫn chỉ là một. Ở bài toán đoán ý sắp nổi bật, một ý còn phải xuất hiện ở ít nhất 3 thread mới được tính. Phần dự báo số người và Top-5 của cả kho thì không có điều kiện này, nên một thread rất đông vẫn có thể đẩy số lên.

## 5. Mô hình có phải chỉ học hồi quy về trung bình không?

Đây là câu em lo nhất khi làm, nên đối thủ chính của em chính là một công thức hồi quy về trung bình. Hệ thống hơn nó 11,5% về hướng, nhìn qua thì tưởng xong. Nhưng em thử thêm một phép: chia đôi người dùng, cho một bản rút gọn của hệ thống học trên nửa này rồi đếm mốc "hiện tại" trên nửa kia. Phần hơn dự báo hằng số đi từ +10,7% xuống −2,4%. Em nghĩ sai số đếm có góp phần vào con số đẹp ban đầu, nhưng em chưa đo được phần đó lớn bao nhiêu. Phần chia mức thảo luận thì không dùng mốc, và vẫn hơn công thức trộn 8,1% khi chấm bằng nhóm người khác, với điều kiện biết trước tổng của kỳ. Có điều ở đợt công khai trước đầu tiên, chỉ một trong hai bộ gán còn thấy phần này hơn.

## 6. Nếu ngữ nghĩa thắng chỉ vì chính nó tạo ra nhãn?

Em cũng nghi như vậy nên đã thay cả khâu gán bằng hai mô hình khác họ, rồi nhờ thêm trọng tài đọc bài mà không dùng embedding. Theo bộ gán chính, ngữ nghĩa giảm thêm 2,9% sai số hướng. Theo trọng tài thì còn 0,8% và khoảng tin cậy chứa 0, còn bộ thứ hai quá nhiễu ở hướng nên em không dựa vào. Em chỉ dám nói nó giúp rất ít ở khâu dự báo.

## 7. Narrative hoàn toàn mới thì dự báo thế nào?

Thì hệ thống không dự báo được. Nó chỉ dự báo những ý đã có mặt trong kho tại ngày dự báo. Em có đo xem giới hạn này lớn tới đâu: ở giai đoạn học, trong 108 cụm đông người nhất của hai tuần sau ngày dự báo, 106 cụm đã có tâm gần đó trong kho. Tức là ít khi một ý đông người lại xuất hiện từ con số không. Tuy vậy "có tâm gần" chưa chắc là cùng một mệnh đề.

## 8. Nếu AP tăng mà Top-5 giảm thì tin cái nào?

Trước hết em xin tách hai bài toán, vì chúng dễ bị lẫn. AP được đo khi chỉ xét những ý chưa nổi bật và hỏi ý nào sắp vươn lên; ở đó trong năm ý xếp đầu trung bình chỉ khoảng một ý đúng, precision@5 là 0,21, và thêm ngữ nghĩa không làm nó tốt hơn. Con số 3,60 trên 5 là chuyện khác: chọn năm ý đông nhất trong cả kho, kể cả ý đang dẫn đầu, và chép lại tháng trước cũng được đúng như vậy. Còn nếu trong cùng một bài toán mà AP tăng, Top-5 giảm thì em tin theo việc người dùng làm: họ chỉ đọc năm dòng đầu thì Top-5 quan trọng hơn.

## 9. Xác suất 0,7 nghĩa là gì?

Nghĩa là trong nhiều lần hệ thống nói 0,7 thì khoảng bảy phần mười phải xảy ra. Em đã kiểm điều này theo cách đếm của hệ thống. Lời "giảm" khá sát: nhóm được cho xác suất cao nhất nói trung bình 48% và thực tế là 50%. Lời "tăng" thì nói quá: nói 38% mà chỉ có 27%. Nên khi demo hiện khả năng tăng cao, thầy cô nên đọc bớt đi một chút, và nhớ rằng trọng tài chưa xác nhận phần hướng.

## 10. Giả thuyết về ngữ nghĩa không đạt thì đồ án còn gì?

Giả thuyết đó không đạt thật: chênh lệch −0,002, khoảng tin cậy từ −0,011 đến 0,012. Nhưng test của em chỉ nhìn ra được mức chênh khoảng 0,06, nên em nói là chưa thấy tác dụng chứ không nói là không có. Cái còn lại là một hệ thống chạy được từ bài thô tới demo, đoán được số người tốt hơn các công thức đếm theo bộ gán của nó. Và một bài học về cách đặt nhãn mà em nghĩ người khác dùng lại được.

## 11. Trọng tài phủ nhận phần hướng, vậy đồ án thất bại à?

Phần hướng thì chưa chứng minh được, em nhận. Chấm nguyên xác suất đã lưu, trọng tài thấy hệ thống kém một dự báo hằng số 11,3%. Trọng tài ít gọi "tăng" và "giảm" hơn nên luật cho chỉnh lại tần suất, chỉnh xong vẫn là −3,7%, khoảng tin cậy từ −10,5 đến 3,4. Phép chỉnh đó có mượn cả những thời điểm về sau; em thử lại chỉ bằng quá khứ thì là −6,6%, từ −14,0 đến 0,9, kết luận không đổi. Nhưng nếu em dừng ở con số 11,5% thì báo cáo sẽ đẹp mà sai. Em coi việc thấy được kết luận đổi khi đổi cách đo mốc là phần đáng giá nhất, vì rất nhiều bài toán cũng gán nhãn kiểu "tăng so với hiện tại". Phần chia mức thảo luận thì trọng tài có thấy: khi biết tổng của kỳ, hơn giữ nguyên 17,6%. Nhưng so với công thức trộn thì chỉ hơn 3,2% và chưa đạt chuẩn em đặt ra, còn khi chỉ xét narrative từ ba người thì ngang với giữ nguyên, −0,1%.

## 12. Dự báo đăng ký trước được bao nhiêu?

Đợt 30/11 đã chấm chính thức ngày 28/12, đủ 28 ngày. Theo bộ gán chính, hệ thống chia mức thảo luận tốt hơn giữ nguyên 18,9%. Theo bộ gán thứ hai thì chỉ 0,3%, tức gần như không hơn. Hai kết quả này không khớp nhau và một đợt thì chưa đủ để nói bên nào đúng. Về hướng thì kém dự báo theo tỉ lệ nền ở cả hai bộ gán, 2,5% và 5,8%. Trước đó hai ngày em có chấm sơ bộ và số đẹp hơn một chút: mức thảo luận 20,4% và 0,5%, hướng hơn tỉ lệ nền 1,1% theo bộ chính. Em báo cả hai lần, và lấy lần đủ ngày làm số chính. Em cũng phải nói thêm là 21 trong 28 ngày đó đã nằm trong kho dữ liệu lúc em đăng ký, tuy mô hình không dùng. Đợt sạch nhất là 14/12, chấm vào 11/01/2027, vì phần lớn 28 ngày của nó chưa có trong kho lúc em công khai.

## 13. Vì sao Top-5 chỉ ngang việc chép lại?

Vì nhóm dẫn đầu rất ổn định. Những ý đông người nhất tháng này thường vẫn đông nhất tháng sau, nên chép lại đã đúng 3,60 trên 5 và không còn nhiều chỗ để hơn. Nếu chỉ cần năm cái tên thì em khuyên cứ chép lại, không cần mô hình. Hệ thống có ích khi muốn biết bao nhiêu người và chắc chắn tới đâu; ở phần đó nó hơn giữ nguyên 12,1% theo cách đếm của mình.

## 14. Ngữ nghĩa thêm rất ít, vậy tên đề tài có còn đúng không?

Em nghĩ còn, nhưng phải nói rõ nó đúng ở khâu nào. Cùng một ý được viết bằng rất nhiều cách, nên nếu chỉ khớp từ khóa thì tìm đúng bài cùng ý 20,3% số lần, dùng embedding thì 37,3%. Mẫu 300 bài đó cũng là mẫu em đã dùng khi chọn mô hình nên con số có thể hơi lạc quan. Khi đã đếm được theo từng ý rồi thì lịch sử đếm mang gần hết thông tin để dự báo. Đề tài đặt kỳ vọng vào ngữ nghĩa ở cả hai khâu, còn dữ liệu của em chỉ ủng hộ khâu đầu.

## 15. Một người nói hai ý thì tính mấy lần?

Tính hai lần, mỗi ý một lần. Cho nên khi em nói một ý chiếm bao nhiêu phần, đó là phần trong tổng số lượt "một người nói một ý", không phải tỉ lệ người dùng Hacker News. Muốn biết bao nhiêu phần trăm người dùng tin một điều thì dữ liệu này không trả lời được, vì người không viết ra thì em không thấy.

## 16. Demo ghi 72% khả năng tăng, vậy có phải 72% vào Top-5 không?

Không ạ, đó là hai chuyện. Một ý ít người có thể tăng rất rõ mà vẫn đứng xa Top-5, còn một ý đang dẫn đầu có thể giảm mà vẫn ở trong Top-5. Demo để hai con số ở hai chỗ khác nhau. Chính ca 72% này cũng cho thấy hướng khó đo: bộ gán chính gọi là tăng, còn trọng tài đếm từ 6 lên 9 người và xếp là chưa rõ.

## 17. Khoảng 80% có thật sự chứa 80% không?

Nó chứa nhiều hơn. Ở 28 ngày, khoảng này chứa 93% số đếm trên toàn kho, và 88% ở những ý được dự báo từ ba người trở lên. Tức là hệ thống đang quá dè dặt, khoảng rộng hơn mức cần. Một phần vì số người là số nguyên nhỏ, nên khoảng khó cắt cho vừa khít. Em để nguyên chứ không chỉnh lại, vì chỉnh sau khi đã xem test thì không còn công bằng.

## 18. Trọng tài nhiễu như vậy thì sao biết lợi thế biến mất là thật?

Em không dám nói chắc, và báo cáo cũng ghi là chưa chứng minh được. Hai nửa tác giả của trọng tài chỉ tương quan 0,05 về thay đổi, nên một mình trọng tài thì chưa đủ. Em tin hơn vào phép chia đôi tác giả vì nó không dùng trọng tài: vẫn bộ gán chính, vẫn những dự báo ấy, chỉ đổi nhóm người đếm mốc mà kết quả đi từ +10,7% xuống −2,4%. Em cũng thử bỏ ngẫu nhiên một nửa tác giả rồi chấm lại bằng nhãn chính. Hệ thống vẫn hơn hằng số 10,9%, vậy ít người đi chưa đủ làm mất lợi thế.

## 19. Bỏ 10% tác giả mà chỉ 32% số bài được gán giống nhau, vậy số đếm có tin được không?

Tin được trong cùng một kho, còn đổi kho thì phải dè dặt. Trong một lần chạy, kho giữ nguyên qua các tuần (ARI 0,99) nên n và c được đếm cùng một cách. Nhưng nếu dựng lại từ một nhóm tác giả khác, nhiều ý sẽ được viết khác đi hoặc không xuất hiện. Vì thế dự báo của em là dự báo cho kho này, và em phải đo lại bằng bộ gán hai với trọng tài chứ không chỉ dựa vào nhãn của mình.

## 20. Khi dùng thật thì đâu biết trước tổng số người, vậy mức thảo luận có ích gì?

Nó trả lời câu "ý nào chiếm phần lớn hơn", không trả lời "có bao nhiêu người". Muốn có số người thì hệ thống tự ước lượng tổng từ 26 tuần gần nhất, và phần đó được chấm riêng bằng CRPS, hơn giữ nguyên 12,1% theo bộ gán chính. Với những ý từ ba người trở lên, trọng tài chấm mức thảo luận chỉ ngang giữ nguyên, −0,1%, nên em không khuyên dựa vào nó để ra quyết định lớn.

## 21. Hàm `implied` trong `model.py` làm gì?

Nó đổi dự báo số người thành xác suất ba hướng. Với mỗi narrative, hàm thử mọi số người có thể xảy ra ở kỳ sau, hỏi luật gán nhãn xem số đó là giảm, chưa rõ hay tăng, rồi cộng xác suất của các số cùng một hướng theo phân phối nhị thức âm. Nhờ vậy hướng và số người không mâu thuẫn nhau. Sau đó mới lấy trung bình với hồi quy logistic và TabPFN.
