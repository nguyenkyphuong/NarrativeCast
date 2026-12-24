# S3 — Tiền xử lý và biểu diễn văn bản

Tái lập: `make embed` (cắt đơn vị, nhúng) và `make embed-eval` (dựng lại ba bảng so sánh từ nhãn đã commit).
Bảng: `reports/tables/s3_representation.md` (vòng 1), `s3_confirm.md` (vòng xác nhận đầu), `s3_confirm2.md` (vòng xác nhận thứ hai, nguồn của con số chính).

## 1. Kết luận

**Biểu diễn chính: Qwen3-Embedding-4B kèm chỉ dẫn nêu rõ lập trường, trên cả bình luận** (`qwen4b_stance/comment`, 2.560 chiều, cắt ngắn được).

- Trên tập 395.237 bài (bộ lọc thứ hai) và 300 bài neo chưa từng làm neo (vòng xác nhận thứ hai), bài gần nhất cùng mệnh đề ở 37,0% và trái lập trường ở 0,3% trường hợp (chỉ tính khi hai bên cùng gán; theo riêng Claude thì trái lập trường là 2,7%). Hiệu S@1 − O@1 là 0,367 (KTC 95% 0,310–0,423); bản 0.6B đạt 0,260; MiniLM 0,183.
- Vòng xác nhận đầu, trên tập bài cũ, cho 0,450 (0,393–0,507), so với 0.6B 0,307 và mô hình tinh chỉnh lập trường của Ghafouri và cs. 0,230. 4B đứng đầu ở cả hai vòng.
- Đơn vị là cả bình luận: ở bản 0.6B, cắt thành đoạn hơn 0,027 nhưng KTC (−0,027 đến 0,080) chứa 0, nên theo luật ghi trước chọn đơn vị rẻ hơn. Ở bản 4B, cả bình luận hơn đoạn 0,043 (KTC −0,007 đến 0,093), cũng chưa phân định.

**Giới hạn quan trọng cho S4:** ngay cả phương án tốt nhất cũng chỉ có chưa tới một nửa số bài gần nhất thật sự cùng mệnh đề. Độ gần trong không gian embedding **không đủ** để kết luận hai bài thuộc cùng một narrative.

## 2. Đơn vị văn bản

| Đơn vị | Cách cắt | Số đơn vị | Mỗi bài |
|---|---|---|---|
| comment | cả bài | 432.030 | 1,00 |
| passage | các câu liền nhau, khoảng 60 từ, không chồng lấn | 661.415 | 1,53 |
| sentence | từng câu; mảnh dưới 5 từ nhập vào câu trước | 1.777.218 | 4,11 |
| opinion | câu trần thuật có từ về AI hoặc lập trình; không có câu nào thì giữ mọi câu | 1.043.202 | 2,41 |

Vòng 1, vòng xác nhận đầu và phép thử 4B ở mục 4 được làm trên tập của bộ lọc đầu tiên (189.691 bài). Vòng xác nhận thứ hai làm lại phép so trên tập của bộ lọc thứ hai (395.237 bài); kết luận chọn mô hình không đổi. Tập hiện tại (432.030 bài, bộ lọc thứ ba) giữ lại 371.095 bài trong số đó và thêm 60.935 bài; phép so không được làm lại trên tập này.

Đoạn trích lời người khác đã được tách từ S2 nên không được nhúng. Bảng từ dùng cho `opinion` là bảng của tháng đăng, chỉ học từ các tháng trước.

## 3. Mô hình

| Tên | Mô hình | Phát hành | Vai trò |
|---|---|---|---|
| minilm | all-MiniLM-L6-v2 | 08/2021 | mốc chống rò rỉ: có trước toàn bộ dữ liệu |
| mpnet | all-mpnet-base-v2 | 08/2021 | nền của `stance`, tách riêng tác dụng tinh chỉnh |
| stance | StanceAware-SBERT (EMNLP 2024) | 10/2024 | tinh chỉnh để phân biệt ủng hộ và phản đối |
| gemma | EmbeddingGemma-300M | 09/2025 | bản sao công khai `unsloth/embeddinggemma-300m`, vì bản gốc của Google đòi duyệt quyền |
| qwen | Qwen3-Embedding-0.6B | 06/2025 | không chỉ dẫn |
| qwen_stance | cùng trọng số | 06/2025 | thêm chỉ dẫn: xác định khẳng định và việc tác giả ủng hộ hay phản đối |
| **qwen4b_stance** | Qwen3-Embedding-4B, cùng chỉ dẫn | 06/2025 | đối thủ thêm sau vòng xác nhận |

Ngoài ra có hai cách thêm lập trường bằng NLI (DeBERTa, 12/2021): trừ điểm khi hai câu có cực khác nhau (`+cực`), và trừ điểm theo xác suất mâu thuẫn của cặp câu (`+nli`).

**Về rò rỉ.** Vector của mỗi bài chỉ phụ thuộc vào chính bài đó và mô hình đã đóng băng; không có bước nào học từ tập dữ liệu (không chuẩn hóa theo tập, không giảm chiều). Cả hai bản Qwen3 ra đời 06/2025, trước validation và test: file trọng số được nộp ngày 03/06/2025, các lần sửa sau đó trên Hugging Face (revision đang khóa: 0.6B ngày 20/04/2026, 4B ngày 20/06/2025) không đổi trọng số. Với các origin train trước 06/2025, mô hình có thể đã biết ngôn ngữ của giai đoạn đó, nên kết luận chính phải được chạy lại với MiniLM (`embedding.chosen.leak_check`). Gemma phát hành sau mốc 06/2025 nên chỉ là so sánh hồi cứu; nó không thắng ở vòng 1 và không vào chung kết.

## 4. Cách so sánh

**Đơn vị đánh giá là cặp bình luận**, khác tác giả và khác thread, lấy từ 15.012 bình luận 04/2023–06/2025. Điểm của cặp là cosine lớn nhất giữa các đơn vị của hai bài, nên mọi cách cắt được chấm trên cùng nhãn. Sổ tay gán nhãn: `docs/03_codebook_pairs.md` (S cùng mệnh đề, O trái lập trường, D khác, M lẫn).

### Vòng 1: 24 phương án, 2.542 cặp
2.542 cặp quanh 150 bài neo: bài đứng đầu của mọi phương án (1.997), cặp có cực trái nhau (248), cặp ngẫu nhiên (150) và cặp ở hạng giữa, 21–200 (147). Codex gán mọi cặp. Gemini gán 2.102 cặp rồi hết quota; hai bên khớp 86,4% (κ = 0,73). Claude Sonnet gán mù 725 cặp: chỗ hai bên bất đồng và chỗ Gemini chưa gán. Kết quả theo đa số: 725 S, 152 O, 1.510 D, 34 M, 121 không có đa số (bị loại).

Tiêu chí ghi trước là trung bình AUC(S>O) và AUC(S>D). Mọi phương án chỉ đạt khoảng 0,53–0,63 trên nửa báo cáo, và `stance/sentence` đứng đầu nửa chọn. Hai điều khiến kết quả này không dùng để chốt được:

1. Gộp cặp chỉ lấy đầu danh sách nên dải điểm bị cắt cụt, AUC bị nén về 0,5.
2. `stance` phân biệt lập trường tốt (AUC S>O 0,627) nhưng lại thuộc nhóm kém nhất khi tìm bài cùng mệnh đề (S@1 0,29 so với 0,42 của `qwen_stance`). Sparacino và cs. (2026) mô tả đúng hiện tượng này: tinh chỉnh lập trường làm mô hình bám vào từ chỉ cực và quên nội dung.

### Vòng xác nhận: 5 phương án, 300 bài neo mới, 1.291 cặp
Vì hai nửa của vòng 1 đều đã được xem, chỉ số mới (S@1 − O@1) và luật chọn được ghi vào DECISIONS.md trước khi gán nhãn trên bài neo mới. Chỉ số này không phụ thuộc cách gộp cặp vì mọi bài đứng đầu đều được gán. S và O chỉ được tính khi Codex và Claude cùng gán.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) |
|---|---|---|---|
| qwen_stance/passage | 0,360 | 0,027 | 0,333 (0,273–0,393) |
| qwen_stance/comment | 0,350 | 0,043 | 0,307 (0,243–0,370) |
| qwen_stance/opinion | 0,317 | 0,017 | 0,300 (0,243–0,357) |
| minilm/opinion | 0,267 | 0,033 | 0,233 (0,177–0,290) |
| stance/sentence | 0,250 | 0,020 | 0,230 (0,180–0,283) |

### Đối thủ thêm sau: Qwen3-Embedding-4B
S@1 = 0,35 là điểm yếu lớn nhất cho S4, nên một mô hình lớn hơn được thử trên đúng 300 bài neo này. Luật ghi trước: chỉ thay khi KTC của chênh lệch nằm hẳn trên 0.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) |
|---|---|---|---|
| **qwen4b_stance/comment** | 0,453 | 0,003 | 0,450 (0,393–0,507) |
| qwen_stance/comment | 0,350 | 0,043 | 0,307 (0,243–0,370) |

Chênh lệch 0,143 (KTC 0,073–0,213). Cặp của 4B được gán ở một lượt riêng, nên có thể bị lệch do người gán đổi mức khắt khe. Để kiểm tra, 572 cặp của hai phương án được trộn lẫn và Codex gán lại mù: chênh lệch 0,180 (KTC 0,110–0,257), Codex khớp với chính nó ở 94,9% số cặp. Kết luận không đổi. Bài neo ở đây đã được dùng một lần cho vòng xác nhận, nên 4B là phương án thứ sáu được so trên cùng tập neo.

### Vòng xác nhận thứ hai, trên tập 395.237 bài
Bộ lọc chủ đề được làm lại sau vòng trên, và 300 bài neo cũ đã dùng nhiều lần. Vì vậy phép so được làm lại trên 15.012 bài rút lại từ tập mới, với 300 bài neo chưa từng dùng và năm phương án (`reports/tables/s3_confirm2.md`, `configs/embedding_confirm2.csv`). Luật ghi trước: chỉ đổi biểu diễn chính nếu một phương án hơn `qwen4b_stance/comment` với KTC nằm hẳn trên 0.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | 4B/comment hơn (KTC 95%) |
|---|---|---|---|---|
| **qwen4b_stance/comment** | 0,370 | 0,003 | 0,367 (0,310–0,423) | |
| qwen4b_stance/passage | 0,327 | 0,003 | 0,323 (0,270–0,377) | 0,043 (−0,007 đến 0,093) |
| qwen_stance/comment | 0,290 | 0,030 | 0,260 (0,203–0,317) | 0,107 (0,043–0,170) |
| qwen_stance/passage | 0,283 | 0,027 | 0,257 (0,200–0,313) | 0,110 (0,043–0,177) |
| minilm/comment | 0,207 | 0,023 | 0,183 (0,133–0,233) | 0,183 (0,123–0,243) |

- Không phương án nào vượt, nên giữ `qwen4b_stance/comment`. Với `qwen4b_stance/passage` chỉ nói được là chưa thấy khác biệt rõ, không nói được là kém hơn.
- S@1 thấp hơn vòng trước (0,370 so với 0,453). Hai vòng khác tập bài, bài neo và thứ tự người gán, nên chỉ so các phương án trong cùng một vòng.
- Ở vòng này Claude gán cả 1.126 cặp, Codex gán 475 cặp Claude không cho là D. Codex đồng ý với 322/398 cặp S nhưng chỉ 21/68 cặp O của Claude, nên O@1 ở đây là mức thấp; theo riêng Claude, O@1 của 4B/comment là 0,027. κ trên 475 cặp này là 0,32, thấp một phần vì các cặp dễ (cả hai cho D) đã bị bỏ ra.
- Độ vững: theo riêng phiếu Claude, hoặc theo phiếu Codex (651 cặp Claude cho D không có phiếu Codex, tính 0 điểm), 4B/comment vẫn đứng đầu. 154/300 láng giềng của 4B đăng sau bài neo; chỉ xét các bài neo mà cả hai phương án đều chọn bài đăng trước, 4B vẫn hơn 0.6B 0,153 (KTC 0,063–0,252; 111 bài neo) và hơn MiniLM 0,173 (0,061–0,286; 98 bài neo). Codex mặc định chạy không suy luận (`reasoning effort: none`); gán lại 475 cặp ở mức `medium` khớp 97% (κ = 0,93) và các chênh lệch không đổi (0,047; 0,100; 0,103; 0,180).

### Người kiểm chứng nhãn AI
Một người gán mù 50 cặp, lấy theo tầng của nhãn AI (20 S, 10 O, 20 D), không thấy nhãn AI (`reports/tables/s3_human.md`). Trùng khớp 84%, κ = 0,75 (KTC 95% 0,56–0,91). 40 cặp thuộc vòng 1 và 10 cặp thuộc vòng xác nhận đầu.
- Trái lập trường: cả 10 cặp AI cho là O, người cũng cho là O.
- Cùng mệnh đề: trong 20 cặp AI cho là S, người đồng ý 17, một cặp là M, hai cặp là D.
- Khác mệnh đề: trong 20 cặp AI cho là D, người cho 5 cặp là S. Khi đọc lại, vài cặp trong số này còn tranh cãi được (chẳng hạn hai bài cùng nói AI thay thế lập trình viên nhưng có vẻ khác chiều), nên không kết luận AI khắt khe quá hay người dễ tính quá. Nhãn của người được giữ nguyên, không sửa sau khi so.

Cùng người đó gán mù thêm 40 cặp của vòng xác nhận thứ hai (16 S, 8 O, 16 D theo AI; `reports/tables/s3_human2.md`): trùng khớp 80%, κ = 0,70 (KTC 95% 0,50–0,87), 12 cặp ghi không chắc. Người đồng ý với 15/16 cặp AI cho là cùng mệnh đề, và cho là cùng mệnh đề ở 4/16 cặp AI cho là khác. Cả hai lần, bất đồng hay gặp nhất là AI cho D còn người cho S (tổng 9/36 cặp D). Nếu người đúng thì tỉ lệ 37,0% là ước lượng thấp, nhưng mẫu nhỏ và nhiều cặp tranh cãi được, nên không kết luận và không sửa số nào. Hạn chế: chỉ một người gán, chỉ bài tối đa 600 ký tự, các cặp hai AI bất đồng không nằm trong mẫu, và bản dịch do Claude (cũng là một bên gán nhãn) làm, có kèm bản gốc.

Gemini cũng gán mù 150 cặp chọn ngẫu nhiên từ 572 cặp trộn ở trên, để có họ mô hình thứ ba: khớp Codex 86,7% (κ = 0,76). Ở 68 cặp mà Codex và Claude cùng một nhãn, Gemini đồng ý 88%; chỗ lệch chủ yếu là Gemini cho D khi hai bên kia cho S (7 cặp), nên S@1 tuyệt đối có thể hơi cao nếu tính theo Gemini.

Mẫu người kiểm lấy theo tầng nên 84% là độ khớp trên mẫu này, không phải trên mọi cặp.

## 5. Điều đáng biết cho giai đoạn sau

- **Độ tương đồng cao chưa phải là cùng ý.** Với `qwen4b_stance/comment`, tỉ lệ S của bài đứng đầu tăng theo cosine: 32% ở tứ phân vị thấp nhất (0,79–0,87), 36%, 49%, và 64% ở nhóm cao nhất (0,91–0,95). Cặp ngẫu nhiên có trung vị 0,72, nên ngưỡng cosine phải đặt theo từng mô hình (bản 0.6B: trung vị 0,65; S từ 24% đến 45%). Tính lại bằng `python -m narrativecast.embed.confirm cosine`.
- **NLI theo cặp có dấu hiệu giúp tách lập trường** ở vòng 1 (`qwen_stance/opinion`: AUC S>O từ 0,565 lên 0,628 trên nửa báo cáo; `stance/opinion` chỉ từ 0,633 lên 0,640). Chênh lệch này chưa có KTC và chưa được xác nhận trên bài neo mới. Kênh cực (`+cực`) gần như không có tác dụng.
- **Cắt ngắn vector** xuống 256 chiều gần như không mất gì ở vòng 1, nhưng mới thử trên đơn vị `opinion` của các mô hình nhỏ. Muốn cắt vector 4B thì phải đo lại trước (có thể dùng nhãn vòng xác nhận thứ hai).

## 6. Lưu trữ

`data/embeddings/<mô hình>/<đơn vị>/<tháng>.npy` (float16, đã chuẩn hóa) kèm `<tháng>.hashes` (mã băm từng văn bản theo thứ tự dòng) và `<tháng>.json`: mã băm trọng số, revision, ngày phát hành, câu dẫn, mã băm văn bản theo thứ tự, phiên bản thư viện, kiểu số. Khi đọc, hàm `corpus_embeddings(cfg, "main")` đối chiếu lại mã băm văn bản và mô hình rồi báo lỗi nếu lệch.

Bốn bộ vector của tập hiện tại (`embedding.chosen`, 4,7 GB): ba bộ trên 432.030 bình luận và bài gốc (4B, 0.6B, MiniLM) và một bộ 0.6B trên 661.415 đoạn. Chỉ văn bản chưa từng nhúng mới được tính (60.784 bài, 82.777 đoạn khác nhau): 4B và 0.6B trên hai GPU T4 của Kaggle (`scripts/s3_kaggle.sh`, 42 phút), MiniLM tại máy; phần còn lại dùng lại theo mã băm. Kiểm sau khi ghép:
- đủ 48 tháng ở cả bốn bộ, thứ tự dòng trùng `topic.parquet`, mã băm văn bản khớp, chuẩn trong khoảng 0,9995–1,0005, không có giá trị hỏng;
- toàn bộ vector cũ (371.095 bài, 578.460 đoạn) giống từng bit với bản sao trước khi ghép; mọi vector mới của 4B và 0.6B trùng với gói tải về;
- cosine của 4B và 0.6B trên cùng 6.000 cặp ngẫu nhiên tương quan 0,57 (mới–mới), 0,56 (cũ–cũ), 0,55 (mới–cũ), nên hai phần mới, cũ dùng chung được; ghép sai một vế thì chỉ còn 0,15–0,20;
- tính lại một mẫu (nửa mới, nửa cũ) rồi so với bản lưu, cosine thấp nhất: MiniLM 0,9999 (80 bài), 0.6B 0,9998 (48 bài và 48 đoạn), 4B 0,9995 (200 bài, ở một phiên Kaggle riêng; ngưỡng ghi trước là 0,99).

### Cách nạp

`corpus_window(cfg, start, end, role)` trong `narrativecast.embed.encode` là cách nên dùng tại một origin T: gọi với `end = T`. Hàm chỉ đọc các tháng cần, trả bảng đơn vị (kèm `t, author, root, parent, type`) và ma trận float32 cùng thứ tự dòng, báo lỗi khi cache lệch, và từ chối mốc sau 06/2025 nếu không ghi `after_dev=True`. Cửa sổ 28 ngày giữa 2025 (9.044 bài): dưới 0,2 giây; nạp cả bốn bộ tốn khoảng 0,56 GB bộ nhớ. `corpus_embeddings` nạp mọi tháng, kể cả test; chỉ dùng khi thật sự cần toàn bộ. Nhân ma trận phải ở float32: float16 trên CPU chậm hơn hàng trăm lần.

Khóa nối: `post_id` của đơn vị = `id` của bài. Trong `topic.parquet`, `type` 1 là bài gốc (story), 2 là bình luận; `t` là giây UTC; bài gốc có `root` = `id` và `parent` = 0.

### Nhãn cặp dùng lại được

| File | Cặp | Cách chọn cặp | Bên gán |
|---|---|---|---|
| `configs/embedding_pairs.csv` | vòng 1: 2.542 | bài đứng đầu của các phương án và cặp ngẫu nhiên | Codex, Gemini (`agy`), Claude phân xử |
| `configs/embedding_confirm.csv` | vòng xác nhận 1: 1.554 | bài đứng đầu trên bài neo mới | Codex mọi cặp, Claude các cặp khác D |
| `configs/embedding_confirm2.csv` | vòng xác nhận 2: 1.126 | như trên, tập 395.237 bài | Claude mọi cặp, Codex các cặp khác D |

Trước khi dùng lại cần biết:
- **`label` trống không có nghĩa là thiếu nhãn.** Ở hai file xác nhận, phần lớn ô trống là cặp bên gán đầu cho D (929/1.007 và 651/780); phần còn lại là hai bên bất đồng. Hai file này không có nhãn D nào ở cột `label`, nên lọc bỏ ô trống sẽ mất toàn bộ cặp D.
- Tỉ lệ S/O/D không phải tỉ lệ tự nhiên, vì cặp chủ yếu là bài đứng đầu. Trong 150 cặp ngẫu nhiên chỉ có 9 cặp S.
- Chỉ gồm bình luận tối đa 1.200 ký tự; không có bài gốc.
- Khoảng một nửa số cặp có b đăng sau a, và nhãn trải tới 06/2025. Ngưỡng chỉnh trên các cặp này là hồi cứu với mọi origin sớm hơn.
- Có 6 cặp lặp trong hoặc giữa các file: khử trùng (không kể thứ tự a, b) trước khi chia tập.
- Lấy văn bản từ `data/interim/candidates` (đủ mọi id), không từ `topic.parquet`, vì một số bài bị bộ lọc mới loại.

## 7. Giới hạn

- **Bình luận được nhúng một mình, không kèm bài cha.** Câu trả lời ngắn ("đúng vậy") mất nghĩa: khoảng 15% số bài dưới 100 ký tự và khoảng 37% bình luận có bài cha nằm ngoài tập chính. Ngữ cảnh có sẵn ở `parent_text`, `root_title` trong `data/interim/candidates`.

- Nhãn do các họ LLM gán. Người chỉ kiểm 50 cặp (mục 4), do một người gán, chỉ gồm bình luận ngắn (tối đa 600 ký tự), đọc bản dịch kèm bản gốc. Vòng xác nhận dùng Codex và Claude; Gemini chỉ gán 150 cặp để đối chiếu.
- Ở vòng xác nhận, Claude chỉ gán các cặp Codex không cho là D (vòng thứ hai thì ngược lại). Cách này không làm S hay O tăng sai, nhưng bỏ sót cặp S mà Codex cho là D.
- Tìm láng giềng trong cả 27 tháng, gồm cả bài đăng sau bài neo. Đây là phép đo chất lượng biểu diễn, không phải mô phỏng dự báo.
- "Bài neo mới" là bài chưa từng làm neo; 16/300 bài neo vòng hai từng là vế b của một cặp cũ và 181/300 cùng thread với một bài đã dùng. Không cặp nào lặp lại. KTC mô tả dao động giữa các bài neo, không giữa các thread.
- Qwen3-Embedding phát hành 06/2025 và được chọn trên giai đoạn phát triển (đến 06/2025). Kết quả dự báo trên giai đoạn phát triển vì thế là hồi cứu; từ 07/2025 trở đi mới sạch cả về ngày phát hành lẫn việc chọn biểu diễn (07–12/2025 là validation, test từ 01/2026). `minilm/comment` (2021) dùng để kiểm tra điều này.
- Chỉ dẫn `qwen_stance` được viết một lần, không tinh chỉnh trên nhãn.
- Nhúng trên GPU khác nhau cho sai số số học nhỏ; kiểu số và thiết bị được ghi trong từng file JSON.

## 8. Soát chéo

Codex soát toàn bộ code S3 (`docs/external/s3_review_codex.md`). Đã sửa: hàm đọc cache không đối chiếu mô hình; ghi cache không an toàn khi bị ngắt; tháng xen kẽ làm lệch dòng; KTC của chênh lệch từng tính trên nửa báo cáo; id bài được gửi kèm lên Colab. Mục pool thiên vị được xử lý bằng vòng xác nhận.
