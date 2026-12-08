# TODO Seminar: Các hướng giải cho High-Dimensional Similarity Search

Nhóm dùng tài liệu này để theo dõi việc đọc nguồn, tổng hợp seminar và chuẩn bị bài trình bày. Phần tổng quan từ tài liệu được phân biệt với số đo do nhóm thực hiện trong mini-project.

Ngày lập: 01/12/2026 · Cập nhật: 04/12/2026. Hạn nộp theo introduction: **12/12/2026**. Tỷ trọng: **20%**.

## 0. Trạng thái nhanh — 04/12/2026

| Giai đoạn | Trạng thái | Đầu ra |
| --- | --- | --- |
| S0 Chốt thông điệp | 🟡 Đã đề xuất hướng v2, **nhóm chưa chốt** + phân vai | Mục 2 dưới đây |
| S1 Đọc tài liệu | 🟡 Đã lập reading matrix 26 nguồn; **chưa nguồn nào được tick "đã đọc"** (trừ R26 số đo nhóm) | [`seminar/reading-matrix.md`](seminar/reading-matrix.md) |
| S2 Tổng hợp | 🟡 Bản nháp nội dung đầy đủ, phụ thuộc S1 để xác nhận trích dẫn | [`../reports/seminar/latex/main.tex`](../reports/seminar/latex/main.tex) |
| S3 Slide + documents | 🟡 Slide v1 (14 slide + tài liệu tham khảo) và tài liệu 8 trang đã biên dịch | [`slides/seminar_slides.pdf`](../reports/seminar/slides/seminar_slides.pdf), [`latex/seminar_document.pdf`](../reports/seminar/latex/seminar_document.pdf) |
| S4 Kịch bản, video, nộp | 🟡 Lời dẫn từng slide + bảng hỏi đáp đã soạn; **chưa tập, chưa quay** | [`SEMINAR_OUTLINE_SCRIPT.md`](../reports/seminar/SEMINAR_OUTLINE_SCRIPT.md) |

**Đồng bộ với report mini-project mới (04/12):** slide 11, lời dẫn và mục 11 tài liệu đã
ghi rõ Exact là NumPy float64 và thêm kết quả baseline Faiss Flat (§7.4: HNSW 1M ≈ 20×,
IVF-Flat 1,1–1,6×). Bảng số vẫn lấy từ run reference, không trộn số giữa hai run.
Bảng ngoại suy bộ nhớ (§7.5) **không** đưa vào seminar để tránh trùng video.

**Các việc nhóm còn cần hoàn thành:** (1) nhóm duyệt hướng v2 + phân vai; (2) đọc và đối chiếu nguồn,
nhất là R2 (bài thầy dẫn — còn thiếu tác giả/tóm tắt) và các số đánh dấu ⚠; (3) quay video.

**Nhóm rà soát hướng v1 (01/12) và điều chỉnh sang v2:**

- v1 đi sâu LSH/HNSW/IVF — trùng đúng 3 phương pháp mini-project ⇒ hai video dễ lặp ~60% nội dung.
- v1 xếp disk/distributed vào phần "bỏ nếu thiếu giờ", trong khi topic 13 dẫn chính bài
  *dynamic quantization and distributed indexing* và môn học là Big Data ⇒ v2 đưa
  **nén (PQ) và "vượt quá RAM" (SSD/GPU/phân tán) thành phần lõi**, rút LSH thành cầu nối.
- v1 thiếu slide hướng dẫn chọn phương pháp, hệ sinh thái công cụ (thư viện vs vector DB)
  và xu hướng mới ⇒ v2 bổ sung slide 10, 12, 13.
- v2 giữ nguyên các điểm tốt của v1: "Overall" đúng ghi chú của thầy, phân biệt kiến thức
  paper / kết quả nhóm, thời lượng 10–15 phút. Số đo nhóm chỉ còn **1 slide** có nhãn.

## 1. Căn cứ và cách hiểu yêu cầu

- `../0_Intro_Big data_2026-207.pdf`, trang 16: topic khác nội dung 10 bài giảng; có thể lấy topic từ mini-project; nộp slides + documents + link video.
- Ghi chú của nhóm tại trang 18: seminar và mini-project nên cùng topic; seminar là phần “Overall”, trình bày ngoài kia có những cách giải nào, nói nhiều hơn về topic. Video có tiếng và slide, khoảng 10–15 phút, publish YouTube rồi nộp link.
- Trang 14 có bài Finding similar Items; trang 23 có hướng Finding similar high-dimensional Items for big data sets. Vì vậy seminar cần vượt khỏi việc kể lại LSH cơ bản trong bài giảng.
- `../0_mini_project_proposal.pdf`: chủ đề chung là Scalable Similarity Search for High-Dimensional Big Data, so sánh Exact và ANN.
- Tài liệu hiện chưa quy định cụ thể số slide seminar hoặc định dạng/độ dài “documents”; checklist dưới đây đề xuất bộ tài liệu đọc và bản tổng hợp có trích dẫn, cần đối chiếu LMS trước khi nộp.

## 2. Định hướng đề xuất

**Tên seminar (v2, chờ duyệt):** Approximate Nearest Neighbor Search at Scale — Hashing, Partitioning, Quantization, Graphs và khi dữ liệu vượt quá RAM.

~~Tên v1: Modern Approximate Nearest Neighbor Search: Hashing, Graphs, and Inverted Indexes.~~

**Câu hỏi dẫn dắt:** Những họ phương pháp nào giải quyết similarity search ở quy mô lớn, chúng đánh đổi những gì, và chọn chúng theo điều kiện nào?

| Seminar | Mini-project liên quan |
| --- | --- |
| Khảo sát phương pháp, cơ chế, giả định, ưu/nhược điểm có nguồn | Triển khai và benchmark một phạm vi cụ thể |
| LSH làm cầu nối; IVF, **PQ/OPQ/ScaNN**, đồ thị (HNSW/NSG/Vamana), **DiskANN/GPU/phân tán**, vector DB | Exact, LSH, HNSW, IVF trên SIFT1M |
| Nói về lựa chọn phương pháp và các giới hạn hệ thống | Đo recall, query cost, build cost, memory |
| Kết luận tổng hợp từ tài liệu; phân biệt kết quả nhóm | Kết luận dựa trên số liệu nhóm đo được |

Định hướng trên là đề xuất nội dung, chưa phải xác nhận phê duyệt topic seminar. Nhóm có thể đọc tài liệu và soạn slide song song với phần code. Chỉ phần minh họa kết quả nhóm phụ thuộc mini-project.

## 3. Checklist nội dung và tài liệu

### S0 — Chốt thông điệp và ranh giới (01/12)

- [ ] Đối chiếu danh sách topic/ghi chú LMS nếu có cập nhật; ghi rõ phạm vi khác phần Finding similar Items trong lecture.
- [ ] Chốt tên seminar và câu hỏi dẫn dắt. *(04/12: đã đề xuất v2 — nhóm chưa chốt.)*
- [x] Dùng LSH như cầu nối ngắn; không dành phần lớn video để lặp lại bài giảng. *(slide 5, 50 giây)*
- [ ] Phân công hai thành viên. *(Đề xuất: Thủy slide 1–7 — vấn đề/hash/IVF/PQ; Linh slide 8–14 — đồ thị/vượt RAM/hệ sinh thái/benchmark/kết luận; đảo so với mini-project. Nhóm chưa xác nhận phân công.)*

### S1 — Đọc và lập bảng tài liệu (02/12)

- [ ] Tìm và đọc nguồn gốc/nguồn chính thức cho HNSW, IVF và product quantization; chọn khoảng 4–6 nguồn cốt lõi cho thời lượng 10–15 phút.
- [ ] Đọc nguồn LSH mà introduction trang 23 dẫn; phân biệt các metric và biến thể thay vì xem mọi LSH là tương đương.
- [ ] Đọc tài liệu chính thức implementation dùng trong project, kiểm tra quan hệ giữa thuật toán gốc và biến thể thư viện.
- [ ] Đọc quy trình ANN-Benchmarks, chú ý recall, throughput, tài nguyên và điều kiện chạy; không sao chép bảng benchmark như kết quả nhóm.
- [ ] Với mỗi nguồn, lưu tác giả, năm, tiêu đề, URL/DOI, phần đã đọc, luận điểm được hỗ trợ và giới hạn. *(Khung đã có trong reading matrix; cần điền phần đã đọc + tick.)*
- [x] Lập bảng đọc: method/family, metric, cơ chế index/search, tham số, training/build, memory, ưu/nhược điểm và nguồn dẫn chứng. *(reading-matrix.md §2 — bản nháp, cần xác nhận theo nguồn.)*

Nguồn khởi đầu đã xuất hiện trong tài liệu dự án (cần đọc và kiểm tra trước khi trích dẫn):

- LSH trong Mining of Massive Datasets: http://infolab.stanford.edu/~ullman/mmds/ch3a.pdf
- Bài về dynamic quantization/distributed indexing được dẫn ở introduction: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7453591/
- ANN-Benchmarks, nguồn dataset trong proposal: https://github.com/erikbern/ann-benchmarks

**Hoàn thành khi:** mỗi luận điểm kỹ thuật chính có nguồn cụ thể; danh sách trên không bị coi là tài liệu đã đọc chỉ vì có URL.

### S2 — Tổng hợp chuyên đề (03/12)

- [x] Định nghĩa similarity search, exact/approximate top-k, metric và recall bằng ví dụ đơn giản.
- [x] Giải thích động lực tính toán khi N/d/query workload tăng; phân biệt dữ liệu nhiều chiều với quy mô phân tán.
- [x] Lập bản đồ phương pháp: exhaustive baseline, hashing, graph, inverted/partitioned index; đặt compression/quantization thành trục bổ sung vì có thể kết hợp với các họ khác.
- [x] Với LSH: nêu trực giác collision/candidate, phụ thuộc metric, số bảng/hash và chi phí tìm candidate; không lặp toàn bộ lý thuyết lecture.
- [x] Với HNSW: minh họa các tầng đồ thị và đường đi tìm kiếm; giải thích tham số build/search cùng trade-off dựa trên nguồn.
- [x] Với IVF: minh họa partition/coarse search và số vùng được dò; phân biệt IVF-Flat với IVF-PQ.
- [x] Giới thiệu PQ như hướng nén vector, làm rõ phạm vi này chỉ khảo sát nếu project không triển khai.
- [x] Tổng hợp bảng so sánh định tính có điều kiện; không tuyên bố một phương pháp luôn nhanh nhất/chính xác nhất.
- [x] Thảo luận chọn phương pháp theo recall, query latency, RAM, build cost, cập nhật dữ liệu và quy mô; nêu điều chưa kiểm chứng.
- [x] Thêm một đoạn giới hạn thực tiễn như dữ liệu thay đổi, memory budget hoặc disk/distributed search, chỉ khi đủ nguồn và thời lượng.

**Hoàn thành khi:** người nghe hiểu các hướng giải khác nhau ở cơ chế nào và vì sao có đánh đổi, không chỉ ghi nhớ tên thuật toán.

*(04/12: các mục S2 đã có bản nháp trong tài liệu + slide. PQ được nâng thành phần lõi; disk/distributed là slide 9. Tick ở đây = đã soạn, **chưa** = đã đối chiếu nguồn.)*

### S3 — Slide và documents (04/12)

- [x] Viết bản tổng hợp có trích dẫn: vấn đề → taxonomy → các phương pháp → so sánh → giới hạn/hướng mở → tài liệu tham khảo.
- [x] Chuẩn bị bibliography và danh sách bài đọc; chỉ đóng gói tài liệu toàn văn khi có quyền chia sẻ, còn lại dẫn link chính thức. *(Chỉ dẫn link, không đóng gói PDF bài báo.)*
- [x] Vẽ sơ đồ tự làm cho hashing, graph và IVF; đánh dấu nguồn nếu phỏng theo hình trong paper.
- [x] Soạn khoảng 10–12 slide như dàn ý đề xuất dưới đây; ưu tiên thời lượng và độ rõ, đây không phải số slide bắt buộc.
- [ ] Mỗi slide kỹ thuật có trích dẫn ngắn và phần references có thông tin đầy đủ. *(Đã có ID [R..] ở chân slide; còn thiếu thông tin R2 và chưa đối chiếu toàn bộ.)*
- [x] Chỉ thêm 1–2 hình kết quả mini-project nếu đã kiểm chứng; ghi dataset, môi trường và nhãn “thực nghiệm nhóm”. Nếu chưa có thì bỏ, không chặn tiến độ seminar.
- [x] Kiểm tra seminar không biến thành walkthrough code hoặc lặp toàn bộ report mini-project.

### S4 — Kịch bản, video và nộp (05/12)

- [x] Viết speaker notes, chuyển đoạn rõ từ động lực → các hướng giải → lựa chọn phương pháp. *(SEMINAR_OUTLINE_SCRIPT.md §2)*
- [ ] Tập nói có bấm giờ, giữ 10–15 phút; cân đối phần hai thành viên.
- [x] Chuẩn bị trả lời: vì sao ANN; vì sao metric quan trọng; khác biệt HNSW/IVF/LSH; recall là gì; khi nào build/memory làm ANN kém phù hợp.
- [ ] Kiểm tra phát âm thuật ngữ, độ rõ sơ đồ, cỡ chữ và nguồn trích dẫn sau khi xuất PDF.
- [ ] Quay video seminar riêng, có âm thanh và slide rõ; kiểm tra toàn bộ video sau xuất.
- [ ] Upload YouTube theo note, kiểm tra quyền xem link bằng phiên chưa đăng nhập tài khoản chủ sở hữu.
- [ ] Đối chiếu yêu cầu “documents” trên LMS và hoàn thiện gói slide + tài liệu + link video.
- [ ] Mục tiêu nội bộ chốt package ngày 11/12; nộp trước hạn 12/12/2026 và lưu xác nhận.

## 4. Dàn ý và thời lượng (v2, ≈ 13 phút 30 giây)

| # | Nội dung | Thời lượng |
| --- | --- | --- |
| 1 | Tên đề tài, câu hỏi dẫn dắt | 0:40 |
| 2 | Bài toán k-NN, exact vs ANN, Recall@k | 1:00 |
| 3 | Vì sao khó: N·d, curse of dimensionality, bức tường bộ nhớ | 1:15 |
| 4 | Bản đồ 5 họ + trục nén + trục triển khai | 1:00 |
| 5 | Hashing (LSH, cầu nối bài giảng; Spark) | 0:50 |
| 6 | Phân vùng: IVF | 1:00 |
| 7 | Nén: PQ, IVF-PQ, OPQ, ScaNN | 1:30 |
| 8 | Đồ thị: HNSW, NSG, Vamana | 1:20 |
| 9 | Vượt quá RAM: DiskANN, GPU, phân tán | 1:30 |
| 10 | Hệ sinh thái: thư viện vs vector DB | 0:45 |
| 11 | Đọc benchmark + 1 ví dụ mini-project (gắn nhãn) | 1:10 |
| 12 | Hướng dẫn chọn phương pháp | 1:00 |
| 13 | Vấn đề còn mở | 0:40 |
| 14 | Kết luận | 0:30 |

Cắt khi lố giờ: slide 13 → gộp 10 vào 9 → rút slide 5. **Không cắt slide 7 và 9.**
Chi tiết lời dẫn: [`SEMINAR_OUTLINE_SCRIPT.md`](../reports/seminar/SEMINAR_OUTLINE_SCRIPT.md).

## 4b. Lịch còn lại (chạy song song mini-project; mini-project quay trước)

| Ngày | Seminar | Mini-project |
| --- | --- | --- |
| 04/12 | Duyệt hướng v2, chốt phân vai | Review outline slide |
| 05/12 | Đọc nguồn theo phân công, tick reading matrix; điền R2 | Làm slide |
| 06/12 | Sửa tài liệu/slide theo nguồn đã đọc | Tập + quay video |
| 07/12 | Slide v2 (chỉnh hình, số ⚠) | Upload, đóng gói |
| 08/12 | Review chéo nguồn + slide; tập có bấm giờ | (dự phòng) |
| 09/12 | Quay video seminar | |
| 10/12 | Dựng, upload YouTube, kiểm tra link ẩn danh | |
| 11/12 | Đóng gói slide + tài liệu + link; đối chiếu LMS | Kiểm tra cuối |
| 12/12 | **Nộp**, lưu xác nhận | **Nộp** |

## 5. Đầu ra và phối hợp

Đầu ra (đã tạo 04/12, bản nháp):

- `docs/seminar/reading-matrix.md`: 26 nguồn, ma trận so sánh, phân công đọc A/B.
- `reports/seminar/SEMINAR_OUTLINE_SCRIPT.md`: outline 14 slide, lời dẫn, hỏi đáp.
- `reports/seminar/slides/seminar_slides.tex` → `.pdf`: Beamer 16:9, sơ đồ TikZ tự vẽ (`xelatex`, 2 lần).
- `reports/seminar/latex/main.tex` → `seminar_document.pdf`: tài liệu tổng quan 8 trang.
- Còn thiếu: link video, bằng chứng nộp.
- Dùng chung thuật ngữ và nguồn dữ liệu với [mini-project](TODO_MINI_PROJECT.md); giữ hai bộ slide/video riêng.
- Trong 01–04/12, đọc tài liệu đồng thời với chuẩn bị môi trường/dữ liệu project; 05–08/12, soạn seminar đồng thời với benchmark; 09–11/12, hoàn thiện hai bộ hồ sơ.
- ~~Nếu thiếu thời gian, bỏ phần mở rộng disk/distributed và rút PQ thành một ý.~~ (v2: giữ PQ và vượt-RAM là lõi; cắt theo thứ tự ở mục 4.)

## 6. Điều kiện hoàn tất

- [ ] Nội dung seminar có chiều sâu ngoài lecture và bám topic chung.
- [ ] Phân biệt rõ kiến thức từ paper, kết quả của người khác và kết quả nhóm.
- [ ] Có slide, documents và link video 10–15 phút có tiếng theo tài liệu/ghi chú.
- [ ] Tài liệu tham khảo truy cập được; hình có nguồn; không có kết luận vượt bằng chứng.
- [ ] Đã kiểm tra link video và lưu xác nhận nộp.
