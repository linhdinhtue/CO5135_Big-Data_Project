# Seminar — Outline slide, lời dẫn và chuẩn bị hỏi đáp

Ngày soạn: 04/12/2026. **Trạng thái: bản nháp v1, nhóm chưa chốt nội dung.**
Slide tương ứng: [`slides/seminar_slides.tex`](slides/seminar_slides.tex) → `slides/seminar_slides.pdf`.
Tài liệu viết: [`latex/main.tex`](latex/main.tex) → `latex/seminar_document.pdf`.
Nguồn: [`../../docs/seminar/reading-matrix.md`](../../docs/seminar/reading-matrix.md) (ID `[R..]`).

## 0. Định vị

**Tên:** *Approximate Nearest Neighbor Search at Scale — Hashing, Partitioning,
Quantization, Graphs và khi dữ liệu vượt quá RAM.*

**Câu hỏi dẫn dắt:** Ngoài kia có những họ phương pháp nào để tìm vector tương
tự trên dữ liệu lớn, mỗi họ đánh đổi gì, và chọn chúng theo điều kiện nào?

**Khác mini-project thế nào:**

| Seminar (video này) | Mini-project (video kia) |
| --- | --- |
| Toàn cảnh lĩnh vực: 5 họ phương pháp + triển khai RAM/SSD/GPU/phân tán | Tái lập 4 phương pháp trên SIFT1M, 1 CPU |
| Nói theo tài liệu, có trích dẫn | Nói theo số đo của nhóm |
| PQ, OPQ, ScaNN, NSG, DiskANN, Milvus, Spark LSH, vector DB | Exact, LSH, HNSW-Flat, IVF-Flat |
| Tối đa **1 slide** số đo nhóm, gắn nhãn | Toàn bộ là số đo nhóm + demo |

**Giọng trình bày:** đây là bài tổng quan tài liệu ⇒ nói khẳng định và dẫn nguồn.
Chỉ dùng các cụm "trong thiết lập của nhóm…" ở slide 11 (số liệu mini-project).

## 1. Outline và thời lượng (≈ 13 phút 30 giây)

| # | Tiêu đề | Thông điệp | Thời lượng | Mốc | Người nói |
| --- | --- | --- | --- | --- | --- |
| 1 | ANN Search at Scale | Đề tài và câu hỏi dẫn dắt | 0:40 | 00:00–00:40 | Thủy |
| 2 | Bài toán: tìm k vector gần nhất | Exact vs approximate; Recall@k | 1:00 | 00:40–01:40 | Thủy |
| 3 | Vì sao khó khi dữ liệu lớn? | Chi phí N·d, curse of dimensionality, bức tường bộ nhớ | 1:15 | 01:40–02:55 | Thủy |
| 4 | Bản đồ các hướng giải | 5 họ × trục nén × trục triển khai | 1:00 | 02:55–03:55 | Thủy |
| 5 | Hashing: từ bài giảng tới thực tế | LSH có bảo đảm, dễ phân tán, nhưng candidate lớn | 0:50 | 03:55–04:45 | Thủy |
| 6 | Phân vùng: Inverted File (IVF) | Chỉ dò nprobe vùng gần nhất | 1:00 | 04:45–05:45 | Thủy |
| 7 | Nén vector: Product Quantization | 512 B → 8–64 B; ADC bảng tra; IVF-PQ | 1:30 | 05:45–07:15 | Thủy |
| 8 | Đồ thị lân cận: HNSW và hậu duệ | Greedy search trên đồ thị; recall–QPS tốt nhưng tốn RAM, build lâu | 1:20 | 07:15–08:35 | Linh |
| 9 | Khi dữ liệu vượt quá RAM | SSD (DiskANN), GPU (Faiss), phân tán (sharding, Spark, R2) | 1:30 | 08:35–10:05 | Linh |
| 10 | Hệ sinh thái: thư viện và vector DB | Faiss/hnswlib/ScaNN vs Milvus/pgvector/Elasticsearch | 0:45 | 10:05–10:50 | Linh |
| 11 | Đọc benchmark thế nào? | Pareto recall–QPS; ví dụ nhỏ từ mini-project | 1:10 | 10:50–12:00 | Linh |
| 12 | Chọn phương pháp nào? | Decision guide theo N, RAM, recall, cập nhật | 1:00 | 12:00–13:00 | Linh |
| 13 | Vấn đề còn mở | Filter, cập nhật/xóa, embedding nhiều chiều, lý thuyết | 0:40 | 13:00–13:40 | Linh |
| 14 | Kết luận | Ba ý mang về + tài liệu | 0:30 | 13:40–14:10 | Linh |

Phân vai đảo so với mini-project (ở mini-project Linh nói phần đầu) để mỗi người
được mở và kết một video. Nhóm sẽ chốt phân vai sau khi tập thử.

**Thứ tự cắt khi lố giờ:** bỏ slide 13 → gộp 10 vào 9 → rút slide 5 còn 30 giây.
Nhóm giữ slide 7 và 9 để trình bày góc nhìn Big Data.

## 2. Nội dung từng slide và lời dẫn

### Slide 1 — ANN Search at Scale

**Trên slide:** tên đề tài; câu hỏi dẫn dắt; tên + MSSV; CO5135, HCMUT, 12/2026.

> Chào thầy và các bạn, nhóm là Thu Thủy và Tuệ Linh. Seminar này thuộc
> chủ đề tìm các đối tượng tương tự trong dữ liệu nhiều chiều và quy mô lớn.
> Thay vì đi sâu vào một thực nghiệm, nhóm trả lời một câu hỏi tổng quan:
> hiện nay có những hướng giải nào cho bài toán này, mỗi hướng đánh đổi điều gì,
> và khi nào nên chọn hướng nào.

### Slide 2 — Bài toán: tìm k vector gần nhất

**Trên slide:** ví dụ (tìm ảnh giống, gợi ý sản phẩm, RAG lấy đoạn văn bản theo
embedding); định nghĩa k-NN với L2 / inner product; ANN trả "gần đúng"; Recall@k
= |kết quả ∩ đáp án đúng| / k; hình query + top-k.

> Hầu hết dữ liệu hiện đại — ảnh, văn bản, âm thanh — đều được biến thành vector
> embedding. Khi đó, tìm đối tượng tương tự chính là tìm k vector gần query nhất
> theo một độ đo như khoảng cách Euclid hay tích vô hướng. Tìm chính xác thì phải
> so với mọi vector. Approximate nearest neighbor, gọi tắt là ANN, chấp nhận bỏ
> sót một phần để nhanh hơn rất nhiều. Chất lượng được đo bằng Recall@k: trong k
> kết quả trả về, có bao nhiêu nằm trong k láng giềng thật. Recall 0,95 nghĩa là
> trung bình 9,5 trên 10 kết quả là đúng.

### Slide 3 — Vì sao khó khi dữ liệu lớn?

**Trên slide (3 ô):**
1. **Tính toán:** brute force O(N·d) mỗi query; 1 tỷ × 128 chiều ≈ 1,28·10¹¹ phép nhân-cộng/query.
2. **Số chiều:** khoảng cách co cụm khi d tăng [R6]; cây KD suy biến về quét tuần tự [R7].
3. **Bộ nhớ:** 1 tỷ × 128 × 4 B = 512 GB float32; embedding 768 chiều: 100 triệu đoạn ≈ 307 GB.

> Có ba lý do khiến bài toán khó khi dữ liệu lớn. Thứ nhất, quét toàn bộ tốn
> chi phí tỷ lệ với số vector nhân số chiều cho mỗi query. Thứ hai là "lời nguyền
> số chiều": Beyer và cộng sự chỉ ra rằng khi số chiều tăng, dưới những điều kiện
> khá rộng, khoảng cách gần nhất và xa nhất trở nên gần bằng nhau, nên các cấu trúc
> cây chia không gian vốn tốt ở 2–3 chiều gần như phải duyệt hết. Thứ ba là bộ
> nhớ: một tỷ vector 128 chiều dạng float đã chiếm khoảng 512 GB, vượt RAM của
> một máy thông thường. Vì vậy các hướng giải không chỉ khác nhau ở thuật toán,
> mà còn ở cách giảm bộ nhớ và cách đặt dữ liệu lên SSD, GPU hay nhiều máy.

### Slide 4 — Bản đồ các hướng giải

**Trên slide:** sơ đồ 5 ô họ phương pháp (Cây · Hashing · Phân vùng · Lượng tử hóa ·
Đồ thị) + thanh ngang "Nén" (PQ kết hợp được với IVF, đồ thị) + thanh "Triển khai"
(RAM · SSD · GPU · Phân tán). Nguồn [R18], [R15].

> Nhóm chia các phương pháp thành năm họ. Cây chia đệ quy không gian; hashing
> đưa điểm gần nhau vào cùng bucket; phân vùng gom dữ liệu thành cụm rồi chỉ tìm
> vài cụm; lượng tử hóa nén vector thành mã ngắn; đồ thị nối mỗi điểm với láng
> giềng rồi đi theo cạnh. Các họ này không loại trừ nhau: ví dụ IVF thường đi cùng
> product quantization, DiskANN kết hợp đồ thị với mã nén. Trục thứ hai là nơi
> chạy: trong RAM, trên SSD, trên GPU hay phân tán nhiều máy. Phần còn lại sẽ đi
> lần lượt qua các ô của bản đồ này.

### Slide 5 — Hashing: từ bài giảng tới thực tế

**Trên slide:** LSH family: Pr[h(p)=h(q)] cao khi p, q gần [R3]; L2: p-stable
h(v)=⌊(a·v+b)/w⌋ [R4]; L bảng × K hash; multi-probe giảm số bảng [R5]; Spark MLlib
có BucketedRandomProjectionLSH, MinHashLSH [R23]. Hạn chế: dữ liệu dense thực tế
cần nhiều bảng/candidate lớn.

> LSH đã có trong bài giảng nên nhóm chỉ nhắc ý chính: dùng hàm băm sao cho
> điểm gần nhau dễ rơi vào cùng bucket hơn điểm xa nhau. Với khoảng cách Euclid,
> Datar và cộng sự dùng phép chiếu ngẫu nhiên Gaussian rồi chia đoạn độ rộng w.
> Ưu điểm lớn của LSH là có bảo đảm lý thuyết, không cần huấn luyện và dễ phân
> tán — Spark MLlib có sẵn LSH để join tương tự trên cluster. Nhược điểm là để đạt
> recall cao trên dữ liệu dense, thường cần nhiều bảng hoặc tập candidate lớn;
> multi-probe LSH giảm số bảng bằng cách dò thêm các bucket lân cận.

### Slide 6 — Phân vùng: Inverted File (IVF)

**Trên slide:** hình Voronoi: k-means chia thành nlist vùng; query dò nprobe vùng
gần nhất; chi phí ≈ nlist·d + nprobe·(N/nlist)·d; nprobe ↑ ⇒ recall ↑, tốc độ ↓.
Nguồn [R8], [R24].

> Inverted file mượn ý tưởng từ chỉ mục văn bản. Trước tiên, k-means chia dữ liệu
> thành nlist cụm, mỗi cụm có một danh sách vector. Khi truy vấn, ta tìm vài tâm
> cụm gần query nhất rồi chỉ quét các danh sách đó. Tham số nprobe điều khiển trực
> tiếp đánh đổi: dò nhiều cụm thì recall cao hơn nhưng chậm hơn. Điểm yếu là láng
> giềng thật có thể nằm ngay bên kia biên cụm. Bù lại, IVF build nhanh, mỗi cụm dễ
> đặt trên máy khác, và đặc biệt dễ kết hợp với nén — phần tiếp theo.

### Slide 7 — Nén vector: Product Quantization

**Trên slide:** hình vector 128-d chia m sub-vector → mỗi phần thay bằng ID tâm (8 bit)
→ mã m byte. Bảng: float32 512 B; PQ m=64: 64 B (8×); m=16: 16 B (32×); m=8: 8 B (64×).
1 tỷ vector × 16 B = 16 GB. ADC: tính trước bảng m×256 khoảng cách, mỗi vector chỉ
m phép tra. IVF-PQ (IVFADC) [R8]; OPQ xoay trước khi chia [R10]; ScaNN tối ưu cho
inner product [R12].

> Product quantization là chìa khóa để đưa tỷ vector vào RAM. Ta chia vector 128
> chiều thành m đoạn nhỏ, mỗi đoạn được học một bộ 256 tâm, và thay đoạn đó bằng
> chỉ số tâm gần nhất, tức một byte. Với m bằng 16, mỗi vector chỉ còn 16 byte
> thay vì 512 byte; một tỷ vector còn khoảng 16 GB. Khi tìm kiếm, ta tính trước
> khoảng cách từ query tới mọi tâm của từng đoạn, nên khoảng cách tới một vector
> nén chỉ là tổng m giá trị tra bảng. Jégou và cộng sự kết hợp PQ với IVF thành
> IVFADC, cũng là nguồn gốc bộ dữ liệu SIFT. Các cải tiến như OPQ học thêm phép
> xoay, còn ScaNN của Google điều chỉnh hàm mất mát cho tích vô hướng. Cái giá là
> khoảng cách xấp xỉ, nên hệ thống thường lấy dư candidate rồi xếp lại bằng vector gốc.

### Slide 8 — Đồ thị lân cận: HNSW và hậu duệ

**Trên slide:** hình 3 tầng HNSW, đường đi greedy từ tầng trên xuống [R13]; tham số
M, efConstruction, efSearch; NSG một tầng, ít cạnh [R14]; Vamana (DiskANN) [R16].
Đánh đổi: thường dẫn đầu recall–QPS trong RAM [R20]; nhưng build lâu, thêm ~2M·4 B
liên kết/vector, xóa khó.

> Họ đồ thị hiện là lựa chọn phổ biến nhất khi dữ liệu nằm vừa RAM. Mỗi điểm được
> nối với một số láng giềng; tìm kiếm bắt đầu từ một điểm vào và luôn đi tới láng
> giềng gần query hơn. HNSW của Malkov và Yashunin thêm các tầng thưa phía trên
> giống skip list để nhảy xa nhanh, rồi xuống tầng dưới để tìm mịn. M quy định số
> cạnh, efSearch quy định độ rộng tìm kiếm — tăng efSearch thì recall tăng, tốc
> độ giảm. NSG và Vamana dùng một tầng với quy tắc cắt cạnh để giảm bậc. Trên các
> benchmark trong RAM, đồ thị thường nằm ở biên tốt nhất của recall và tốc độ;
> cái giá là build lâu, tốn thêm bộ nhớ cho cạnh, và xóa điểm không đơn giản.

### Slide 9 — Khi dữ liệu vượt quá RAM

**Trên slide (3 cột):**
- **SSD — DiskANN [R16]:** đồ thị Vamana + vector đầy đủ trên SSD, mã PQ trong RAM
  để điều hướng; tỷ vector trên một máy. FreshDiskANN hỗ trợ cập nhật [R22].
- **GPU — Faiss [R17]:** IVF-PQ và brute force song song hàng nghìn luồng; k-selection trên GPU.
- **Phân tán:** chia shard → mỗi shard một index → scatter–gather, gộp top-k
  (Milvus [R19]); LSH trên Spark [R23]; R2: quantization động theo query + chỉ mục phân tán.

Chân slide: big-ann-benchmarks NeurIPS'21 có các track giới hạn RAM/SSD/phần cứng [R21].

> Khi dữ liệu vượt RAM, có ba hướng chính. Hướng thứ nhất là SSD: DiskANN giữ
> trong RAM chỉ các mã PQ ngắn để định hướng, còn đồ thị và vector đầy đủ nằm
> trên SSD, mỗi bước tìm kiếm chỉ đọc vài khối. Nhờ vậy một máy có thể phục vụ
> khoảng một tỷ vector. Hướng thứ hai là GPU: Faiss dùng hàng nghìn luồng cho IVF-PQ
> và cả brute force. Hướng thứ ba là phân tán: chia dữ liệu thành shard, mỗi
> shard có index riêng, query được gửi tới mọi shard rồi gộp top-k, như cách
> Milvus làm. Bài báo thầy giới thiệu cho chủ đề này cũng đi theo hướng kết hợp
> lượng tử hóa thích ứng theo query với chỉ mục phân tán. [Điền 1 câu tóm tắt R2
> sau khi đọc.] Cuộc thi big-ann-benchmarks tại NeurIPS 2021 cũng chia track theo
> đúng các giới hạn phần cứng này.

### Slide 10 — Hệ sinh thái: thư viện và vector DB

**Trên slide:** bảng 2 cột. Thư viện (nhúng vào ứng dụng): Faiss, hnswlib, ScaNN,
Annoy, DiskANN. Vector DB / search engine (dịch vụ, CRUD, filter, sharding): Milvus,
Qdrant, Weaviate, pgvector (IVFFlat, HNSW), Elasticsearch/OpenSearch kNN (HNSW của
Lucene) [R19], [R25].

> Trong thực tế, ít ai tự cài các thuật toán này. Có hai tầng công cụ. Thư viện
> như Faiss, hnswlib hay ScaNN cung cấp index trong tiến trình. Vector database và
> search engine như Milvus, pgvector hay Elasticsearch bọc các index đó — chủ yếu
> HNSW và IVF — thêm lưu trữ bền vững, cập nhật, lọc theo thuộc tính và sharding.
> Nghĩa là các họ phương pháp vừa nói chính là lõi của những hệ thống này.

### Slide 11 — Đọc benchmark thế nào?

**Trên slide:** trái: sơ đồ Pareto recall (x) – QPS (y log), mỗi đường là một
phương pháp quét tham số [R20]. Phải: hộp "Ví dụ từ mini-project của nhóm (SIFT1M,
1 CPU, 256 query, cấu hình chọn cho recall ≥ 0,95)" — bảng 1M (run reference):
Exact (NumPy float64) 1,00000 / 22,12 QPS; HNSW 0,96328 / 2.815,97; IVF 0,99453 / 227,38;
LSH 0,96016 / 2,25; build HNSW 360,51 s vs IVF 24,01 s. Dòng cuối (run bổ sung, báo cáo
mini-project §7.4): so với vét cạn Faiss float32, HNSW 1M nhanh hơn ≈ 20 lần, IVF-Flat
chỉ 1,1–1,6 lần. Ba quy tắc đọc.

> Khi đọc benchmark ANN, đừng so một con số tốc độ đơn lẻ. ANN-Benchmarks vẽ mỗi
> phương pháp thành một đường recall–throughput khi quét tham số, và chỉ so tại
> cùng mức recall. Cần hỏi thêm: đo batch hay từng query, phần cứng nào, chi phí
> build và bộ nhớ, và **so với baseline nào**. Mini-project của nhóm là một ví dụ
> nhỏ. Trên SIFT1M với một CPU, ở ngưỡng recall 0,95, HNSW nhanh nhất nhưng build
> lâu nhất, khoảng 360 giây so với 24 giây của IVF. Nếu so với vét cạn bằng NumPy
> float64, HNSW nhanh hơn hơn trăm lần; nhưng khi nhóm thêm vét cạn float32 của
> Faiss, con số còn khoảng 20 lần, và IVF-Flat chỉ còn nhanh hơn chưa tới hai lần.
> Nghĩa là cùng một thực nghiệm, đổi baseline thì speedup đổi cả một bậc. Kết quả
> IVF-Flat cũng cho thấy vì sao trong thực tế IVF thường đi cùng nén PQ như đã nói
> ở trên. Chi tiết nằm ở video mini-project.

### Slide 12 — Chọn phương pháp nào?

**Trên slide:** cây quyết định:
- N nhỏ (≲ vài trăm nghìn) hoặc cần chính xác tuyệt đối → brute force (BLAS/GPU).
- Vừa RAM, ưu tiên recall–tốc độ → đồ thị (HNSW).
- Ưu tiên build nhanh / dữ liệu đổi thường xuyên → IVF-Flat.
- Không vừa RAM, 1 máy → IVF-PQ (nén) hoặc DiskANN (SSD).
- Nhiều máy, cần CRUD/filter → vector DB có sharding.
- Cần join tương tự theo batch trên cluster sẵn có → LSH trên Spark.
Chân slide: "Gợi ý tổng hợp từ [R18], [R24], [R20]; cần kiểm tra lại trên dữ liệu và workload cụ thể."

> Gộp lại, nhóm đề xuất chọn theo bốn câu hỏi. Dữ liệu có nhỏ không? Nếu nhỏ,
> quét toàn bộ bằng BLAS hoặc GPU thường đã đủ và chính xác tuyệt đối. Có vừa RAM
> không? Nếu vừa và cần tốc độ cao ở recall cao, đồ thị như HNSW là lựa chọn mặc
> định; nếu cần build nhanh hoặc dữ liệu thay đổi thường xuyên, IVF đơn giản hơn.
> Nếu không vừa RAM, nén bằng IVF-PQ hoặc đưa xuống SSD như DiskANN. Còn khi cần
> nhiều máy, cập nhật và lọc theo thuộc tính, một vector database với sharding là
> lựa chọn thực tế. Đây là gợi ý tổng hợp; cấu hình cuối cùng vẫn phải đo trên dữ
> liệu thật.

### Slide 13 — Vấn đề còn mở

**Trên slide:** filtered ANN (query + điều kiện thuộc tính); cập nhật/xóa liên tục
trên đồ thị [R22]; embedding 768–1536 chiều cho RAG, inner product; khoảng cách
giữa bảo đảm lý thuyết (LSH) và hiệu năng thực tế (đồ thị); đánh giá công bằng
(phần cứng, batch vs latency) [R21].

> Lĩnh vực vẫn còn nhiều câu hỏi mở. Tìm kiếm có điều kiện lọc, ví dụ "ảnh giống
> nhưng chỉ trong danh mục giày", làm đồ thị dễ đứt đường đi. Cập nhật và xóa liên
> tục khó với chỉ mục đồ thị. Embedding cho RAG ngày càng nhiều chiều. Và có một
> khoảng cách thú vị: LSH có bảo đảm lý thuyết, còn đồ thị chạy tốt trên thực tế
> nhưng bảo đảm lý thuyết yếu hơn.

### Slide 14 — Kết luận

**Trên slide:** 3 ý:
1. ANN đánh đổi chính xác lấy tốc độ; đánh giá bằng đường recall–QPS cùng build và bộ nhớ.
2. Không có phương pháp tốt nhất: hash (lý thuyết, phân tán), IVF (build nhanh, kết hợp nén), PQ (bộ nhớ), đồ thị (recall–tốc độ trong RAM).
3. Ở quy mô Big Data, bộ nhớ quyết định: nén, SSD, GPU, sharding.
Danh mục tài liệu: xem tài liệu đi kèm.

> Tóm lại, ANN là đánh đổi giữa chính xác và tốc độ, và phải được đánh giá cùng
> chi phí build và bộ nhớ. Không có phương pháp tốt nhất cho mọi trường hợp: mỗi
> họ mạnh ở một trục. Và khi dữ liệu thật sự lớn, câu hỏi chính chuyển từ "thuật
> toán nào nhanh nhất" sang "làm sao đặt dữ liệu vừa bộ nhớ" — bằng nén, SSD, GPU
> hay nhiều máy. Cảm ơn thầy và các bạn đã lắng nghe.

## 3. Chuẩn bị hỏi đáp

| Câu hỏi | Ý trả lời |
| --- | --- |
| Vì sao không dùng KD-tree? | Khi d cao, khoảng cách co cụm [R6], cây phải backtrack gần hết, suy biến về quét tuần tự [R7]. |
| Vì sao metric quan trọng? | LSH family, PQ loss, ScaNN đều gắn với metric; L2 ≠ inner product ≠ cosine (cosine = IP trên vector chuẩn hóa). |
| Recall@k là gì, sao không dùng accuracy? | Tỉ lệ k kết quả trả về nằm trong k láng giềng thật; ANN không có nhãn lớp. |
| HNSW vs IVF khác gì? | HNSW: đồ thị, recall–tốc độ tốt, build lâu, tốn RAM. IVF: phân cụm, build nhanh, dễ nén/shard, cần nprobe đủ lớn. |
| Khi nào ANN không đáng? | N nhỏ, query ít so với chi phí build, dữ liệu đổi liên tục, cần chính xác tuyệt đối. Mini-project: ở 10K, vét cạn nhanh hơn HNSW/IVF tại recall 0,95; so với Faiss Flat, IVF-Flat 1M chỉ nhanh 1,1–1,6 lần. |
| Speedup 127× của mini-project có thật không? | Đó là so với Exact NumPy float64 (run reference). So với vét cạn Faiss float32 (run bổ sung) là ≈ 20×. Seminar nói rõ cả hai và nhấn mạnh việc chọn baseline. |
| PQ mất chính xác thì sao? | Lấy dư candidate rồi rerank bằng vector gốc (trong RAM/SSD). |
| Phân tán có làm chậm không? | Thêm chi phí mạng và độ trễ đuôi; mỗi query đi tới mọi shard, nên cần replica và gộp top-k hiệu quả. |
| LSH còn dùng không? | Có: dữ liệu set/văn bản (MinHash, dedup), join tương tự batch trên Spark, khi cần bảo đảm lý thuyết. |

## 4. Quy ước làm slide

- Mỗi slide một thông điệp; lời dẫn ở speaker notes, không dán đoạn văn lên slide.
- Sơ đồ tự vẽ (TikZ); hình phỏng theo paper phải ghi "phỏng theo [R..]".
- Màu thống nhất với mini-project: Exact đen, LSH cam, HNSW xanh dương, IVF teal; PQ tím.
- Chân slide kỹ thuật có `[R..]`. Số trong paper đánh dấu ⚠ ở reading matrix: chỉ đưa lên sau khi đã đọc.
