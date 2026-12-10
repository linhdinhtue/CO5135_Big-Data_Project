# Outline slide và kịch bản mini-project — kịch bản đã duyệt

Ngày soạn: 02/12/2026 · **Cập nhật: 10/12/2026.** Kịch bản đã được duyệt. Nhóm đã triển khai [nguồn Beamer 14 slide](slides/main.tex)
và đã biên dịch, kiểm tra bố cục PDF ([slides/main.pdf](slides/main.pdf)): theme màu HCMUT, logo, bảng kèm
biểu đồ cột cho slide 6, 8, 11 và thẻ số liệu cho slide 4, 10. Speaker notes là tùy chọn (`slides/notes/slide-XX.tex`,
không có thì bỏ qua). Phân vai vẫn là dự kiến.

Nguồn nội dung: [final report LaTeX hiện tại](latex/main.tex),
[metrics reference](../../outputs/benchmark_m3/reference/metrics.csv),
[kết quả bổ sung supp-01](../../outputs/supplementary/supp-01/metrics.csv).
Số mục dưới đây đối chiếu theo nguồn LaTeX, không theo số trang PDF cũ.

## 1. Định hướng trình bày

Nhóm trình bày quá trình **tái lập thực nghiệm** các phương pháp đã công bố,
cách chạy, kết quả và giới hạn trong điều kiện môn học. Các phép hậu kiểm là
kiểm tra nội bộ; nhóm chưa tái lập nguyên vẹn thiết lập của một bài báo cụ thể.

Mạch kể: **phạm vi → dữ liệu/cách đo → kết quả reference → chi phí và LSH →
đối chiếu timer/baseline → demo → giới hạn và kết luận**.

Bản này có **14 slide chính, dự kiến 14 phút**, gồm demo 60 giây; bốn slide dự
phòng không tính vào thời lượng. Thời gian là ngân sách nói/chuyển slide, chưa
được xác nhận bằng buổi tập. Nhóm dự kiến Linh trình bày 1–7 (6 phút 35 giây),
Thủy trình bày 8–14 (7 phút 25 giây); phân công còn chờ thống nhất.

### Mục 7 được đưa vào đâu?

| Phần report | Phần trình bày | Cách sử dụng |
| --- | --- | --- |
| 7.1 Grid Recall–QPS | Slide 7; A1 | Tách tuning một lượt khỏi evaluation |
| 7.2 Scaling | Slide 7; A1 | Xu hướng bốn mức N, không suy ra độ phức tạp |
| 7.3 Wrapper/clean/core | Slide 10 | Đối chiếu latency trong supp-01 |
| 7.4 Baseline Faiss Flat | Slide 11 | Tỷ lệ cùng run, baseline ghi rõ |
| 7.5 Bộ nhớ và ngoại suy | Slide 8; A2 | Phân biệt bundle đo được với quy mô ước tính |
| 7.6 Độ ổn định, LSH pilot | Slide 9, 13; A4 | Candidate của pilot; CV và giới hạn timing |

Mục 7.1, 7.2, 7.5 và phần pilot/ổn định của 7.6 phân tích lại dữ liệu đã lưu.
Phần đo mới D1–D3 nằm trong supp-01 (7.3–7.4), dùng máy khác reference.

## 2. Outline tổng thể

| Slide | Tiêu đề | Thời lượng | Mốc video |
| --- | --- | --- | --- |
| 1 | Tái lập tìm kiếm tương tự trên SIFT1M | 35 giây | 00:00–00:35 |
| 2 | Nhóm tái lập những gì? | 45 giây | 00:35–01:20 |
| 3 | Dữ liệu và ground truth theo từng subset | 55 giây | 01:20–02:15 |
| 4 | Bốn cách tìm top-10 | 60 giây | 02:15–03:15 |
| 5 | Chọn tham số trước, đánh giá sau | 65 giây | 03:15–04:20 |
| 6 | Ở 1M: tốc độ phải đi cùng recall | 75 giây | 04:20–05:35 |
| 7 | Khi tăng N và tăng recall, tốc độ thay đổi thế nào? | 60 giây | 05:35–06:35 |
| 8 | Tăng tốc phải trả chi phí gì? | 65 giây | 06:35–07:40 |
| 9 | LSH: recall tăng, tốc độ vẫn thấp | 60 giây | 07:40–08:40 |
| 10 | Latency đang đo thuật toán hay wrapper? | 85 giây | 08:40–10:05 |
| 11 | Đổi baseline, mức tăng tốc còn bao nhiêu? | 85 giây | 10:05–11:30 |
| 12 | Demo kết quả đã lưu và hậu kiểm | 60 giây | 11:30–12:30 |
| 13 | Kết quả này có giới hạn gì? | 50 giây | 12:30–13:20 |
| 14 | Điều nhóm rút ra từ bài tái lập | 40 giây | 13:20–14:00 |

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

> Chào thầy và các bạn. Nhóm là Tuệ Linh và Thu Thủy. Trong mini-project
> này, nhóm tái lập việc áp dụng Exact Search, LSH, HNSW và IVF trên SIFT1M.
> Mục tiêu của nhóm là hiểu khi nào việc chấp nhận kết quả gần đúng có thể giúp
> tìm kiếm nhanh hơn, và phải đánh đổi bao nhiêu thời gian xây chỉ mục cũng như
> bộ nhớ. Các phương pháp đều đã được công bố; phần trình bày tập trung vào
> cách nhóm thực hiện và những gì quan sát được trong thiết lập của nhóm.

**Chuyển ý:** “Trước hết, nhóm làm rõ phần nào được kế thừa và phần nào nhóm thực hiện.”

**Nguồn:** Trang bìa và mục 1.1 của report.

### Slide 2 — Nhóm tái lập những gì?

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

> Nhóm dựa vào LSH p-stable, HNSW và các implementation của Faiss. Với
> LSH, nhóm cài đặt lại cơ chế hash và lấy candidate; với HNSW và IVF, nhóm dùng implementation có sẵn của Faiss rồi đưa về cùng giao diện với
> Exact. Phần thực hành của nhóm gồm xử lý dữ liệu, tạo ground truth theo từng
> subset, chọn tham số và ghi nhận kết quả. Nhóm lấy dữ liệu từ
> ANN-Benchmarks nhưng không chạy toàn bộ framework của họ. Vì phần cứng,
> tham số và số query khác công bố gốc, nhóm xem đây là bài tái lập thực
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

> Dữ liệu gồm một triệu vector SIFT, mỗi vector có 128 chiều. Nhóm giữ
> nguyên số chiều và tăng số lượng base vector từ 10 nghìn đến một triệu;
> vì vậy phép so sánh này khảo sát quy mô theo số vector. Các subset được tạo
> lồng nhau và giữ ánh xạ về ID gốc. Một điểm quan trọng là top-10 của một query
> phụ thuộc tập base đang xét. Do đó, nhóm tính lại ground truth trên từng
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
> và chunk. Với LSH, nhóm đưa vector vào các hash bucket, lấy hợp candidate
> từ nhiều bảng rồi xếp hạng lại. HNSW dùng đồ thị phân cấp để tìm vùng chứa các
> hàng xóm gần; IVF chia dữ liệu thành các lists và chỉ tìm trong một số lists
> được chọn. Trong bài này, HNSW và IVF dùng Faiss; IVF là bản Flat, chưa nén bằng
> product quantization. Các adapter ANN đều có bước rerank. Nhóm không
> thêm exact fallback cho LSH để che trường hợp thiếu candidate. Cũng cần lưu ý
> các implementation có chi phí khác nhau, nên kết quả đo không chỉ phản ánh
> riêng ý tưởng lý thuyết của thuật toán.

**Chuyển ý:** “Để tránh chọn tham số từ kết quả cuối, nhóm tách việc tuning khỏi evaluation.”

**Nguồn:** Mục 1.3, 2.1 và 8.1 của report.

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

> Nhóm chọn tham số trên tuning split theo hai ngưỡng recall là 0,90 và
> 0,95. Trong các ứng viên đạt ngưỡng, nhóm chọn cấu hình có thời gian quan sát
> được thấp nhất rồi khóa lựa chọn trước khi đánh giá. Evaluation dùng cùng
> 256 query, có warm-up và ba lượt đo; throughput lấy từ trung vị thời gian.
> Nhóm đo single-query latency riêng, không suy từ QPS. Mỗi worker xây
> index một lần và đo RSS của process. Phần search timing gồm tìm candidate,
> tìm kiếm và rerank, không gồm tải dữ liệu hay ghi file. Sau đo, nhóm nạp
> lại kết quả để kiểm tra tính nhất quán. Đây là hậu kiểm nội bộ của nhóm;
> phần tuning timing chỉ một lượt mỗi ứng viên vẫn là một giới hạn của bài.

**Chuyển ý:** “Với thiết lập đó, trước tiên nhóm nhìn vào kết quả ở quy mô một triệu vector.”

**Nguồn:** Mục 2; cấu hình `config/benchmark_m3.json`.

### Slide 6 — Ở 1M: tốc độ phải đi cùng recall

**Thông điệp:** HNSW có throughput cao nhất trong các cấu hình đã đo; recall thực tế giữa các phương pháp không bằng nhau.

**Trên slide:** Bảng rút gọn, **cấu hình chọn cho ngưỡng 0,95**, cùng Exact.

| Phương pháp | Recall@10 | QPS | Speedup/Exact NumPy float64 |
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
> khoảng 127 lần so với Exact NumPy float64. Nhóm sẽ đối chiếu thêm với
> baseline Faiss Flat ở phần thực nghiệm bổ sung. IVF đạt recall cao hơn, khoảng 0,9945, nhưng throughput thấp
> hơn HNSW. LSH cũng vượt ngưỡng 0,95, tuy nhiên chậm hơn Exact trong
> implementation của nhóm. Vì recall thực tế khác nhau, nhóm diễn giải
> đây là so sánh tại một mức chất lượng tối thiểu, không phải khẳng định các
> phương pháp đang cho kết quả có chất lượng hoàn toàn ngang nhau. Các số này
> cũng chỉ áp dụng cho batch workload đã đo.

**Chuyển ý:** “Nhóm xem tiếp kết quả này thay đổi thế nào khi tăng số vector.”

**Nguồn:** Mục 3 và phụ lục; `metrics.csv`, `target_comparisons.csv`, N = 1M, target = 0,95.

### Slide 7 — Khi tăng N và tăng recall, tốc độ thay đổi thế nào?

**Thông điệp:** Lợi thế phụ thuộc quy mô và tham số tìm kiếm; bốn điểm đo không xác định độ phức tạp thuật toán.

**Trên slide:**

- Reference, evaluation: 10K — Exact 1.273,37 QPS; HNSW 1.102,71; IVF 885,57.
- Reference, tuning 1M: HNSW tăng `efSearch` 16 → 256: recall 0,805 → 0,997; QPS khoảng 4.429 → 709.
- Các điểm tuning đo một lượt; cấu hình evaluation đã khóa, không chọn lại.

**Hình dự kiến:** Một panel QPS theo N; cạnh đó là hai điểm đầu/cuối của HNSW tuning 1M, gắn nhãn riêng. Không nối tuning và evaluation thành cùng một đường.

**Lời dẫn:**

> Ở 10K, Exact vẫn có throughput cao hơn hai cấu hình HNSW và IVF đã chọn.
> Khi tăng N, lợi thế thay đổi. Mục 7 bổ sung góc nhìn từ toàn bộ grid tuning:
> ở 1M, tăng efSearch giúp recall HNSW từ khoảng 0,805 lên 0,997, nhưng QPS
> giảm từ khoảng 4.429 xuống 709. Nhóm dùng các điểm này để hiểu đánh đổi,
> không chọn lại tham số trên evaluation. Hồi quy scaling cũng chỉ mô tả
> bốn mức N đã đo; cấu hình thay đổi và overhead có ảnh hưởng, nên nhóm chưa
> diễn giải hệ số hồi quy thành độ phức tạp của thuật toán.

**Chuyển người dự kiến:** “Tiếp theo, Thủy trình bày chi phí tài nguyên và các phép đo bổ sung để hiểu rõ hơn kết quả.”

**Nguồn:** Mục 4, 7.1–7.2; [query scaling](latex/generated/query_scaling.tex), [grid tuning](latex/generated/extra_recall_qps_curves.tex). Chi tiết IVF và hồi quy để ở A1.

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

**Ghi chú bổ sung trên slide:** HNSW khoảng 1.176 byte/vector theo bundle 1M; ngoại suy 100M khoảng 110 GiB — **ước tính tuyến tính, chưa đo**. Không đồng nhất mức này với RAM vận hành.

**Hình dự kiến:** Bảng hoặc ba nhóm cột có trục riêng; không chồng seconds và
MiB lên một trục. Nếu slide quá dày, để RSS/bundle vào bảng nhỏ cạnh chart build.

**Lời dẫn:**

> Ở một triệu vector, HNSW mất khoảng 360 giây để build, còn IVF khoảng
> 24 giây. Nhóm vì vậy cân nhắc throughput cùng tần suất xây lại index.
> RSS gồm toàn process; bundle gồm index và state phục vụ adapter, nên hai
> cột này mang ý nghĩa khác nhau. Mục 7 quy đổi bundle HNSW thành khoảng
> 1.176 byte mỗi vector. Nếu ngoại suy tuyến tính lên 100 triệu vector,
> bundle khoảng 110 GiB. Đây chỉ là ước tính, chưa phải phép đo ở quy mô đó
> hay mức RAM đủ để vận hành. Nhóm chưa thử nén vector hoặc chia dữ liệu nhiều máy.

**Chuyển ý:** “Kết quả của LSH cho thấy rõ vì sao tăng recall chưa chắc tạo ra lợi thế tốc độ.”

**Nguồn:** Mục 5, 7.5; [bảng bộ nhớ](latex/generated/extra_memory.tex); bảng metrics cho N = 1M. Hình 3 dùng khi cần minh họa xu hướng đầy đủ.

### Slide 9 — LSH: recall tăng, tốc độ vẫn thấp

**Thông điệp:** Tuning giúp recall nhưng candidate set còn lớn.

**Trên slide:**

- Cùng pilot 10K, 1.000 tuning query:
  `(L,K,w) = (24,4,250): 0,3267 → (32,4,500): 0,9626`.
- 1M evaluation, cấu hình `(32,5,500)`: recall 0,96016; QPS 2,25.
- Trung bình ≈ 208.241 candidate/query, tức 20,8% base.
- Pilot 10K: mọi cấu hình đạt recall ≥ 0,95 phải rerank ít nhất khoảng 35% base.

**Hình dự kiến:** Hai khối tách rõ “pilot/tuning 10K” và “evaluation 1M”.
Không nối các recall này thành một đường tăng trưởng duy nhất vì khác tập query/N.

**Lời dẫn:**

> Trên cùng một nghìn tuning query của tập 10K, nhóm cải thiện recall LSH
> từ khoảng 0,3267 lên 0,9626. Nhưng biểu đồ pilot ở Mục 7 cho thấy mọi cấu
> hình đạt 0,95 đều phải rerank ít nhất khoảng 35 phần trăm base. Ở evaluation
> 1M, cấu hình được chọn xét hơn 208 nghìn candidate mỗi query và chỉ đạt
> 2,25 QPS. Hai tỷ lệ candidate thuộc các quy mô và split khác nhau, nhóm
> trình bày riêng. Kết quả gợi ý candidate lớn là một nguyên nhân của chi phí;
> nhóm chưa tách riêng thời gian hash, dict/set và rerank của LSH bằng profiling.

**Chuyển ý:** “Ngoài candidate, nhóm còn kiểm tra xem cách đo và baseline ảnh hưởng đến kết luận thế nào.”

**Nguồn:** Mục 3, 5, 6.2, 7.6; [LSH pilot](latex/generated/extra_lsh_pilot.tex) và metrics. Chưa có thực nghiệm multi-probe để trình bày.

### Slide 10 — Latency đang đo thuật toán hay wrapper?

**Thông điệp:** Run bổ sung tách cách gọi API khỏi phần search để giải thích latency reference.

**Trên slide:** Nhãn **“Run bổ sung supp-01 — máy khác reference”**.

- Giữ cấu hình đã khóa và cùng 256 evaluation query; recall các cấu hình chạy lại khớp reference, trường hợp hụt ngưỡng vẫn được giữ.
- `wrapper`: cách gọi như M3; `clean`: đặt thread limit một lần ngoài timer; `core`: chỉ lời gọi Faiss.
- HNSW 1M, p50 (ms): wrapper **5,94** → clean **0,33**; core **0,20**.
- HNSW/IVF 10K: phần thời gian batch ngoài Faiss khoảng **65% / 71%**.

**Hình dự kiến:** Ba cột p50 HNSW trong cùng run, cùng đơn vị ms. Tỷ lệ batch nằm trong chú thích riêng, không dùng để phân rã p50.

**Lời dẫn:**

> Để hiểu latency, nhóm chạy bổ sung trên một máy khác, giữ cấu hình và query
> của reference. Nhóm đo ba chế độ: wrapper như M3; clean đặt giới hạn luồng
> một lần ngoài timer; và core chỉ gọi Faiss. Với HNSW 1M trong run bổ sung,
> p50 wrapper là 5,94 mili giây, clean là 0,33, còn core là 0,20.
> Chênh lệch cho thấy overhead của cách gọi wrapper ảnh hưởng lớn đến latency.
> Clean vẫn gồm adapter và rerank, chưa phải chi phí Faiss thuần. Ở 10K,
> phần thời gian batch ngoài Faiss của HNSW và IVF khoảng 65 và 71 phần trăm.
> Nhóm không lấy các số này so trực tiếp với latency tuyệt đối của máy reference,
> cũng không dùng tỷ lệ batch để giải thích chính xác từng thành phần của p50.

**Chuyển ý:** “Sau phạm vi timer, nhóm kiểm tra thêm lựa chọn baseline.”

**Nguồn:** Mục 7 mở đầu, 7.3; [bảng latency bổ sung](latex/generated/extra_supp_latency.tex). Chi tiết môi trường và số cấu hình ở A4.

### Slide 11 — Đổi baseline, mức tăng tốc còn bao nhiêu?

**Thông điệp:** HNSW vẫn nhanh hơn vét cạn trong run bổ sung, nhưng mức tăng tốc phụ thuộc baseline.

**Trên slide:** **supp-01, 1M, chế độ clean, target 0,95; tỷ lệ trong cùng run**.

| Phương pháp | Recall@10 | QPS | So với Faiss Flat |
| --- | ---: | ---: | ---: |
| Exact NumPy | 1,00000 | 51,21 | 0,26× |
| Faiss Flat | 1,00000 | 195,73 | 1,00× |
| HNSW | 0,96328 | 3.926,24 | 20,06× |
| IVF-Flat | 0,99453 | 317,48 | 1,62× |

Ghi chú: Faiss Flat float32, một luồng, rerank float64 32 candidate.
127,33× ở slide 6 là **reference / Exact NumPy**; 20,06× ở đây là **supp-01 / Faiss Flat**.
Không xem chênh lệch giữa hai tỷ lệ là một phép ablation chỉ thay baseline.

**Hình dự kiến:** Bảng bốn dòng hoặc cột speedup, baseline ghi ngay trên trục. Không ghép QPS reference vào bảng này.

**Lời dẫn:**

> Exact reference dùng NumPy float64, còn HNSW và IVF dùng Faiss float32.
> Nhóm thêm Faiss IndexFlatL2 để đối chiếu với vét cạn cùng thư viện và kiểu
> dữ liệu. Trong run bổ sung ở 1M, Faiss Flat đạt khoảng 196 QPS;
> HNSW khoảng 3.926 QPS, nhanh hơn 20,06 lần, còn IVF nhanh hơn 1,62 lần.
> Như vậy HNSW vẫn có lợi thế trong thiết lập này. Con số 127 lần trước đó
> dùng baseline NumPy trên máy reference; con số 20 lần dùng Faiss Flat trên
> máy bổ sung và chế độ clean. Nhóm không so chéo hai run để quy toàn bộ
> chênh lệch cho baseline. Đối chiếu trong từng run giúp nhóm diễn giải mức
> tăng tốc rõ hơn, thay vì xem đó là một đặc tính cố định của thuật toán.

**Chuyển ý:** “Nhóm minh họa tiếp cách truy nguyên các kết quả reference đã trình bày.”

**Nguồn:** Mục 7.4; [bảng speedup bổ sung](latex/generated/extra_supp_speedup.tex).

### Slide 12 — Demo kết quả đã lưu và hậu kiểm

**Thông điệp:** Có thể đối chiếu query, neighbor và recall từ raw results; đây là replay, không đo live.

**Trên slide trước khi chuyển terminal:**

- Nhãn lớn: “Replay kết quả benchmark đã lưu”.
- Cùng query ID → top-10 từng phương pháp → tính lại recall.
- Checksum và query alignment; số QPS hiển thị là số đã ghi nhận.

**Thao tác và lời dẫn, tổng 60 giây:**

| Thời gian trong demo | Thao tác | Lời dẫn |
| --- | --- | --- |
| 0–10 giây | Hiện nhãn replay | “Nhóm đọc lại kết quả reference; đây không phải lần tìm kiếm hoặc đo tốc độ mới.” |
| 10–35 giây | Chạy lệnh 1M; chỉ query ID, top-10 và recall | “Bốn phương pháp dùng cùng query ID. Lệnh đối chiếu checksum, alignment và tính lại recall trên mẫu kết quả đã lưu.” |
| 35–50 giây | Chỉ recorded QPS | “QPS này thuộc run reference, tương ứng bảng kết quả đầu tiên, không phải run bổ sung hay thời gian chạy demo.” |
| 50–60 giây | Quay lại slide | “Nhóm lưu raw predictions và metadata để truy nguyên; hậu kiểm đầy đủ với dữ liệu và ground truth là bước riêng.” |

Lệnh chạy từ repository root:

```powershell
.\.venv\Scripts\python.exe -m experiments.demo_results --size 1000000
```

Chuẩn bị trước: environment, reference NPZ và terminal chữ lớn; chạy thử trước khi quay.
Nếu thao tác vượt ngân sách 60 giây, dùng ảnh output từ lần chạy thật và ghi rõ là
output lưu sẵn. Không chạy benchmark hoặc tải dữ liệu trong demo. Lệnh 10K để ở dự phòng.

**Chuyển ý:** “Cuối cùng, nhóm nêu những giới hạn cần giữ khi diễn giải các kết quả này.”

**Nguồn:** Mục 8.2; [hướng dẫn demo](../../docs/M4_REPORT_DEMO.md); `experiments/demo_results.py`.

### Slide 13 — Kết quả này có giới hạn gì?

**Thông điệp:** Bằng chứng đủ cho nhận xét trong thiết lập đã đo, chưa đủ cho kết luận tổng quát.

**Trên slide:** Bốn ý ngắn.

- Một dataset, 128 chiều, workload tĩnh; mỗi run trên một máy CPU, run bổ sung dùng máy khác.
- Evaluation lấy mẫu 256/9.000 query; tuning timing một lượt, build một lần.
- Đã đo wrapper/clean/core và thêm Faiss Flat; chưa profiling riêng LSH, nhiều seed hay tải đồng thời.
- HNSW 500K, lựa chọn ngưỡng 0,90: evaluation 0,89961 → ghi “không đạt”.

Ghi chú người nói: Mục 7.6 có CV = std/median của ba lượt batch; đây không phải khoảng tin cậy qua nhiều seed. Chi tiết ở A4. Evaluation 10K từng được xem trong smoke M2; không gọi là
tập hoàn toàn chưa từng quan sát. Cấu hình 0,95 của HNSW 500K đạt 0,96758 và là
lựa chọn khác đã khóa trước; không dùng nó để thay lựa chọn 0,90 sau evaluation.

**Lời dẫn:**

> Các nhận xét của nhóm giới hạn trong một dataset, một số chiều và một
> máy CPU trong mỗi run; run bổ sung dùng máy khác. Mẫu evaluation có 256 query; tuning timing và build chưa được lặp
> ở mức đầy đủ để loại bỏ nhiễu, và evaluation 10K từng được dùng ở bước smoke.
> Các implementation cũng khác nhau giữa NumPy, Python và Faiss. Một trường
> hợp cụ thể là HNSW 500K: cấu hình chọn cho ngưỡng 0,90 đạt trên tuning nhưng
> chỉ đạt 0,89961 ở evaluation. Nhóm giữ nguyên lựa chọn và ghi nhận không
> đạt, thay vì chọn lại từ kết quả cuối. Vì những giới hạn đó, nhóm chưa khẳng
> định khớp số đo của các bài báo gốc hoặc phương pháp nào tốt nhất cho mọi workload.

**Chuyển ý:** “Trong phạm vi này, bài tái lập giúp nhóm rút ra ba nhận xét chính.”

**Nguồn:** Mục 3, 7.6, 8.1; target comparisons, HNSW/500K/0,90.

### Slide 14 — Điều nhóm rút ra từ bài tái lập

**Thông điệp:** Chọn phương pháp dựa trên chất lượng, chế độ query và chi phí vòng đời index.

**Trên slide:**

1. Exact là mốc kiểm tra và vẫn cạnh tranh ở tập nhỏ.
2. HNSW/IVF có lợi thế khác nhau về throughput và build trong run này.
3. LSH nhắc nhóm kiểm tra cả candidate/chi phí thực thi, không chỉ recall.

Dòng cuối: “Kết luận trong thiết lập của nhóm; cần đối chiếu thêm khi thay workload.”

**Hình dự kiến:** Ba kết luận ngắn; footer dẫn tới source/report trong gói nộp,
chưa đặt QR hoặc URL repository khi chưa có địa chỉ công khai được xác nhận.

**Lời dẫn:**

> Qua thực nghiệm, nhóm thấy lựa chọn ANN cần gắn với recall, chi phí build
> và cách triển khai. HNSW vẫn có lợi thế ở 1M khi đối chiếu với Faiss Flat,
> nhưng mức tăng tốc nhỏ hơn so với baseline NumPy. IVF build nhanh hơn,
> còn LSH đạt recall cao nhưng candidate lớn. Phép đo bổ sung cũng giúp nhóm
> nhận ra overhead của wrapper trong latency. Đây là các quan sát trong thiết
> lập của nhóm. Nhóm xin cảm ơn thầy và các bạn.

**Nguồn:** Mục 6, 7.3–7.6 và 8.3 của report.

## 4. Slide dự phòng — ngoài 14 phút

### A1 — Grid tuning và scaling (Mục 7.1–7.2)

Hình: `latex/generated/extra_recall_qps_curves.tex` và `extra_scaling_fit.tex`.
IVF 1M tăng nprobe 4 → 128: recall 0,705 → 1,000; QPS khoảng 2.559 → 100.
Exact có hệ số scaling ms/query khoảng 0,90; LSH khoảng 0,79. HNSW có hệ số âm
và IVF có độ khớp thấp; nhóm không đọc các giá trị này thành độ phức tạp tiệm cận.

**Lời đáp:** “Nhóm dùng hồi quy để mô tả các điểm đã đo. Với bốn mức N, cấu hình
thay đổi và overhead đáng kể, nhóm chưa đủ cơ sở suy ra quy luật tổng quát.”

### A2 — Bộ nhớ và hoàn vốn build (Mục 6.3, 7.5)

HNSW khoảng 1.176 byte/vector theo bundle; ngoại suy 100M khoảng 110 GiB,
1B khoảng 1,1 TiB. Mốc cỡ 14 triệu vector trên máy 15,8 GiB chỉ là ước lượng
theo bundle, chưa trừ RAM cho hệ điều hành và workspace, không phải sức chứa đã kiểm tra.
Hoàn vốn batch 1M: HNSW khoảng 8.000 query, IVF khoảng 538 query so với Exact.

**Lời đáp:** “Nhóm suy các mốc này từ số đo và mô hình đơn giản, chưa chạy workload
mới để xác nhận. Các ước tính chưa tính load, I/O, cập nhật hoặc query đồng thời.”

### A3 — Ground truth, cấu hình và nguồn (Mục 1–2, 8.2)

Giữ bảng tham số ở `latex/generated/parameters_table.tex`; ground truth từng subset,
tie-breaking theo original ID và trường hợp HNSW 500K/0,90 hụt ngưỡng.
Tài liệu: Datar và cộng sự (2004); Malkov và Yashunin; Faiss; ANN-Benchmarks,
theo bibliography trong [report](latex/main.tex). Đây là nguồn lý thuyết; số đo
của nhóm lấy từ manifest/selection/raw predictions.

**Lời đáp:** “Nhóm tính lại khoảng cách và recall từ kết quả đã lưu. Đây là hậu
kiểm nội bộ; chạy lại toàn bộ và tái lập bởi nhóm khác là các bước khác.”

### A4 — Hai môi trường và độ ổn định (Mục 2, 7 mở đầu, 7.6)

Reference: Python 3.10.11, RAM 15,83 GiB. Supp-01: Intel i7-11850H,
Python 3.11.9, RAM 31,5 GiB; NumPy/Faiss cùng phiên bản. Report ghi recall khớp
reference ở 26 cấu hình chạy lại; số này khác 22 cấu hình evaluation trong audit M3.
Baseline Faiss Flat được thêm riêng, không gọi là thuật toán thứ năm của proposal.

CV trong report là std/median của ba lượt batch: HNSW median khoảng 7%; Exact
median 22%, max 48% ở 100K. IVF tuning 10K: nprobe 4 đạt 1.308 QPS, thấp hơn
nprobe 16 đạt 2.522 QPS; một lượt tuning có thể bị nhiễu. Không dùng CV này như
khoảng tin cậy hoặc bằng chứng kiểm định ý nghĩa thống kê.

**Lời đáp:** “Nhóm đã lặp evaluation và giữ nguyên cấu hình chọn trước đó.
Tuning một lượt vẫn là giới hạn; nhóm chưa đo nhiều seed hoặc loại bỏ mọi nhiễu nền.”

## 5. Quy ước khi chuyển kịch bản thành slide

- Một thông điệp mỗi slide; lời dẫn nằm trong speaker notes. Bảng dài và chi tiết
  môi trường để ở dự phòng; không đưa cả trang report lên một slide.
- Mỗi hình/bảng ghi rõ run, N, split, ngưỡng recall, chế độ đo và đơn vị.
  Reference dùng slide 6–9; supp-01 dùng slide 10–11. Không nối số hai run thành
  đường scaling hoặc chia QPS khác run để tính speedup.
- Giữ màu Exact đen, LSH cam, HNSW xanh dương, IVF teal; Faiss Flat dùng xám với
  marker riêng. Tên baseline phải xuất hiện ngay cạnh speedup.
- Ngoại suy bộ nhớ và hoàn vốn ghi “ước tính, chưa đo”; clean vẫn có adapter/rerank;
  core chỉ đo lời gọi Faiss. Batch amortized time không phải single-query latency.
- Lời dẫn xưng “nhóm”, gọi “thực nghiệm”; kết luận gắn với cấu hình đã khảo sát.
  Nguồn trích dẫn ở chân slide và A3. Đường dẫn trong tài liệu tính từ repo hoặc
  dùng liên kết tương đối, không đưa đường dẫn máy cá nhân lên slide.

## 6. Những điểm nhóm cần thống nhất trước khi làm slide

1. Chốt mạch 14 slide; giữ hai slide riêng cho timer và baseline vì đây là phần
   bổ sung trực tiếp làm rõ cách diễn giải kết quả.
2. Thống nhất phân vai Linh 1–7, Thủy 8–14; tập để điều chỉnh thời lượng thực tế.
3. Chọn demo 60 giây bằng terminal hoặc output đã lưu từ lần chạy thật.
4. Nếu vượt 15 phút sau tập, chuyển phần ngoại suy slide 8 và ví dụ tuning slide 7
   sang A2/A1; giữ nhãn baseline, run và các giới hạn chính.

Kịch bản đã được duyệt và chuyển thành nguồn Beamer 14 slide. Bốn phần dự phòng
vẫn lưu tại đây, chưa thêm vào deck. Nhóm chưa biên dịch, kiểm tra bố cục PDF hoặc
quay video; các bước hoàn thiện đó tiếp tục theo dõi trong TODO.
