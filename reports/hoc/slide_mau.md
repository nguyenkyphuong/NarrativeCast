---
title: "NarrativeCast"
subtitle: "Dự báo mức thảo luận của narrative trên mạng xã hội"
author: "Nhóm 3 - IE403"
---

## Tụi em muốn biết điều gì?

- Dân lập trình đang cãi nhau nhiều về AI viết code
- Bốn tuần nữa họ sẽ còn nói về ý nào?
- Ví dụ một ý: "Mã do AI viết không đáng tin"

::: notes
Mở bằng một ví dụ của chính người nói sẽ tự nhiên hơn. Nói rõ narrative là câu có thể đồng ý hoặc phản đối, còn "AI viết code" chỉ là chủ đề.
Khi làm lại: có thể chèn ảnh chụp trang chủ Hacker News, nhớ che tên tài khoản.
:::

## Dữ liệu

:::::: columns
::: {.column width="40%"}
- Hacker News, từ 01/2023 đến 12/2026
- Lọc còn 432.030 bài
- 73.978 tác giả
:::
::: {.column width="60%"}
![](hinh/volume.png)
:::
::::::

::: notes
Ban đầu có 15.844.178 bài. Chọn Hacker News vì đủ dài, có giờ đăng chính xác, người viết đúng là lập trình viên. Bộ lọc còn sót: recall tính cả hai vòng khoảng 0,69.
:::

## Cách làm

1. Lọc bài đúng chủ đề
2. Gom các bài gần nghĩa thành narrative
3. Cho mô hình ngôn ngữ đọc lại từng bài
4. Đếm số người nói mỗi ý
5. Dự báo cho 7, 14 và 28 ngày tới

::: notes
Khi làm lại: vẽ thành sơ đồ bằng tay trong PowerPoint, năm ô nối mũi tên. Nói thêm vì sao đếm người: có tuần một thread chiếm 45,2% số bài.
:::

## Dự báo cái gì?

- **Số người** sẽ nhắc tới mỗi ý
- **Mức thảo luận**: ý đó chiếm phần bao nhiêu
- **Hướng**: tăng, giảm hay chưa rõ

Mỗi thứ Hai dự báo một lần, chỉ dùng bài đăng trước ngày đó.

::: notes
Thầy hay hỏi rò rỉ dữ liệu ở đây. Trả lời: tuần nào có kết quả rồi mới được dùng để học, và có test tự động xóa bài tương lai rồi dựng lại.
:::

## Demo

![Dự báo ngày 27/04/2026 và kết quả thật](hinh/demo.png)

::: notes
Nên mở demo.html chạy trực tiếp. Ảnh này để phòng khi máy chiếu trục trặc. Nhóm tự chụp lại ca mình thích.
:::

## Top-5: chưa hơn được cách chép lại

- Hệ thống đúng 3,60 trên 5
- Chép lại tháng trước cũng đúng 3,60 trên 5
- Mấy ý đứng đầu ít khi thay đổi

::: notes
Nói thẳng, đừng né. Nếu chỉ cần năm cái tên thì chép lại là đủ. Hệ thống có ích ở số người và độ chắc chắn.
:::

## Kết quả ban đầu khá tốt

![Sai số giảm được so với từng đối thủ](hinh/rivals.png)

::: notes
So với đối thủ chính (công thức trộn), sai số về hướng ở 28 ngày thấp hơn 11,5%. So với đối thủ mạnh nhất là 5,5%. Đây là theo cách đếm của chính nhóm, nói câu này để dẫn sang trang sau.
:::

## Nhưng đổi người đếm thì khác

![Bên phải số 0 là hơn dự báo hằng số](hinh/rulers.png)

::: notes
Trang quan trọng nhất, nói chậm. Màu xanh: mốc là số mô hình đã thấy. Màu cam: mốc do bên khác đếm. Chia đôi tác giả, giữ nguyên dự báo, kết quả đi từ +10,7% xuống -2,4%.
:::

## Vì sao lại như vậy?

- Tháng này tình cờ đếm được nhiều người
- Tháng sau về mức bình thường
- Nhãn ghi "giảm", dù không ai đổi ý

Mô hình thấy con số cao đó nên đoán "giảm" là dễ trúng.

::: notes
Đây là hồi quy về trung bình. Phải nói là cách giải thích hợp lý nhất, chưa chứng minh được. Khi làm lại: vẽ một đường ngang và hai chấm, một chấm cao, một chấm về gần đường.
:::

## Chia mức thảo luận: tốt trên test, chưa chắc ở đợt mới

| Ai đếm | Hơn giữ nguyên | Hơn công thức trộn |
|:-------|:--------------:|:------------------:|
| Bộ gán chính | 32,9% | 14,7% |
| Người viết khác | 28,4% | 8,1% |
| Trọng tài | 17,6% | 3,2% |
| Bộ gán hai | 11,3% | 5,8% |

::: notes
Phải nói kèm: tính khi đã biết tổng của kỳ; với ý từ ba người trở lên thì trọng tài thấy chỉ ngang giữ nguyên (-0,1%). Đợt công khai trước 30/11, chấm chính thức đủ 28 ngày: +18,9% theo bộ chính, chỉ +0,3% theo bộ hai (sơ bộ là +20,4% và +0,5%). Đừng nói phần này đã chắc.
:::

## Ngữ nghĩa có giúp không?

- Tìm bài cùng ý: từ 20,3% lên 37,3%
- Đoán ý sắp nổi: gần như không đổi

::: notes
20,3% là khớp từ khóa, 37,3% là embedding. Ở khâu đoán, chênh -0,002 (-0,011 đến 0,012). Nói là chưa thấy tác dụng, đừng nói là không có.
:::

## Còn hạn chế

- Nhãn do máy gán, phần hướng chưa có người kiểm
- Dữ liệu 2026 đã xem nhiều lần
- Mới thử một nền tảng, một chủ đề

::: notes
Ba đợt dự báo đã công khai: đợt 30/11 đã chấm ngày 28/12, hai đợt sau chấm ngày 04/01 và 11/01/2027. Nếu trình bày sau các ngày đó thì phải cập nhật số.
:::

## Tụi em rút ra được gì?

Muốn nói một ý "đang tăng" so với hiện tại, hãy đo "hiện tại" thêm một lần bằng nguồn khác.

Cảm ơn thầy và các bạn!

::: notes
Nếu được hỏi có dùng AI không: có, báo cáo đã ghi rõ ở mục Khai báo dùng AI.
:::
