# Sổ tay gán nhãn cặp bình luận (S3)

Mỗi cặp gồm hai bình luận Hacker News A và B, từ hai tác giả và hai thread khác nhau, về AI trong lập trình. Một **mệnh đề** là một khẳng định có thể đồng ý hoặc phản đối, kèm lập trường, ví dụ "AI giúp viết code lặp lại nhanh hơn", "code do AI sinh ra khó bảo trì".

Chọn đúng một nhãn:

- **S (cùng)**: A và B cùng đưa ra ít nhất một mệnh đề giống nhau về nội dung **và** cùng chiều lập trường. Không cần cùng câu chữ, cùng công cụ hay cùng ví dụ.
- **O (trái)**: không có mệnh đề chung nào, nhưng có ít nhất một mệnh đề của A mà B khẳng định điều ngược lại (cùng vấn đề, ngược chiều).
- **M (lẫn)**: vừa có mệnh đề giống nhau, vừa có mệnh đề trái nhau.
- **D (khác)**: các trường hợp còn lại. Cùng chủ đề rộng hoặc cùng thái độ chung (cùng khen AI, cùng chê AI) nhưng nói về **điều khác nhau** là D. Bài chỉ hỏi, chỉ chia sẻ link, hoặc không khẳng định gì là D.

Quy tắc:
1. Xét điều tác giả khẳng định, không xét từ khóa trùng nhau.
2. Mệnh đề chung phải đủ cụ thể để viết thành một câu; "AI hữu ích" hay "AI có vấn đề" là quá rộng, trừ khi cả hai bài chỉ nói đúng như vậy.
3. Tiêu đề thread chỉ để hiểu ngữ cảnh, không phải lời tác giả.
4. Phân vân giữa S và D: chỉ chọn S khi viết được một câu mà cả hai tác giả đều đồng ý và đều đã nói ra.
