# Outline slide và kịch bản mini-project — bản chờ review

Ngày soạn: 02/12/2026. **Trạng thái: đề xuất nội dung, chưa thiết kế slide.**

Nguồn chính: [final report](../reports/mini-project/final_report.pdf),
[source LaTeX](../reports/mini-project/latex/main.tex) và
[metrics đã hậu kiểm](../outputs/benchmark_m3/reference/metrics.csv).

## 1. Định hướng trình bày

Đây là bài **tái lập thực nghiệm các phương pháp đã công bố** trong điều kiện
của nhóm. Lời dẫn dùng “chúng tôi”, trình bày việc nhóm đã làm và quan sát được.
Không gọi đây là thuật toán mới, không nói đã tái lập nguyên vẹn số đo của một
bài báo cụ thể, không gọi hậu kiểm của nhóm là kiểm chứng bởi bên độc lập.

Mạch kể: **tái lập điều gì → dữ liệu và cách đo → kết quả → đánh đổi → demo
kết quả đã lưu → giới hạn và điều rút ra**. Phần lý thuyết chỉ đủ để hiểu thí
nghiệm; không biến bài mini-project thành bài seminar.

Đề xuất **12 slide chính, khoảng 14 phút**, dành thêm tối đa 1 phút dự phòng.
Thời gian dưới đây gồm nói, chỉ biểu đồ, chuyển slide và thao tác demo; cần tập
thử để chốt tốc độ thực tế, không phải cam kết đọc lời dẫn đúng từng giây.
Ba slide dự phòng không nằm trong phần trình bày chính.

Phân vai đề xuất để review: Tuệ Linh trình bày slide 1–6 (6 phút 50 giây),
Thu Thủy trình bày slide 7–12 (7 phút 10 giây). Có thể đổi sau khi hai thành viên
thống nhất; đây chưa phải phân công đã chốt.

## 2. Outline tổng thể

| Slide | Tiêu đề dự kiến | Vai trò trong câu chuyện | Thời lượng | Mốc video |
| --- | --- | --- | --- | --- |
| 1 | Tái lập tìm kiếm tương tự trên SIFT1M | Giới thiệu đề tài và phạm vi | 40 giây | 00:00–00:40 |
| 2 | Chúng tôi tái lập những gì? | Phân biệt phương pháp gốc và phần nhóm thực hiện | 60 giây | 00:40–01:40 |
| 3 | Dữ liệu và ground truth theo từng subset | Giải thích nền tảng so sánh | 65 giây | 01:40–02:45 |
| 4 | Bốn cách tìm top-10 | Tóm tắt cơ chế và implementation | 75 giây | 02:45–04:00 |
| 5 | Chọn tham số trước, đánh giá sau | Làm rõ tuning, sampling và cách đo | 80 giây | 04:00–05:20 |
| 6 | Ở 1M: tốc độ phải đi cùng recall | Trình bày kết quả chính | 90 giây | 05:20–06:50 |
| 7 | Khi tăng N, lợi thế có thay đổi? | Đối chiếu quy mô; tách batch và single-query | 70 giây | 06:50–08:00 |
| 8 | Tăng tốc phải trả chi phí gì? | Build time, RSS và bundle size | 70 giây | 08:00–09:10 |
| 9 | LSH: recall tăng, tốc độ vẫn thấp | Phân tích một kết quả không thuận lợi | 70 giây | 09:10–10:20 |
| 10 | Demo kết quả đã lưu và hậu kiểm | Minh họa ID, recall và khả năng truy nguyên | 110 giây | 10:20–12:10 |
| 11 | Kết quả này có giới hạn gì? | Nêu độ bao phủ và trường hợp hụt ngưỡng | 65 giây | 12:10–13:15 |
| 12 | Điều chúng tôi rút ra từ bài tái lập | Kết luận theo điều kiện đo | 45 giây | 13:15–14:00 |

## 3. Nội dung và lời dẫn từng slide

### Slide 1 — Tái lập tìm kiếm tương tự trên SIFT1M

**Thông điệp:** So sánh các phương pháp có sẵn để hiểu đánh đổi, không đề xuất phương pháp mới.

**Trên slide:**

- Scalable Similarity Search: Exact vs. ANN.
- Tái lập thực nghiệm trên SIFT1M — Exact, LSH, HNSW, IVF.
- Đinh Trương Tuệ Linh — 2570441; Đinh Thị Thu Thủy — 2570508.

**Hình dự kiến:** Một query đi vào tập vector, đầu ra là top-10; chỉ minh họa
bài toán, không dùng hình này làm kết quả đo.

**Lời dẫn:**

> Chào thầy và các bạn. Chúng tôi là Tuệ Linh và Thu Thủy. Trong mini-project
> này, chúng tôi tái lập việc áp dụng Exact Search, LSH, HNSW và IVF trên SIFT1M.
> Mục tiêu của nhóm là hiểu khi nào việc chấp nhận kết quả gần đúng có thể giúp
> tìm kiếm nhanh hơn, và phải đánh đổi bao nhiêu thời gian xây chỉ mục cũng như
> bộ nhớ. Các phương pháp đều đã được công bố; phần trình bày tập trung vào
> cách chúng tôi thực hiện và những gì quan sát được trong thiết lập của nhóm.

**Chuyển ý:** “Trước hết, chúng tôi làm rõ phần nào được kế thừa và phần nào nhóm thực hiện.”

**Nguồn:** Trang bìa và mục 1.1 của report.

### Slide 2 — Chúng tôi tái lập những gì?

**Thông điệp:** Phạm vi tái lập là áp dụng và đối chiếu các phương pháp trong một thiết lập cụ thể.

**Trên slide:** Hai cột ngắn.

| Kế thừa | Nhóm thực hiện |
| --- | --- |
| LSH p-stable — Datar và cộng sự | Cài đặt lại LSH và Exact baseline |
| HNSW — Malkov và Yashunin; IVF qua Faiss | Dùng HNSW/IVF của Faiss, giao diện tìm kiếm chung |
| SIFT1M từ ANN-Benchmarks | Tạo subset, tính ground truth, tuning và đo lặp |

Dòng cuối: “Thiết lập của nhóm khác công bố gốc; chưa đối chiếu khớp nguyên vẹn số đo gốc.”

**Hình dự kiến:** Bảng hai cột, tránh sơ đồ nhiều tầng hoặc tuyên bố “đóng góp mới”.

**Lời dẫn:**

> Chúng tôi dựa vào LSH p-stable, HNSW và các implementation của Faiss. Với
> LSH, nhóm cài đặt lại cơ chế hash và lấy candidate; với HNSW và IVF, chúng
> tôi dùng implementation có sẵn của Faiss rồi đưa về cùng giao diện với
> Exact. Phần thực hành của nhóm gồm xử lý dữ liệu, tạo ground truth theo từng
> subset, chọn tham số và ghi nhận kết quả. Chúng tôi lấy dữ liệu từ
> ANN-Benchmarks nhưng không chạy toàn bộ framework của họ. Vì phần cứng,
> tham số và số query khác công bố gốc, chúng tôi xem đây là bài tái lập thực
> nghiệm các phương pháp trong điều kiện môn học, chưa phải xác nhận lại toàn
> bộ kết quả định lượng của một bài báo cụ thể.

**Chuyển ý:** “Để các phương pháp được so sánh trên cùng cơ sở, bước đầu tiên là chuẩn bị dữ liệu và đáp án tham chiếu.”

**Nguồn:** Mục 1.1, 1.3 và tài liệu tham khảo [1]–[4] trong report.

### Slide 3 — Dữ liệu và ground truth theo từng subset

**Thông điệp:** Mỗi tập base cần có ground truth riêng.

**Trên slide:**

- SIFT1M: 1.000.000 base vector, 128 chiều, khoảng cách L2, top-10.
- Base lồng nhau: 10K → 100K → 500K → 1M.
- 10.000 query: 1.000 tuning / 9.000 evaluation, không giao nhau.
- Tính lại exact top-10 cho từng subset; giữ original ID.

**Hình dự kiến:** Bốn tập lồng nhau và nhánh chia query. Ghi chú nhỏ:
“Benchmark cuối lấy mẫu 256 query evaluation”, tránh khiến người xem hiểu đã đo đủ 9.000.

**Lời dẫn:**

> Dữ liệu gồm một triệu vector SIFT, mỗi vector có 128 chiều. Chúng tôi giữ
> nguyên số chiều và tăng số lượng base vector từ 10 nghìn đến một triệu;
> vì vậy phép so sánh này khảo sát quy mô theo số vector. Các subset được tạo
> lồng nhau và giữ ánh xạ về ID gốc. Một điểm quan trọng là top-10 của một query
> phụ thuộc tập base đang xét. Do đó, chúng tôi tính lại ground truth trên từng
> subset, thay vì dùng đáp án của tập một triệu cho các tập nhỏ. Query được
> chia riêng cho tuning và evaluation. Trong benchmark cuối, nhóm dùng cùng
> mẫu 256 query evaluation cho mọi phương pháp và quy mô.

**Chuyển ý:** “Trên các tập dữ liệu đó, bốn phương pháp khác nhau chủ yếu ở cách giảm phạm vi tìm kiếm.”

**Nguồn:** Mục 1.2 và 2 của report.

### Slide 4 — Bốn cách tìm top-10

**Thông điệp:** Exact quét toàn bộ; ANN giảm phạm vi tìm kiếm bằng hash, đồ thị hoặc phân cụm.

**Trên slide:**

| Phương pháp | Cơ chế chính | Implementation của bài |
| --- | --- | --- |
| Exact | Vét cạn khoảng cách L2 | NumPy, float64, batch/chunk |
| LSH | Hợp candidate từ các hash bucket | Gaussian p-stable, single-probe |
| HNSW | Tìm kiếm trên đồ thị phân cấp | Faiss IndexHNSWFlat |
| IVF | Tìm trong các inverted lists được chọn | Faiss IndexIVFFlat |

Ghi chú: “ANN rerank bằng float64; LSH không exact fallback; IVF không dùng PQ.”

**Hình dự kiến:** Bốn hình minh họa nhỏ có cùng query/đầu ra; không đặt toàn bộ công thức LSH trên slide chính.

**Lời dẫn:**

> Exact tính khoảng cách đến toàn bộ base bằng phép toán ma trận, có chia batch
> và chunk. Với LSH, chúng tôi đưa vector vào các hash bucket, lấy hợp candidate
> từ nhiều bảng rồi xếp hạng lại. HNSW dùng đồ thị phân cấp để tìm vùng chứa các
> hàng xóm gần; IVF chia dữ liệu thành các lists và chỉ tìm trong một số lists
> được chọn. Trong bài này, HNSW và IVF dùng Faiss; IVF là bản Flat, chưa nén bằng
> product quantization. Các adapter ANN đều có bước rerank. Chúng tôi không
> thêm exact fallback cho LSH để che trường hợp thiếu candidate. Cũng cần lưu ý
> các implementation có chi phí khác nhau, nên kết quả đo không chỉ phản ánh
> riêng ý tưởng lý thuyết của thuật toán.

**Chuyển ý:** “Để tránh chọn tham số từ kết quả cuối, chúng tôi tách việc tuning khỏi evaluation.”

**Nguồn:** Mục 1.3, 2.1 và 7.1 của report.

### Slide 5 — Chọn tham số trước, đánh giá sau

**Thông điệp:** Tham số đã được khóa trước evaluation; timing và bộ nhớ có phạm vi đo rõ ràng.

**Trên slide:** Luồng bốn bước.

1. Tuning split → thử grid; ngưỡng recall 0,90 / 0,95.
2. Khóa tham số cho cả bốn N.
3. Evaluation: 256 query, warm-up 16, đo 3 lượt, batch size 128.
4. Hậu kiểm ID, distances, recall và checksum.

Dòng setup: “CPU, một luồng; build 1 lần/worker; single-query 16 query × 3; RSS mỗi 20 ms.”

**Hình dự kiến:** Timeline có vạch rõ giữa tuning và evaluation. Hardware/version chi tiết chuyển slide dự phòng.

**Lời dẫn:**

> Chúng tôi chọn tham số trên tuning split theo hai ngưỡng recall là 0,90 và
> 0,95. Trong các ứng viên đạt ngưỡng, nhóm chọn cấu hình có thời gian quan sát
> được thấp nhất rồi khóa lựa chọn trước khi đánh giá. Evaluation dùng cùng
> 256 query, có warm-up và ba lượt đo; throughput lấy từ trung vị thời gian.
> Chúng tôi đo single-query latency riêng, không suy từ QPS. Mỗi worker xây
> index một lần và đo RSS của process. Phần search timing gồm tìm candidate,
> tìm kiếm và rerank, không gồm tải dữ liệu hay ghi file. Sau đo, chúng tôi nạp
> lại kết quả để kiểm tra tính nhất quán. Đây là hậu kiểm nội bộ của nhóm;
> phần tuning timing chỉ một lượt mỗi ứng viên vẫn là một giới hạn của bài.

**Chuyển ý:** “Với thiết lập đó, trước tiên chúng tôi nhìn vào kết quả ở quy mô một triệu vector.”

**Nguồn:** Mục 2; cấu hình `config/benchmark_m3.json`.

### Slide 6 — Ở 1M: tốc độ phải đi cùng recall

**Thông điệp:** HNSW có throughput cao nhất trong các cấu hình đã đo; recall thực tế giữa các phương pháp không bằng nhau.

**Trên slide:** Bảng rút gọn, **cấu hình chọn cho ngưỡng 0,95**, cùng Exact.

| Phương pháp | Recall@10 | QPS | Speedup/Exact |
| --- | ---: | ---: | ---: |
| Exact | 1,00000 | 22,12 | 1,00× |
| LSH | 0,96016 | 2,25 | 0,10× |
| HNSW | 0,96328 | 2.815,97 | 127,33× |
| IVF | 0,99453 | 227,38 | 10,28× |

Chân slide: “Batch throughput, mẫu 256 query, median 3 lượt; cùng ngưỡng tối thiểu, không cùng recall chính xác.”

**Hình dự kiến:** Bảng là nội dung chính; nếu thêm scatter chỉ dùng panel 1M
của Hình 1, không nhét cả bốn panel cùng bảng.

**Lời dẫn:**

> Đây là kết quả ở một triệu vector, với các cấu hình đã chọn cho ngưỡng recall
> tối thiểu 0,95. Exact đạt recall một và khoảng 22 query mỗi giây. HNSW đạt
> recall khoảng 0,9633 và khoảng 2.816 query mỗi giây, tương ứng speedup batch
> khoảng 127 lần. IVF đạt recall cao hơn, khoảng 0,9945, nhưng throughput thấp
> hơn HNSW. LSH cũng vượt ngưỡng 0,95, tuy nhiên chậm hơn Exact trong
> implementation của nhóm. Vì recall thực tế khác nhau, chúng tôi diễn giải
> đây là so sánh tại một mức chất lượng tối thiểu, không phải khẳng định các
> phương pháp đang cho kết quả có chất lượng hoàn toàn ngang nhau. Các số này
> cũng chỉ áp dụng cho batch workload đã đo.

**Chuyển người, nếu dùng phân vai đề xuất:** “Tiếp theo, Thủy sẽ trình bày sự thay đổi theo quy mô và chi phí để có được throughput này.”

**Nguồn:** Mục 3 và phụ lục; `metrics.csv`, `target_comparisons.csv`, N = 1M, target = 0,95.

### Slide 7 — Khi tăng N, lợi thế có thay đổi?

**Thông điệp:** ANN chưa nhất thiết nhanh hơn Exact ở tập nhỏ; QPS không phải single-query latency.

**Trên slide:**

- Biểu đồ QPS theo N, cấu hình chọn cho 0,95.
- 10K: Exact 1.273,37 QPS; HNSW 1.102,71; IVF 885,57.
- HNSW 1M: batch ≈ 0,355 ms/query; single-query p50 ≈ 10,96 ms.

**Hình dự kiến:** Một panel QPS của Hình 2, phóng lớn; hai con số latency đặt
trong một khung chú thích. Trục QPS log, N ghi 10K/100K/500K/1M, đơn vị query/s.

**Lời dẫn:**

> Khi nhìn theo quy mô, chúng tôi thấy lợi thế ở một triệu vector không xuất
> hiện giống nhau ở tập nhỏ. Tại 10 nghìn, Exact có throughput cao hơn HNSW
> và IVF ở các cấu hình chọn cho 0,95. Khi N lớn hơn, HNSW và IVF có lợi thế rõ
> hơn trong run này. Tuy nhiên, các cấu hình có thể đổi theo N và thời gian chịu
> ảnh hưởng tải nền; chúng tôi chưa suy ra độ phức tạp thuật toán từ bốn điểm
> này. Một phân biệt nữa là HNSW ở 1M có batch time khoảng 0,355 ms/query, trong
> khi p50 của lời gọi từng query là khoảng 10,96 ms. Hai số đo trả lời hai câu
> hỏi khác nhau, nên không dùng nghịch đảo QPS làm latency của một request.

**Chuyển ý:** “Throughput cao cũng cần được đặt cạnh thời gian xây index và tài nguyên sử dụng.”

**Nguồn:** Mục 4, Hình 2; `generated/query_scaling.tex`.

### Slide 8 — Tăng tốc phải trả chi phí gì?

**Thông điệp:** HNSW có build time cao; RSS và kích thước bundle là hai đại lượng khác nhau.

**Trên slide:** Bảng 1M, cùng lựa chọn 0,95.

| Phương pháp | Build (s) | Peak RSS (MiB) | Bundle (MiB) |
| --- | ---: | ---: | ---: |
| Exact | 2,05 | 1.653,7 | 991,8 |
| LSH | 111,92 | 1.426,2 | 651,3 |
| HNSW | 360,51 | 1.743,9 | 1.121,8 |
| IVF | 24,01 | 1.732,0 | 992,3 |

Chân slide: “Build: 1 lần; RSS: toàn process; bundle: index + state cần cho adapter.”

**Hình dự kiến:** Bảng hoặc ba nhóm cột có trục riêng; không chồng seconds và
MiB lên một trục. Nếu slide quá dày, để RSS/bundle vào bảng nhỏ cạnh chart build.

**Lời dẫn:**

> Ở cùng quy mô một triệu, HNSW mất khoảng 360 giây để build, còn IVF khoảng
> 24 giây. Vì vậy, nếu dữ liệu phải xây lại thường xuyên, lợi thế query của
> HNSW cần được cân nhắc cùng chi phí này. Về bộ nhớ, RSS ở đây gồm cả process,
> input và workspace, không chỉ riêng index. Bundle trên đĩa lại gồm state
> cần để adapter hoạt động, chẳng hạn base dùng cho rerank bên cạnh index Faiss.
> Do đó chúng tôi không đồng nhất hai cột này. LSH có RSS thấp hơn Exact trong
> run này nhưng query chậm hơn; chỉ nhìn một chỉ số tài nguyên cũng chưa đủ
> để lựa chọn phương pháp.

**Chuyển ý:** “Kết quả của LSH cho thấy rõ vì sao tăng recall chưa chắc tạo ra lợi thế tốc độ.”

**Nguồn:** Mục 5; bảng metrics cho N = 1M. Hình 3 dùng khi cần minh họa xu hướng đầy đủ.

### Slide 9 — LSH: recall tăng, tốc độ vẫn thấp

**Thông điệp:** Tuning giúp recall nhưng candidate set còn lớn.

**Trên slide:**

- Cùng pilot 10K, 1.000 tuning query:
  `(L,K,w) = (24,4,250): 0,3267 → (32,4,500): 0,9626`.
- 1M evaluation, cấu hình `(32,5,500)`: recall 0,96016; QPS 2,25.
- Trung bình ≈ 208.241 candidate/query, tức 20,8% base.

**Hình dự kiến:** Hai khối tách rõ “pilot/tuning 10K” và “evaluation 1M”.
Không nối các recall này thành một đường tăng trưởng duy nhất vì khác tập query/N.

**Lời dẫn:**

> Với LSH, chúng tôi bắt đầu từ một preset có recall thấp. Trên cùng một nghìn
> tuning query của tập 10K, thay đổi số bảng, số hash và độ rộng bucket giúp
> recall tăng từ khoảng 0,3267 lên 0,9626. Nhưng kết quả evaluation ở 1M cho
> thấy đạt ngưỡng recall chưa đủ: cấu hình chọn cho tập này vẫn chỉ đạt khoảng
> 2,25 QPS. Nó phải rerank trung bình hơn 208 nghìn candidate mỗi query, tương
> đương khoảng một phần năm base. Candidate lớn và chi phí dict/set là những
> yếu tố chúng tôi cần xem xét thêm. Chưa có profiling tách riêng nên nhóm
> không định lượng đóng góp của từng nguyên nhân. Đây là giới hạn của cách
> triển khai và cấu hình đã khảo sát, không phải kết luận chung rằng LSH luôn chậm.

**Chuyển ý:** “Sau đây chúng tôi minh họa cách đối chiếu kết quả đã lưu của cả bốn phương pháp.”

**Nguồn:** Mục 3, 5, 6.2; LSH pilot và metrics. Chưa có thí nghiệm multi-probe để trình bày.

### Slide 10 — Demo kết quả đã lưu và hậu kiểm

**Thông điệp:** Có thể đối chiếu query, neighbor và recall từ raw results; đây là replay, không đo live.

**Trên slide trước khi chuyển terminal:**

- Nhãn lớn: “Replay kết quả benchmark đã lưu”.
- Cùng query ID → top-10 từng phương pháp → tính lại recall.
- Checksum và query alignment; số QPS hiển thị là số đã ghi nhận.

**Thao tác và lời dẫn, tổng 110 giây:**

| Thời gian trong demo | Thao tác | Lời dẫn gợi ý |
| --- | --- | --- |
| 0–15 giây | Giữ slide mở đầu | “Phần demo này đọc lại kết quả đã lưu, không chạy tìm kiếm hay đo tốc độ mới. Chúng tôi dùng nó để minh họa đầu ra và cách đối chiếu.” |
| 15–45 giây | Chạy lệnh 10K bên dưới; chỉ original query ID và top-10 | “Cả bốn phương pháp đang hiển thị cùng query ID gốc. Danh sách top-10 có thể khác nhau; recall được tính lại trên toàn bộ 256 query đã lưu so với kết quả Exact.” |
| 45–80 giây | Chạy lệnh 1M; chỉ recall và recorded QPS | “Ở tập một triệu, các chỉ số khớp với bảng đã trình bày. Chữ recorded QPS cho biết đây là thời gian của run tham chiếu, không phải thời gian thực thi đoạn demo này.” |
| 80–100 giây | Mở `reference/audit.json`, chỉ status và source verification | “Ngoài replay này, chúng tôi đã có bước hậu kiểm với base và ground truth, kiểm tra lại distances và recall. Đây vẫn là kiểm tra nội bộ của nhóm.” |
| 100–110 giây | Quay lại slide | “Các file được lưu để truy nguyên kết quả; việc chạy lại toàn bộ benchmark là một bước riêng.” |

Lệnh chạy từ repository root:

```powershell
.\.venv\Scripts\python.exe -m experiments.demo_results --size 10000
.\.venv\Scripts\python.exe -m experiments.demo_results --size 1000000
```

Chuẩn bị trước: cài environment, có reference NPZ, terminal chữ lớn, chạy thử
cả hai lệnh trước buổi quay. Không cài package, tải dataset hay chạy benchmark
trong phần demo. Nếu lỗi đọc file, dùng ảnh output đã chụp từ lần chạy thật và
nói rõ đang xem output lưu sẵn; không dựng lại output giả.

**Chuyển ý:** “Cuối cùng, chúng tôi nêu những giới hạn cần giữ khi diễn giải các kết quả này.”

**Nguồn:** Mục 7.2; [hướng dẫn demo](M4_REPORT_DEMO.md); `experiments/demo_results.py`.

### Slide 11 — Kết quả này có giới hạn gì?

**Thông điệp:** Bằng chứng đủ cho nhận xét trong thiết lập đã đo, chưa đủ cho kết luận tổng quát.

**Trên slide:** Bốn ý ngắn.

- Một dataset, 128 chiều, một máy CPU, workload tĩnh.
- Evaluation lấy mẫu 256/9.000 query; tuning timing một lượt, build một lần.
- Implementation khác nhau; chưa profiling, nhiều seed hay tải đồng thời.
- HNSW 500K, lựa chọn ngưỡng 0,90: evaluation 0,89961 → ghi “không đạt”.

Ghi chú người nói: evaluation 10K từng được xem trong smoke M2; không gọi là
tập hoàn toàn chưa từng quan sát. Cấu hình 0,95 của HNSW 500K đạt 0,96758 và là
lựa chọn khác đã khóa trước; không dùng nó để thay lựa chọn 0,90 sau evaluation.

**Lời dẫn:**

> Các nhận xét của chúng tôi giới hạn trong một dataset, một số chiều và một
> máy CPU. Mẫu evaluation có 256 query; tuning timing và build chưa được lặp
> ở mức đầy đủ để loại bỏ nhiễu, và evaluation 10K từng được dùng ở bước smoke.
> Các implementation cũng khác nhau giữa NumPy, Python và Faiss. Một trường
> hợp cụ thể là HNSW 500K: cấu hình chọn cho ngưỡng 0,90 đạt trên tuning nhưng
> chỉ đạt 0,89961 ở evaluation. Chúng tôi giữ nguyên lựa chọn và ghi nhận không
> đạt, thay vì chọn lại từ kết quả cuối. Vì những giới hạn đó, nhóm chưa khẳng
> định khớp số đo của các bài báo gốc hoặc phương pháp nào tốt nhất cho mọi workload.

**Chuyển ý:** “Trong phạm vi này, bài tái lập giúp chúng tôi rút ra ba nhận xét chính.”

**Nguồn:** Mục 3, 7.1; target comparisons, HNSW/500K/0,90.

### Slide 12 — Điều chúng tôi rút ra từ bài tái lập

**Thông điệp:** Chọn phương pháp dựa trên chất lượng, chế độ query và chi phí vòng đời index.

**Trên slide:**

1. Exact là mốc kiểm tra và vẫn cạnh tranh ở tập nhỏ.
2. HNSW/IVF có lợi thế khác nhau về throughput và build trong run này.
3. LSH nhắc chúng tôi kiểm tra cả candidate/chi phí thực thi, không chỉ recall.

Dòng cuối: “Kết luận trong thiết lập của nhóm; cần đối chiếu thêm khi thay workload.”

**Hình dự kiến:** Ba kết luận ngắn; footer dẫn tới source/report trong gói nộp,
chưa đặt QR hoặc URL repository khi chưa có địa chỉ công khai được xác nhận.

**Lời dẫn:**

> Qua bài tái lập, chúng tôi hiểu rõ hơn việc chọn ANN không chỉ là tìm QPS
> lớn nhất. Exact vẫn cần làm mốc kiểm tra và có tốc độ cạnh tranh ở quy mô
> nhỏ. Trong run này, HNSW có throughput cao ở tập lớn, còn IVF build nhanh
> hơn và giữ recall cao. Với LSH, tuning tăng recall nhưng chưa đem lại lợi thế
> tốc độ cho implementation của nhóm. Những kết quả này giúp chúng tôi liên
> hệ cơ chế của từng phương pháp với cách đo thực tế, trong phạm vi dữ liệu
> và phần cứng đã sử dụng. Chúng tôi xin cảm ơn thầy và các bạn.

**Nguồn:** Mục 6 và 7.3 của report.

## 4. Slide dự phòng — không tính vào 14 phút

| Slide | Nội dung | Khi nào dùng |
| --- | --- | --- |
| A1 — Cấu hình và môi trường | Bảng tham số 0,95 ở bốn N; M=16, efConstruction=100; nlist/nprobe; CPU identifier, RAM, phiên bản thư viện | Khi được hỏi về fairness hoặc cách chọn tham số |
| A2 — Kiểm chứng và giới hạn số đo | Ground truth subset; tie-breaking; trường hợp HNSW hụt 0,90; single-query 48 quan sát; phân biệt audit nội bộ với tái lập bên ngoài | Khi cần giải thích tính đúng hoặc độ tin cậy |
| A3 — Tài liệu và nguồn kết quả | Datar et al.; Malkov & Yashunin; Faiss; ANN-Benchmarks; manifest/selection/raw results của nhóm | Khi hỏi bài dựa trên nguồn nào; lưu trích dẫn đầy đủ |

Ước lượng hoàn vốn build trong mục 6.3 của report **không đưa vào phần chính**
để tránh quá tải. Nếu cần thêm vào dự phòng, phải ghi là ước lượng đại số từ
batch throughput, không phải số query hòa vốn đo trực tiếp.

## 5. Quy ước khi chuyển outline thành slide

- Dùng một thông điệp chính mỗi slide; lời dẫn nằm trong speaker notes, không
  đưa nguyên đoạn văn lên slide. Nhãn và nhận xét dùng tiếng Việt, giữ tên thuật
  toán/chỉ số tiếng Anh khi cần.
- Giữ màu nhất quán với report: Exact đen, LSH cam, HNSW xanh dương, IVF xanh teal;
  kèm marker/tên để không phụ thuộc duy nhất vào màu.
- Vẽ lại/phóng lớn từng panel cần dùng từ dữ liệu và code PGFPlots; không chụp
  nguyên trang report 4 biểu đồ rồi thu nhỏ.
- Mọi bảng/hình ghi N, target, đơn vị và phạm vi đo. Trong phần kết quả chính,
  dùng cấu hình chọn cho 0,95; trường hợp 0,90 phải gắn nhãn riêng.
- Recall hiển thị 5 chữ số thập phân; QPS/build 2; MiB 1. Dùng quy ước dấu phẩy
  thập phân và dấu chấm hàng nghìn nhất quán. Không đổi QPS thành latency.
- Đặt nguồn ngắn ở chân slide lý thuyết/dữ liệu và kết quả; trích dẫn đầy đủ ở A3.
  Path sử dụng tương đối, không có tên thư mục máy cá nhân.
- Các cụm nên dùng: “trong thiết lập của chúng tôi”, “cấu hình đã khảo sát”,
  “hậu kiểm nội bộ”, “tái lập thực nghiệm”. Tránh “thuật toán chúng tôi đề xuất”,
  “chứng minh HNSW tốt nhất”, “đã tái lập hoàn toàn bài báo”, “đã kiểm chứng độc lập”.

## 6. Những điểm cần bạn review trước khi làm slide

1. Mạch 12 slide và thời lượng khoảng 14 phút có phù hợp không?
2. Phân vai Linh 1–6, Thủy 7–12 có phù hợp với hai thành viên không?
3. Bạn muốn giữ demo terminal khoảng 1 phút 50 giây, hay thay bằng output chụp sẵn?
4. Mức độ chi tiết ở slide 8–9 có vừa sức trình bày không, hay cần rút bảng để
   tăng thời gian giải thích?

Sau khi bạn review, mới chốt nội dung và thiết kế slide. Tài liệu này chưa
đánh dấu phần làm slide hoặc quay video trong TODO là hoàn tất.
