# Reading matrix — Seminar ANN Search at Scale

Nhóm lập bảng đọc để theo dõi nguồn, phần đã đối chiếu và luận điểm dự kiến sử dụng trong seminar. Việc có một nguồn trong danh sách không đồng nghĩa nhóm đã đọc hoặc xác minh toàn bộ nội dung.

Ngày lập: 04/12/2026. Dùng cho seminar CO5135 (topic 13: *Finding similar
high-dimensional Items for big data sets*).

> **Trạng thái nguồn.** Các dòng dưới đây là thông tin thư mục và luận điểm
> *dự kiến* trích dẫn, soạn từ kiến thức chung về lĩnh vực. Cột **Đã đọc** để
> trống cho tới khi một thành viên mở bản chính thức, xác nhận tác giả/năm/venue
> và tìm đúng đoạn hỗ trợ luận điểm. Chưa đánh dấu thì **chưa được trích như
> đã kiểm chứng**. Các con số đánh dấu ⚠ phải lấy đúng từ paper trước khi lên slide.

Phân công đọc: **A** = phần vấn đề / hashing / IVF / quantization (slide 1–7);
**B** = graph / vượt RAM / hệ sinh thái / benchmark (slide 8–14).

## 1. Bảng nguồn

| ID | Nguồn (tác giả, năm, tiêu đề, venue) | Link chính thức | Họ / vai trò | Luận điểm dùng trong seminar | Slide | Người đọc | Đã đọc |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Leskovec, Rajaraman, Ullman. *Mining of Massive Datasets*, ch. 3 "Finding Similar Items" | http://infolab.stanford.edu/~ullman/mmds/ch3a.pdf | Lecture / LSH | Nền tảng bài giảng: shingling, MinHash, banding, LSH families; seminar chỉ nhắc lại như cầu nối | 5 | A | [ ] |
| R2 | (Tác giả: điền sau khi đọc). *High-dimensional similarity searches using query driven dynamic quantization and distributed indexing* | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7453591/ | Distributed / quantization | Nguồn thầy dẫn cho topic 13: ví dụ hướng phân tán + quantization thích ứng theo query. Cần tóm tắt đúng cơ chế, quy mô dữ liệu, hệ thống dùng | 9 | B | [ ] |
| R3 | Indyk, Motwani (1998). *Approximate nearest neighbors: towards removing the curse of dimensionality*. STOC | DOI 10.1145/276698.276876 | Hashing / lý thuyết | Định nghĩa (c,r)-ANN và LSH family; truy vấn dưới tuyến tính có bảo đảm xác suất | 5 | A | [ ] |
| R4 | Datar, Immorlica, Indyk, Mirrokni (2004). *Locality-sensitive hashing scheme based on p-stable distributions*. SoCG | DOI 10.1145/997817.997857 | Hashing (L2) | h(v)=⌊(a·v+b)/w⌋ với a Gaussian cho L2; cũng là LSH dùng trong mini-project | 5 | A | [ ] |
| R5 | Lv, Josephson, Wang, Charikar, Li (2007). *Multi-probe LSH: efficient indexing for high-dimensional similarity search*. VLDB | (VLDB 2007 proceedings) | Hashing | Dò thêm bucket lân cận để giảm số bảng L ⇒ giảm bộ nhớ; giải thích vì sao single-probe tốn bộ nhớ | 5 | A | [ ] |
| R6 | Beyer, Goldstein, Ramakrishnan, Shaft (1999). *When is "nearest neighbor" meaningful?* ICDT | DOI 10.1007/3-540-49257-7_15 | Động lực | Khi d tăng, dưới các điều kiện rộng, tỉ lệ (Dmax−Dmin)/Dmin → 0: khoảng cách "co cụm" | 3 | A | [ ] |
| R7 | Weber, Schek, Blott (1998). *A quantitative analysis and performance study for similarity-search methods in high-dimensional spaces*. VLDB | (VLDB 1998 proceedings) | Động lực / tree | Cấu trúc cây/phân vùng không gian suy biến về quét tuần tự khi d lớn (⚠ ngưỡng số chiều lấy từ paper) | 3 | A | [ ] |
| R8 | Jégou, Douze, Schmid (2011). *Product quantization for nearest neighbor search*. IEEE TPAMI 33(1) | DOI 10.1109/TPAMI.2010.57 | Quantization / IVF | PQ: chia vector thành m sub-vector, mỗi phần mã 8 bit; ADC qua bảng tra; IVFADC = IVF + PQ residual; giới thiệu bộ SIFT1M/GIST1M | 6, 7 | A | [ ] |
| R9 | Jégou, Tavenard, Douze, Amsaleg (2011). *Searching in one billion vectors: re-rank with source coding*. ICASSP | DOI 10.1109/ICASSP.2011.5946540 | Quantization / billion-scale | Nguồn bộ SIFT1B (BIGANN); minh họa quy mô tỷ vector | 3, 7 | A | [ ] |
| R10 | Ge, He, Ke, Sun (2013). *Optimized product quantization for approximate nearest neighbor search*. CVPR | DOI 10.1109/CVPR.2013.379 | Quantization | OPQ: học phép xoay trước PQ để giảm sai số lượng tử | 7 | A | [ ] |
| R11 | Babenko, Lempitsky (2012). *The inverted multi-index*. CVPR | DOI 10.1109/CVPR.2012.6248038 | Partition | Coarse quantizer dạng tích ⇒ phân vùng mịn hơn với chi phí thấp (tùy chọn, chỉ nhắc nếu đủ giờ) | 6 | A | [ ] |
| R12 | Guo, Sun, Lindgren, Geng, Simcha, Chern, Kumar (2020). *Accelerating large-scale inference with anisotropic vector quantization*. ICML | arXiv:1908.10396 | Quantization (ScaNN) | Loss lượng tử bất đẳng hướng cho inner-product search; thư viện ScaNN | 7, 10 | A | [ ] |
| R13 | Malkov, Yashunin (2018/2020). *Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs*. IEEE TPAMI | arXiv:1603.09320 | Graph | Đồ thị nhiều tầng, tầng trên thưa; greedy search từ tầng cao xuống; tham số M, efConstruction, efSearch | 8 | B | [ ] |
| R14 | Fu, Xiang, Wang, Cai (2019). *Fast approximate nearest neighbor search with the navigating spreading-out graph*. PVLDB 12(5) | arXiv:1707.00143 | Graph | NSG: đồ thị một tầng có điểm điều hướng, cắt cạnh theo quy tắc MRNG; bậc thấp hơn ⇒ ít bộ nhớ | 8 | B | [ ] |
| R15 | Wang, Xu, Yue, Wang (2021). *A comprehensive survey and experimental comparison of graph-based approximate nearest neighbor search*. PVLDB 14(11) | arXiv:2101.12631 | Survey graph | Khung phân loại graph ANN và so sánh thực nghiệm; dùng làm nguồn tổng quan cho slide 8 | 8 | B | [ ] |
| R16 | Subramanya, Devvrit, Kadekodi, Krishnaswamy, Simhadri (2019). *DiskANN: Fast accurate billion-point nearest neighbor search on a single node*. NeurIPS | (NeurIPS 2019 proceedings) | Graph trên SSD | Vamana graph lưu trên SSD, vector nén PQ giữ trong RAM để điều hướng; 1 tỷ điểm trên một máy (⚠ RAM, recall, latency lấy đúng từ abstract) | 9 | B | [ ] |
| R17 | Johnson, Douze, Jégou (2019/2021). *Billion-scale similarity search with GPUs*. IEEE Transactions on Big Data | arXiv:1702.08734 | GPU | Faiss GPU: k-selection trên GPU, IVF-PQ quy mô tỷ vector | 9 | B | [ ] |
| R18 | Douze et al. (2024). *The Faiss library*. arXiv | arXiv:2401.08281 | Thư viện / survey | Tổng quan các index của Faiss và các trục đánh đổi (tốc độ, bộ nhớ, độ chính xác) | 4, 10, 12 | B | [ ] |
| R19 | Wang et al. (2021). *Milvus: A purpose-built vector data management system*. SIGMOD | DOI 10.1145/3448016.3457550 | Vector DB / phân tán | Vector DB: nhiều loại index, sharding, cập nhật dữ liệu, kết hợp điều kiện lọc | 9, 10 | B | [ ] |
| R20 | Aumüller, Bernhardsson, Faithfull (2020). *ANN-Benchmarks: A benchmarking tool for approximate nearest neighbor algorithms*. Information Systems 87 | arXiv:1807.05614; https://github.com/erikbern/ann-benchmarks | Đánh giá | Phương pháp vẽ recall–QPS Pareto; benchmark trên một máy; nguồn dataset SIFT1M của mini-project | 11 | B | [ ] |
| R21 | Simhadri et al. (2022). *Results of the NeurIPS'21 Challenge on Billion-Scale Approximate Nearest Neighbor Search*. PMLR 176 | arXiv:2205.03763; https://big-ann-benchmarks.com | Đánh giá billion-scale | Các track giới hạn RAM / SSD / phần cứng tùy chọn; quy mô 1 tỷ vector | 9, 11 | B | [ ] |
| R22 | Singh, Subramanya, Krishnaswamy, Simhadri (2021). *FreshDiskANN: A fast and accurate graph-based ANN index for streaming similarity search*. arXiv | arXiv:2105.09613 | Cập nhật | Chèn/xóa liên tục trên graph index | 13 | B | [ ] |
| R23 | Tài liệu chính thức: Apache Spark MLlib — Locality Sensitive Hashing (BucketedRandomProjectionLSH, MinHashLSH) | https://spark.apache.org/docs/latest/ml-features.html#locality-sensitive-hashing | Phân tán / hashing | LSH chạy phân tán trên Spark: approxNearestNeighbors, approxSimilarityJoin | 5, 9 | A | [ ] |
| R24 | Tài liệu chính thức: Faiss wiki (Faiss indexes; Guidelines to choose an index) | https://github.com/facebookresearch/faiss/wiki | Thư viện | Bảng chọn index theo bộ nhớ và N (⚠ quy tắc chọn nlist lấy đúng từ wiki) | 6, 12 | B | [ ] |
| R25 | Tài liệu chính thức: pgvector; Lucene/Elasticsearch kNN | https://github.com/pgvector/pgvector ; https://www.elastic.co/guide/en/elasticsearch/reference/current/knn-search.html | Hệ sinh thái | pgvector hỗ trợ IVFFlat và HNSW trong PostgreSQL; Elasticsearch kNN dựa trên HNSW của Lucene | 10 | B | [ ] |
| R26 | Nhóm CO5135. Báo cáo cuối kỳ mini-project: run reference (`outputs/benchmark_m3/reference/`) và run bổ sung §7.4 (Faiss IndexFlatL2) | `reports/mini-project/final_report.pdf` | Thực nghiệm nhóm | **Chỉ một slide minh họa**, gắn nhãn "thực nghiệm nhóm, 1 CPU, 256 query"; speedup phải ghi rõ baseline (NumPy f64 ≈127× vs Faiss Flat ≈20× cho HNSW 1M) | 11 | A+B | [x] |

## 2. Ma trận so sánh phương pháp (bản nháp — điền nguồn khi đã đọc)

| Họ | Đại diện | Cơ chế index | Cơ chế search | Tham số chính | Build | Bộ nhớ / vector (SIFT 128-d float32 = 512 B) | Cập nhật | Ưu | Nhược | Nguồn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Quét toàn bộ | Brute force (BLAS/GPU) | Không | N·d phép tính | – | ~0 | 512 B | Dễ | Chính xác 100%, đơn giản, tốt khi N nhỏ | Tuyến tính theo N | R18 |
| Cây | KD-tree, Annoy (rừng cây chiếu ngẫu nhiên) | Chia đệ quy không gian | Duyệt nhánh, backtrack | số cây, leaf size | Nhanh | Vector + nút cây | Khó | Tốt khi d thấp | Suy biến khi d cao | R6, R7 |
| Hashing | LSH (MinHash, p-stable), multi-probe | L bảng × K hash | Hợp bucket → rerank | L, K, w | Nhanh, không cần train | Vector + L bảng ID | Dễ (chèn vào bucket) | Bảo đảm lý thuyết, dễ phân tán (Spark) | Candidate lớn / nhiều bảng trên dữ liệu dense thực tế | R3–R5, R23 |
| Phân vùng | IVF-Flat | k-means → nlist list | Dò nprobe list gần nhất | nlist, nprobe | Train k-means | ≈512 B + ID | Chèn dễ, cần train lại khi phân phối đổi | Build nhanh, dễ kết hợp nén, dễ sharding | Recall phụ thuộc nprobe; biên vùng | R8, R24 |
| Lượng tử hóa | PQ, OPQ, IVF-PQ, ScaNN | Codebook m×256 | ADC bảng tra (+ rerank) | m, nbits, (nlist, nprobe) | Train codebook | m byte (vd. 8–64 B) | Như IVF | Nén 8–64×, vừa RAM ở quy mô tỷ | Sai số xấp xỉ, cần rerank để đạt recall cao | R8–R10, R12 |
| Đồ thị | HNSW, NSG, Vamana | Đồ thị lân cận | Greedy/beam search | M, efC, efS (R, L) | Chậm nhất | 512 B + ~2M·4 B liên kết | HNSW chèn được, xóa khó | Recall–QPS tốt nhất trên nhiều benchmark RAM | Build lâu, tốn RAM, khó phân tán | R13–R15, R20 |
| Graph + SSD | DiskANN | Vamana trên SSD + PQ trong RAM | Beam search, ít lần đọc SSD | R, L, độ dài mã PQ | Rất lâu | RAM: chỉ mã PQ | FreshDiskANN | Tỷ vector / một máy | Phụ thuộc SSD, build lâu | R16, R22 |
| Phân tán | Sharding (Milvus), Spark LSH, R2 | Mỗi shard một index | Scatter–gather, merge top-k | số shard, replica | Song song | Chia theo shard | Hệ thống lo | Mở rộng ngang, HA | Độ trễ đuôi, chi phí mạng | R2, R19, R23 |

## 3. Cách dùng bảng

1. Người đọc mở link chính thức, sửa thông tin thư mục nếu khác, ghi số trang/mục hỗ trợ luận điểm vào cột luận điểm, rồi tick **Đã đọc**.
2. Nguồn nào không truy cập được bản chính thức thì bỏ luận điểm đó khỏi slide, không trích gián tiếp.
3. Trên slide chỉ dùng ID ngắn (vd. `[R13]`); danh mục đầy đủ ở slide cuối và trong tài liệu viết.
