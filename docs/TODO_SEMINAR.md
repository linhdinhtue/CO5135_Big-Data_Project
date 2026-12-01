# TODO Seminar: Các hướng giải cho High-Dimensional Similarity Search

Ngày lập: 01/12/2026. Hạn nộp theo introduction: **12/12/2026**. Tỷ trọng: **20%**.

## 1. Căn cứ và cách hiểu yêu cầu

- `../0_Intro_Big data_2026-207.pdf`, trang 16: topic khác nội dung 10 bài giảng; có thể lấy topic từ mini-project; nộp slides + documents + link video.
- Annotation của bạn tại trang 18: seminar và mini-project nên cùng topic; seminar là phần “Overall”, trình bày ngoài kia có những cách giải nào, nói nhiều hơn về topic. Video có tiếng và slide, khoảng 10–15 phút, publish YouTube rồi nộp link.
- Trang 14 có bài Finding similar Items; trang 23 có hướng Finding similar high-dimensional Items for big data sets. Vì vậy seminar cần vượt khỏi việc kể lại LSH cơ bản trong bài giảng.
- `../0_mini_project_proposal.pdf`: chủ đề chung là Scalable Similarity Search for High-Dimensional Big Data, so sánh Exact và ANN.
- Tài liệu hiện chưa quy định cụ thể số slide seminar hoặc định dạng/độ dài “documents”; checklist dưới đây đề xuất bộ tài liệu đọc và bản tổng hợp có trích dẫn, cần đối chiếu LMS trước khi nộp.

## 2. Định hướng đề xuất

**Tên seminar dự kiến:** Modern Approximate Nearest Neighbor Search: Hashing, Graphs, and Inverted Indexes.

**Câu hỏi dẫn dắt:** Những họ phương pháp nào giải quyết similarity search ở quy mô lớn, chúng đánh đổi những gì, và chọn chúng theo điều kiện nào?

| Seminar | Mini-project liên quan |
| --- | --- |
| Khảo sát phương pháp, cơ chế, giả định, ưu/nhược điểm có nguồn | Triển khai và benchmark một phạm vi cụ thể |
| LSH làm cầu nối; đi sâu HNSW, IVF và giới thiệu quantization | Exact, LSH, HNSW, IVF trên SIFT1M |
| Nói về lựa chọn phương pháp và các giới hạn hệ thống | Đo recall, query cost, build cost, memory |
| Kết luận tổng hợp từ tài liệu; phân biệt kết quả nhóm | Kết luận dựa trên số liệu nhóm đo được |

Định hướng trên là đề xuất nội dung, chưa phải xác nhận phê duyệt topic seminar. Không cần đợi code hoàn thành mới đọc tài liệu hoặc soạn slide. Chỉ phần minh họa kết quả nhóm phụ thuộc mini-project.

## 3. Checklist nội dung và tài liệu

### S0 — Chốt thông điệp và ranh giới (01/12)

- [ ] Đối chiếu danh sách topic/ghi chú LMS nếu có cập nhật; ghi rõ phạm vi khác phần Finding similar Items trong lecture.
- [ ] Chốt tên seminar và câu hỏi dẫn dắt; trọng tâm ngoài lecture là HNSW, IVF và các đánh đổi khi triển khai.
- [ ] Dùng LSH như cầu nối ngắn; không dành phần lớn video để lặp lại bài giảng.
- [ ] Phân công hai thành viên: một người phụ trách taxonomy/hash/IVF, một người graph/evaluation/synthesis; review nguồn và slide chéo. Điền tên sau khi nhóm thống nhất.

### S1 — Đọc và lập bảng tài liệu (02/12)

- [ ] Tìm và đọc nguồn gốc/nguồn chính thức cho HNSW, IVF và product quantization; chọn khoảng 4–6 nguồn cốt lõi cho thời lượng 10–15 phút.
- [ ] Đọc nguồn LSH mà introduction trang 23 dẫn; phân biệt các metric và biến thể thay vì xem mọi LSH là tương đương.
- [ ] Đọc tài liệu chính thức implementation dùng trong project, kiểm tra quan hệ giữa thuật toán gốc và biến thể thư viện.
- [ ] Đọc quy trình ANN-Benchmarks, chú ý recall, throughput, tài nguyên và điều kiện chạy; không sao chép bảng benchmark như kết quả nhóm.
- [ ] Với mỗi nguồn, lưu tác giả, năm, tiêu đề, URL/DOI, phần đã đọc, luận điểm được hỗ trợ và giới hạn.
- [ ] Lập bảng đọc: method/family, metric, cơ chế index/search, tham số, training/build, memory, ưu/nhược điểm và nguồn dẫn chứng.

Nguồn khởi đầu đã xuất hiện trong tài liệu dự án (cần đọc và kiểm tra trước khi trích dẫn):

- LSH trong Mining of Massive Datasets: http://infolab.stanford.edu/~ullman/mmds/ch3a.pdf
- Bài về dynamic quantization/distributed indexing được dẫn ở introduction: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7453591/
- ANN-Benchmarks, nguồn dataset trong proposal: https://github.com/erikbern/ann-benchmarks

**Hoàn thành khi:** mỗi luận điểm kỹ thuật chính có nguồn cụ thể; danh sách trên không bị coi là tài liệu đã đọc chỉ vì có URL.

### S2 — Tổng hợp chuyên đề (03/12)

- [ ] Định nghĩa similarity search, exact/approximate top-k, metric và recall bằng ví dụ đơn giản.
- [ ] Giải thích động lực tính toán khi N/d/query workload tăng; phân biệt dữ liệu nhiều chiều với quy mô phân tán.
- [ ] Lập bản đồ phương pháp: exhaustive baseline, hashing, graph, inverted/partitioned index; đặt compression/quantization thành trục bổ sung vì có thể kết hợp với các họ khác.
- [ ] Với LSH: nêu trực giác collision/candidate, phụ thuộc metric, số bảng/hash và chi phí tìm candidate; không lặp toàn bộ lý thuyết lecture.
- [ ] Với HNSW: minh họa các tầng đồ thị và đường đi tìm kiếm; giải thích tham số build/search cùng trade-off dựa trên nguồn.
- [ ] Với IVF: minh họa partition/coarse search và số vùng được dò; phân biệt IVF-Flat với IVF-PQ.
- [ ] Giới thiệu PQ như hướng nén vector, làm rõ phạm vi này chỉ khảo sát nếu project không triển khai.
- [ ] Tổng hợp bảng so sánh định tính có điều kiện; không tuyên bố một phương pháp luôn nhanh nhất/chính xác nhất.
- [ ] Thảo luận chọn phương pháp theo recall, query latency, RAM, build cost, cập nhật dữ liệu và quy mô; nêu điều chưa kiểm chứng.
- [ ] Thêm một đoạn giới hạn thực tiễn như dữ liệu thay đổi, memory budget hoặc disk/distributed search, chỉ khi đủ nguồn và thời lượng.

**Hoàn thành khi:** người nghe hiểu các hướng giải khác nhau ở cơ chế nào và vì sao có đánh đổi, không chỉ ghi nhớ tên thuật toán.

### S3 — Slide và documents (04/12)

- [ ] Viết bản tổng hợp có trích dẫn: vấn đề → taxonomy → các phương pháp → so sánh → giới hạn/hướng mở → tài liệu tham khảo.
- [ ] Chuẩn bị bibliography và danh sách bài đọc; chỉ đóng gói tài liệu toàn văn khi có quyền chia sẻ, còn lại dẫn link chính thức.
- [ ] Vẽ sơ đồ tự làm cho hashing, graph và IVF; đánh dấu nguồn nếu phỏng theo hình trong paper.
- [ ] Soạn khoảng 10–12 slide như dàn ý đề xuất dưới đây; ưu tiên thời lượng và độ rõ, đây không phải số slide bắt buộc.
- [ ] Mỗi slide kỹ thuật có trích dẫn ngắn và phần references có thông tin đầy đủ.
- [ ] Chỉ thêm 1–2 hình kết quả mini-project nếu đã kiểm chứng; ghi dataset, môi trường và nhãn “thực nghiệm nhóm”. Nếu chưa có thì bỏ, không chặn tiến độ seminar.
- [ ] Kiểm tra seminar không biến thành walkthrough code hoặc lặp toàn bộ report mini-project.

### S4 — Kịch bản, video và nộp (05/12)

- [ ] Viết speaker notes, chuyển đoạn rõ từ động lực → các hướng giải → lựa chọn phương pháp.
- [ ] Tập nói có bấm giờ, giữ 10–15 phút; cân đối phần hai thành viên.
- [ ] Chuẩn bị trả lời: vì sao ANN; vì sao metric quan trọng; khác biệt HNSW/IVF/LSH; recall là gì; khi nào build/memory làm ANN kém phù hợp.
- [ ] Kiểm tra phát âm thuật ngữ, độ rõ sơ đồ, cỡ chữ và nguồn trích dẫn sau khi xuất PDF.
- [ ] Quay video seminar riêng, có âm thanh và slide rõ; kiểm tra toàn bộ video sau xuất.
- [ ] Upload YouTube theo note, kiểm tra quyền xem link bằng phiên chưa đăng nhập tài khoản chủ sở hữu.
- [ ] Đối chiếu yêu cầu “documents” trên LMS và hoàn thiện gói slide + tài liệu + link video.
- [ ] Mục tiêu nội bộ chốt package ngày 11/12; nộp trước hạn 12/12/2026 và lưu xác nhận.

## 4. Dàn ý và thời lượng đề xuất

| Phần | Nội dung | Thời lượng |
| --- | --- | --- |
| 1 | Topic, động lực và ví dụ similarity search | 1 phút |
| 2 | Exact vs ANN; metric và recall | 1 phút |
| 3 | Bản đồ các họ phương pháp | 1 phút |
| 4 | LSH như cầu nối với lecture | 1 phút |
| 5 | HNSW: cơ chế và trade-off | 2 phút |
| 6 | IVF và liên hệ PQ | 2 phút |
| 7 | So sánh, cách đọc benchmark và lựa chọn phương pháp | 2 phút |
| 8 | Liên hệ mini-project hoặc ví dụ minh họa có nguồn | 1 phút |
| 9 | Giới hạn, hướng mở, kết luận và references | 1–2 phút |

Tổng dự kiến 12–13 phút. Tách các phần nhiều hình thành nhiều slide khi cần; không nhồi nội dung để khớp số slide.

## 5. Đầu ra và phối hợp

Đường dẫn dự kiến, chưa phải file đã tạo:

- `docs/seminar/reading-matrix.md`: bảng tài liệu và luận điểm có nguồn.
- `reports/seminar/`: bản tổng hợp, slide, bibliography, speaker notes, link video và bằng chứng nộp.
- Dùng chung thuật ngữ và nguồn dữ liệu với [mini-project](TODO_MINI_PROJECT.md); giữ hai bộ slide/video riêng.
- Trong 01–04/12, đọc tài liệu đồng thời với chuẩn bị môi trường/dữ liệu project; 05–08/12, soạn seminar đồng thời với benchmark; 09–11/12, hoàn thiện hai bộ hồ sơ.
- Nếu thiếu thời gian, bỏ phần mở rộng disk/distributed và rút PQ thành một ý; giữ cơ chế HNSW/IVF, đối chiếu LSH và bảng trade-off có nguồn.

## 6. Điều kiện hoàn tất

- [ ] Nội dung seminar có chiều sâu ngoài lecture và bám topic chung.
- [ ] Phân biệt rõ kiến thức từ paper, kết quả của người khác và kết quả nhóm.
- [ ] Có slide, documents và link video 10–15 phút có tiếng theo tài liệu/ghi chú.
- [ ] Tài liệu tham khảo truy cập được; hình có nguồn; không có kết luận vượt bằng chứng.
- [ ] Đã kiểm tra link video và lưu xác nhận nộp.
