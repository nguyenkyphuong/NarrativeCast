# Lời nói gợi ý

Khoảng 15 phút, mỗi trang chừng một phút. Đây là lời để tập, không cần đọc nguyên văn.

**Trang 1.** Em chào thầy cô. Đồ án của nhóm em tên là NarrativeCast. Nhóm em thử dự báo xem trong vài tuần tới một cộng đồng sẽ bàn nhiều về ý nào. Trong lúc làm, em gặp một cái bẫy ở cách đặt nhãn, và hôm nay em xin kể cả hai chuyện.

**Trang 2.** Trước hết là chữ narrative. "AI viết code" là một chủ đề, mình không thể đồng ý hay phản đối nó. Còn "mã do AI viết không đáng tin" là một nhận định, có người tin, có người cãi. Em theo dõi những nhận định như vậy. Cứ mỗi thứ Hai, hệ thống đoán xem mỗi nhận định sẽ có bao nhiêu người nhắc tới.

**Trang 3.** Em lấy dữ liệu từ Hacker News, nơi lập trình viên tranh luận rất nhiều về chuyện này. Từ gần 16 triệu bài, em lọc được khoảng 432 nghìn bài. Thầy cô để ý phía bên phải: năm 2026 đông hơn hẳn những năm trước, nên mô hình phải học lại liên tục.

**Trang 4.** Hệ thống lọc bài, gom thành kho narrative, đọc lại từng bài để đếm người, rồi mới dự báo. Chỗ em muốn nhấn là cái kho. Nếu tuần nào cũng gom cụm lại từ đầu thì tuần này một kiểu, tuần sau một kiểu, không theo dõi được gì. Em cũng đếm người thay vì đếm bài, vì có tuần một thread chiếm gần nửa số bài.

**Trang 5.** Narrative máy tìm ra có đúng không? Khi chấm mù trên dữ liệu chưa dùng để chỉnh, khoảng 80% số bài nói đúng mệnh đề được gán. Lần kiểm đầu tiên hệ thống đã trượt, em phải làm lại hai khâu. Nó cũng chỉ nhận 8% số bài, là những bài nói rõ ý.

**Trang 6.** Khi chấm, em đứng ở một ngày thứ Hai và chỉ cho hệ thống thấy quá khứ. Có ba thứ được chấm: bao nhiêu người, mỗi narrative chiếm bao nhiêu phần, và tăng hay giảm. Để chắc chắn không nhìn trước, em có bài kiểm tra tự động xóa hết tương lai đi rồi chạy lại, kết quả phải y nguyên.

**Trang 7.** Đây là bản demo với dự báo ngày 27/04/2026. Chấm xanh là dự báo, dải nhạt là khoảng 80%, hình thoi cam là số thật. Ở dòng được chọn, trước khi biết kết quả, hệ thống đoán 49 người, 72% khả năng tăng và gần như chắc vào Top-5. Thực tế là 52 người, đứng thứ hai. Ca này do máy chọn theo luật có sẵn, em không tự chọn ca đẹp. *(Mở demo thật, tắt "Thực tế sau đó" để thầy cô xem dự báo trước rồi mới bật lên; sau đó bấm "Báo động giả" rồi "Bỏ sót": một ý đang ở 64 người, hệ thống đoán lên mà nó hạ còn 51; một ý từ 5 lên 10 người mà hệ thống không thấy trước.)*

**Trang 8.** Đề hỏi ý nào sẽ nổi bật, và em thấy có hai cách hiểu. Nếu là năm ý đông nhất thì em đúng 3,6 trên 5, nhưng chép lại tháng trước cũng được đúng như vậy. Nếu hỏi ý nào đang chìm mà sắp nổi lên thì khó hơn nhiều: trong năm ý em xếp đầu chỉ khoảng một ý đúng. Khá hơn ngẫu nhiên, nhưng một công thức đơn giản cũng gần bằng. Vì vậy em đi tiếp vào số người và hướng.

**Trang 9.** Đây là phần hướng, chấm theo cách đếm của chính hệ thống. So với đối thủ mạnh là công thức trộn, sai số giảm được 11,5%. Em xin lưu ý đây là sai số của xác suất, không phải tỉ lệ đoán đúng. Câu hỏi tiếp theo là nếu người khác đếm thì có còn như vậy không.

**Trang 10.** Ba dòng trên dùng mốc mà mô hình đã nhìn thấy, đều dương. Ba dòng dưới đo mốc riêng: chia đôi người dùng rồi cho một bản rút gọn học trên một nửa, nhờ trọng tài đọc lại, hoặc dùng bộ gán khác. Cả ba đều âm. Vậy em không thể nói là hệ thống đoán được hướng.

**Trang 11.** Theo em, lý do nằm ở đây. Giả sử tháng này tình cờ đếm được cao hơn bình thường. Tháng sau số đếm về gần mức thật, và nhãn ghi là "giảm". Mô hình nhìn thấy đúng con số cao đó nên đoán giảm là trúng, dù thật ra chẳng ai đổi ý. Khi mốc được đếm trên nhóm người khác thì lợi thế biến mất. Đây là cách giải thích hợp lý nhất em tìm được, chưa phải chứng minh.

**Trang 12.** Phần chia mức thảo luận không dùng mốc đó nên tránh được cái bẫy vừa rồi: trên năm 2026 cả bốn cách chấm đều dương. Nhưng em xin chỉ vào hai dòng cuối. Đó là dự báo em đã công khai trước, chấm khi đủ 28 ngày. Bộ gán chính thấy hơn giữ nguyên 18,9%, bộ thứ hai thấy gần như bằng không. Cũng đợt đó, phần hướng kém cả tỉ lệ nền. Một đợt thì em chưa kết luận được, nên em không dám nói phần này đã chắc.

**Trang 13.** Còn ngữ nghĩa, phần nằm ngay trong tên đề tài. Để nhận ra hai bài cùng một ý thì embedding hơn hẳn khớp từ khóa, và mô hình ngôn ngữ còn hơn nữa. Nhưng khi đoán ý nào sắp nổi thì thêm ngữ nghĩa không thay đổi gì đáng kể. Có thể vẫn có tác dụng nhỏ mà dữ liệu của em không đủ để thấy.

**Trang 14.** Em xin nói thẳng những gì chưa làm được. Dữ liệu 2026 em đã xem nhiều lần nên chỉ coi là mô tả. Ngày 25/12 em công khai trước ba đợt dự báo. Phần xám trên hình là những ngày đã có trong kho lúc đó, tuy mô hình không dùng, còn phần cam là chưa có. Đợt đầu đã chấm ngày 28/12, là hai dòng em vừa chỉ. Đợt cuối nhiều cam nhất nên đáng tin nhất, chấm vào ngày 11/01. Nhãn để chấm đều do máy gán, và em mới thử trên một nền tảng.

**Trang 15.** Lúc em đếm lại mốc hiện tại trên nhóm tác giả còn lại, mô hình mất lợi thế so với dự báo hằng số. Nên nếu thầy cô gặp một bài toán gán nhãn tăng hay giảm so với hiện tại, em nghĩ nên thử phép kiểm này, nó rất rẻ. Em cảm ơn thầy cô, em xin nghe câu hỏi.
