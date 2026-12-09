# TODO Mini-project: Scalable Similarity Search

Nhóm theo dõi việc triển khai, chạy lại thực nghiệm và tổng hợp báo cáo trong checklist này. Các phần cập nhật theo ngày ghi nhận tiến độ tại thời điểm đó, không thay thế trạng thái của những lần thực hiện sau.

Ngày lập: 01/10/2026. Hạn nộp theo introduction: **12/12/2026**. Tỷ trọng: **30%**.

## 1. Căn cứ và cách hiểu yêu cầu

- `../0_Intro_Big data_2026-207.pdf`, trang 17: giới thiệu project gồm 3 slide (Topic, Data source, Problems), hạn 08/11/2026; bài cuối kỳ gồm slide, final report, source code và link video.
- Ghi chú của nhóm tại trang 18: seminar và mini-project nên cùng topic; mini-project tập trung vào bài toán nhóm làm và thực nghiệm; video có tiếng kèm slide, khoảng 10–15 phút, publish YouTube và nộp link. Note cũng nhắc 3 slide tóm tắt chủ đề, tiến độ, dataset, hướng tiếp cận.
- `../0_mini_project_proposal.pdf`: Exact Search, LSH, HNSW, IVF; SIFT1M; L2; N = 10K, 100K, 500K, 1M; giữ 128 chiều; tính lại ground truth cho subset.
- Giới hạn 3 slide được ghi rõ cho phần giới thiệu. Chưa có bằng chứng giới hạn tương tự cho slide final; dàn ý final dưới đây là đề xuất.
- Nhóm đã có file proposal nhưng chưa xác nhận trạng thái nộp. Khi lập kế hoạch chưa có code; tiến độ triển khai cập nhật ở cuối file và các checkbox tương ứng.

## 2. Mục tiêu và phạm vi

**Câu hỏi chính:** Khi tăng số vector, ANN tiết kiệm bao nhiêu thời gian tìm kiếm và phải đánh đổi bao nhiêu recall, bộ nhớ, thời gian xây chỉ mục?

| Thành phần | Phạm vi dự kiến |
| --- | --- |
| Input / output | Vector query → top-k ID hàng xóm gần nhất theo L2 |
| Dataset | SIFT1M: 1M base vectors, 128 chiều, 10K queries; xác minh khi tải |
| Baseline | Exhaustive exact L2 search được tối ưu, không dùng vòng lặp Python làm baseline chính |
| Phương pháp | LSH phù hợp L2, HNSW, IVF; ghi rõ implementation và biến thể |
| Kích thước | 10K → 100K → 500K → 1M, cùng 128 chiều |
| Chất lượng | Recall@10; Recall@100 tùy thời gian |
| Hiệu năng | Query latency, QPS, index build time, index size và RAM nếu đo được |
| Môi trường | Một môi trường CPU cố định trước; ghi CPU, RAM, OS, số luồng và phiên bản thư viện |

Phạm vi này đánh giá scalability theo N trên dữ liệu 128-D; không chứng minh tác động riêng của việc tăng số chiều, cũng không chứng minh distributed scalability. Nhóm giữ phạm vi đã chọn, chưa bổ sung Spark, GPU hoặc dataset khác.

## 3. Checklist triển khai

### M0 — Chốt thiết kế và môi trường (01–15/10)

- [ ] Kiểm tra trạng thái nộp proposal và yêu cầu cập nhật trên LMS; không coi có PDF là đã nộp.
- [ ] Ghi ba câu hỏi: tốc độ theo N; tốc độ ở cùng recall mục tiêu; chi phí build/memory để có tốc độ đó.
- [ ] Chọn k = 10; recall mục tiêu 0,90 và 0,95 là mốc so sánh dự kiến, không phải kết quả đã đạt.
- [x] Chốt thư viện sau smoke test Windows: NumPy 2.2.6, Faiss CPU 1.13.2; LSH p-stable Gaussian cho L2, HNSW-Flat và IVF-Flat (không PQ).
- [x] Lập dependency file, cấu hình seed, số luồng, batch size và đường dẫn dữ liệu (`requirement.txt`, `config/sift1m.json`, `config/ground_truth.json`). Exact Search đã áp số luồng BLAS và batch/chunk; benchmark ANN sẽ dùng cấu hình thống nhất sau.
- [ ] Phân công hai thành viên: một người phụ trách data/baseline/runner, một người phụ trách ANN/metrics/plots; review chéo. Điền tên sau khi nhóm thống nhất.

**Hoàn thành khi:** môi trường chạy được ví dụ nhỏ cho các phương pháp và có cấu hình thực nghiệm thống nhất.

### M1 — Dữ liệu và ground truth (18–03/11)

- [x] Tải dữ liệu từ nguồn ANN-Benchmarks trong proposal; lưu URL, ngày tải, checksum, shape, dtype và ý nghĩa từng mảng.
- [x] Kiểm tra số vector, số query, dimension, giá trị không hợp lệ và hệ ID.
- [x] Tạo các subset lồng nhau bằng seed cố định; lưu danh sách ID để tái lập.
- [x] Chuẩn bị query split dùng chung: 1.000 tuning và 9.000 evaluation, không giao nhau. Việc các phương pháp dùng đúng split sẽ kiểm tra tiếp khi có benchmark runner.
- [x] Tính exact top-10 riêng cho cả bốn subset 10K/100K/500K/1M, mỗi subset đủ 10.000 query; không lọc full-set ground truth.
- [x] Dùng query batch 128 / base chunk 32.768; không cấp phát toàn bộ ma trận query × base.
- [x] Đối chiếu full-set trên đủ 10.000 query: ranked squared distances khớp chính xác; 65 query khác ID chỉ do đồng hạng. Tie-break chuẩn của nhóm: distance rồi original ID tăng dần.
- [x] Cache theo fingerprint dataset/subset/query/k/metric/code; kiểm tra checksum khi dùng lại. Tách thời gian tạo ground truth khỏi query time ANN.

**Hoàn thành khi:** nạp và tái tạo cùng subset/ground truth từ cấu hình, với ID khớp dữ liệu gốc.

### M2 — Code baseline, ANN và kiểm tra đúng sai (03–12/11)

- [x] Triển khai adapter Exact với `build(base, config)` / `search(queries, k)`, trả local IDs, original IDs và squared L2; tie-break theo original ID.
- [x] Tạo giao diện chung `build(base, config)` và `search(queries, k)` cho Exact, LSH, HNSW, IVF; structural Protocol và factory đã kiểm tra.
- [x] Kiểm tra output Exact: shape, range, uniqueness, ID mapping, sorted distances và tie policy trên dữ liệu thật; các adapter ANN sẽ kiểm tra tiếp.
- [x] Kiểm tra output cả bốn phương pháp trên 10K: shape, ID hợp lệ, không trùng, mapping, sorted squared L2 và thiếu kết quả; 40.000 hàng/400.000 neighbor pairs đạt.
- [x] LSH p-stable: hợp bucket của Gaussian hashes, loại trùng, exact L2 rerank; thiếu candidate pad -1/+inf, không exact fallback. Preset chưa đạt recall mục tiêu.
- [x] IVF-Flat: training chỉ từ base subset; lưu training IDs, seed, train/add/build time; không dùng query để train.
- [x] Cả bốn phương pháp trả top-k theo squared L2; ANN rerank float64 và tie-break original ID trong candidate set. Đã ghi quy ước L2 vs squared L2.
- [x] Viết kiểm tra nhỏ có đáp án biết trước cho exact search, recall, ánh xạ ID subset và trường hợp đồng hạng.
- [x] Chạy pipeline dữ liệu → Exact → ground truth → xác minh trên subset 10K cho đủ 10.000 query trước khi tăng N.
- [x] Chạy smoke test end-to-end 10K cho đủ Exact/LSH/HNSW/IVF, với 1.000 tuning + 9.000 evaluation queries; lưu raw results/config/checksums.

**Hoàn thành khi:** một lệnh chạy đủ pipeline nhỏ và xuất được kết quả có cấu hình đi kèm.

### M3 — Benchmark công bằng (14–28/11)

- [x] Chốt grid/pilot theo `config/benchmark_m3.json`: LSH pilot trên 1.000 tuning queries; grid query HNSW/IVF và ứng viên LSH được kiểm tra lại từng N. Ghi build/query parameters riêng.
- [x] Giữ nguyên hardware, thread count, query set và batch mode; phân biệt single-query latency với batch throughput.
- [x] Warm-up trước khi đo; lặp ít nhất 3 lần phần query, báo trung vị và độ biến thiên. Ghi số lần đo build riêng.
- [x] Recall@k dùng giao tập original IDs chia k, thiếu vẫn chia k; tests bao phủ missing/duplicate IDs.
- [x] Runner tính QPS = Q/median search time; gồm candidate generation/rerank, loại load/build/validation/I/O; phân biệt batch amortized latency với single-query latency.
- [x] Đo index build time, kích thước adapter bundle trên đĩa, RAM baseline/peak; không đồng nhất kích thước file với RAM. Build đo một lần/worker.
- [x] Chạy lần lượt 10K, 100K, 500K, 1M; lưu raw results ngay sau từng run. Evaluation lấy mẫu cố định 256/9.000 query, không phải toàn bộ split.
- [x] Lưu manifest/run ID/seed/N/k/dataset fingerprint, params, versions/hardware, source hashes, repeat timings và trạng thái lỗi; checkpoint hỗ trợ resume, raw predictions có checksum.
- [x] So sánh QPS/latency tại recall mục tiêu; nếu phương pháp không đạt ngưỡng thì ghi “không đạt”, không ép kết luận.
- [x] Giữ query đánh giá cuối cùng ngoài vòng tuning; lưu các cấu hình đã chọn trước khi chạy final. Công bố evaluation 10K từng được xem trong smoke M2.

**Hoàn thành khi:** có bảng kết quả truy nguyên được về run/config cho từng phương pháp và từng quy mô đã chạy thành công.

### M4 — Phân tích, report và demo (01–03/12)

- [x] Vẽ Recall–QPS, latency theo N, build time theo N, memory/index size theo N; mọi trục có đơn vị. PGFPlots gồm 3 hình tổng hợp, 12 ô đồ thị.
- [x] Tính speedup so với exact trong cùng điều kiện; cấu hình scaling chọn cho ngưỡng 0,95, nêu recall thực tế và trường hợp hụt ngưỡng 0,90.
- [x] Viết kết luận theo số liệu: phương pháp phù hợp khi ưu tiên recall, tốc độ hoặc tài nguyên; không giả định trước phương pháp thắng.
- [x] Nêu giới hạn: một dataset, cố định dimension, phần cứng, tuning budget, chi phí build và workload tĩnh.
- [x] Viết report LaTeX: bài toán → dữ liệu → phương pháp → thiết kế thực nghiệm → kết quả → thảo luận → hạn chế → tài liệu tham khảo; PDF 9 trang đã kiểm tra.
- [x] Viết hướng dẫn cài đặt, tải dữ liệu, chạy smoke test, chạy benchmark và tái tạo biểu đồ.
- [x] Chuẩn bị demo ngắn dùng cache; đã chạy 10K/1M, gắn nhãn replay kết quả đã ghi, và phân biệt với đo live.

### M5 — Slide, video, đóng gói và nộp (04–05/12)

Nhóm đã có [outline và kịch bản để review](../reports/mini-project/SLIDE_OUTLINE_SCRIPT_REVIEW.md): 14 slide chính,
14 phút, 4 slide dự phòng; cập nhật theo report hiện tại ngày 10/12/2026, gồm Mục 7. Phân vai và demo 60 giây là đề xuất. Nhóm sẽ thống nhất
kịch bản trước khi thiết kế slide; hiện nội dung vẫn là bản nháp.

- [ ] Làm slide final từ kết quả thật; không dùng nguyên proposal làm báo cáo final.
- [ ] Soạn kịch bản 10–15 phút: bài toán/dữ liệu 2 phút; phương pháp/pipeline 2 phút; setup 2 phút; kết quả/demo 4–6 phút; kết luận 1–2 phút.
- [ ] Thu video riêng cho mini-project, có tiếng và slide đọc được; cả hai thành viên thống nhất nội dung trình bày.
- [ ] Upload YouTube theo note, kiểm tra link xem được khi không đăng nhập tài khoản chủ sở hữu.
- [ ] Chạy lại smoke test từ hướng dẫn trên môi trường sạch hoặc môi trường cài mới; kiểm tra không phụ thuộc đường dẫn cá nhân.
- [ ] Đóng gói source code, dependency/config, hướng dẫn dữ liệu, report, slide và link video; không đưa dữ liệu lớn vào Git nếu không cần.
- [ ] Nộp trước 12/12/2026 theo LMS, lưu xác nhận nộp; mục tiêu nội bộ hoàn tất package ngày 11/12.

## 4. Vị trí đầu ra dự kiến

Nhóm dự kiến tổ chức các đầu ra theo cấu trúc dưới đây.

| Thư mục | Nội dung |
| --- | --- |
| `src/` | Data loader, exact/ANN adapters, metrics, benchmark runner |
| `config/` | Cấu hình dataset, seed, tham số và tài nguyên |
| `experiments/` | Entry points chạy thực nghiệm và manifest |
| `outputs/` | Raw results, bảng tổng hợp, biểu đồ |
| `reports/mini-project/` | Report, slide, script video, link nộp |
| `docs/` | Hướng dẫn chạy, quyết định thiết kế và TODO |

## 5. Kiểm soát phạm vi và phối hợp seminar

- Nhóm giữ cả Exact, LSH, HNSW, IVF trong kế hoạch vì proposal đã nêu đủ bốn hướng. Nếu chưa hoàn thành một hướng, nhóm sẽ ghi rõ phần thiếu và lý do để phản ánh đúng phạm vi đã thực hiện.
- Nếu chạy quá lâu: giảm grid và query tuning trước, đo dự toán runtime rồi mới tăng N; mọi giảm số query hoặc N cuối cùng phải được công bố trong report.
- Không thêm dataset, GPU, distributed deployment trước khi hoàn thành benchmark cốt lõi và bộ hồ sơ nộp.
- Chia sẻ định nghĩa, nguồn tài liệu và 1–2 hình kết quả đã xác minh cho [seminar](TODO_SEMINAR.md). Report và video mini-project tập trung vào những gì nhóm thực sự triển khai.
- Đường phụ thuộc chính: môi trường → dữ liệu/ground truth → code đúng → benchmark → phân tích → report/slide/video → nộp.

## 6. Điều kiện hoàn tất

- [ ] Code chạy lại được và có kết quả thực nghiệm kiểm chứng được.
- [ ] Mọi bảng/hình có nguồn run; không có kết quả minh họa bị trình bày như kết quả đo.
- [ ] Đủ slide + final report + source code + link video theo trang 17.
- [ ] Đã kiểm tra quyền truy cập link và lưu xác nhận nộp.

## 7. Tiến độ triển khai ngày 01/10/2026

- Nhóm đã tạo `.venv` Python 3.10.11, `requirement.txt` pin NumPy 2.2.6 và h5py 3.14.0; `pip check` đạt.
- Nhóm đã triển khai `src/data/sift1m.py`, `config/sift1m.json`, loader và [hướng dẫn pipeline](DATA_PIPELINE.md).
- SIFT1M thật đã tải và validate: 1.000.000 × 128 base vectors, 10.000 × 128 queries, top-100 ground truth full-set; file raw 525.128.288 bytes.
- Nhóm đã chuẩn bị bốn subset 10K/100K/500K/1M, kiểm tra tính lồng nhau, query split, ánh xạ ID và kiểm tra cache khi chạy lại.
- 6 unit tests đạt. Tại thời điểm này, nhóm chưa hoàn tất toàn bộ M0/M1: chưa có smoke test ANN, chưa tính ground truth subset và chưa xác minh top-k full-set bằng exact search.
- Bước tiếp theo: exact search theo batch/chunk, ground truth subset + cache và kiểm tra tie-breaking trước khi triển khai ANN.

## 8. Cập nhật Exact Search và ground truth — 01/12/2026

- **M1 hoàn tất**: bốn subset đều có exact top-10 cho 10.000 query, cache và xác minh đạt.
- Nhóm đã bổ sung `src/search/exact.py`, `src/data/ground_truth.py`, `src/metrics.py`, `config/ground_truth.json` và threadpoolctl 3.6.0.
- 16 unit tests đạt (10 tests Exact/ground truth/recall và 6 tests pipeline cũ); `pip check` đạt.
- Vét cạn độc lập bằng direct subtraction + full sort trên 12 query/subset (48 trường hợp); kiểm tra lại khoảng cách của mọi neighbor trả về trên 40.000 hàng kết quả.
- Full-set: strict ID Recall@10 = 0,99935; 65 query khác ID đều được chứng minh là tie tại ranh giới. Không có khác biệt ranked squared distances.
- Nhóm đã nạp lại cả bốn cache và kiểm tra ID/query alignment cho đủ tám tổ hợp subset × tuning/evaluation.
- Xem [hướng dẫn](EXACT_GROUND_TRUTH.md) và [báo cáo xác minh](../reports/mini-project/EXACT_GROUND_TRUTH_VALIDATION.md).
- **M2 hoàn thành nhánh Exact**, còn LSH/HNSW/IVF và runner benchmark. Chưa coi thời gian tạo ground truth là benchmark hiệu năng theo M3.

## 9. Cập nhật adapter ANN và smoke test — 02/12/2026

- **M2 hoàn tất về implementation và kiểm tra chức năng 10K**. Có factory `create_index`, structural Protocol, validator chung và runner `python -m experiments.ann_smoke`.
- 25 unit tests đạt; dependency check đạt. Bổ sung Faiss CPU 1.13.2; source Exact/ground-truth được giữ nguyên để sử dụng cache đã xác minh.
- Evaluation Recall@10: Exact 1,00000; LSH 0,32901; HNSW 0,99750; IVF 0,95986. Cả bốn đều trả đủ top-10 trong lần chạy thật.
- Preset được cố định trước evaluation; chưa tuning và chưa hoàn thành benchmark M3. LSH cần tuning bằng tuning split để hướng tới recall 0,90/0,95.
- [Hướng dẫn adapter](ANN_ADAPTERS.md), [báo cáo 10K](../reports/mini-project/ANN_SMOKE_10K.md).
- Việc tiếp theo: grid nhỏ trên tuning split; chốt tham số; warm-up và lặp đo; index size/peak RAM; rồi mới tăng N. Không dùng evaluation để chọn tham số.

## 10. M3 hoàn tất — 02/12/2026

- Runner `experiments.benchmark_m3` và worker độc lập đã có; protocol tại [M3_BENCHMARK.md](M3_BENCHMARK.md).
- LSH pilot tuning 10K đã tăng recall từ 0,3267 lên 0,9626 với L=32, K=4, w=500; không exact fallback. Rerank chia chunk giảm memory workspace.
- Nhóm đã tuning và benchmark đủ Exact/LSH/HNSW/IVF trên 10K/100K/500K/1M; khóa mọi cấu hình trước evaluation. Audit đạt cho 22 cấu hình evaluation, kiểm tra checksum, query alignment, distances và tính lại recall từ raw predictions.
- Thiết kế evaluation: 256 query cố định từ split 9.000, 3 lần batch timing sau warm-up; 16 query × 3 cho single-query latency; RSS 20 ms và bundle size thực.
- Run directory: `outputs/benchmark_m3/reference`. Checkpoint IVF 100K từng gặp file lock OneDrive; đã bổ sung retry atomic I/O và test, resume không thay thuật toán/tham số.
- 31 unit tests đạt; `pip check` đạt. Kết quả giống nhau giữa ba repeat cùng cấu hình.
- LSH evaluation: 10K = 0,96562; 100K = 0,93242/0,98984 theo cấu hình chọn cho ngưỡng 0,90/0,95; 500K = 0,95391; 1M = 0,96016. LSH đạt recall mục tiêu nhưng chậm hơn Exact trong run này.
- 1M: Exact 22,12 QPS; LSH 2,25 QPS; HNSW 2.815,97 QPS (recall 0,96328); IVF 227,38 QPS ở cấu hình chọn cho ngưỡng 0,95 (recall 0,99453). Đây là batch throughput của mẫu 256 query, không phải single-query latency.
- HNSW 500K cấu hình chọn cho ngưỡng 0,90 chỉ đạt 0,89961 trên evaluation: ghi “không đạt”, không chọn lại từ evaluation. Cấu hình chọn cho 0,95 đạt 0,96758.
- [Báo cáo kết quả M3](../reports/mini-project/M3_BENCHMARK.md) liên kết metrics CSV, so sánh ngưỡng, manifest, selection và audit. M4 còn biểu đồ, phân tích sâu và final report; chưa đánh dấu các đầu việc đó hoàn tất.

## 11. Cấu hình đường dẫn riêng — 02/12/2026

- Root máy nằm trong `.env` đã gitignore; `.env.example` dùng `PROJECT_ROOT=.`. JSON/log dùng placeholder, config dùng đường dẫn tương đối hoặc biến môi trường.
- Nhóm đã che đường dẫn trong 74 artifact text cũ, giữ nguyên dữ liệu nhị phân và số đo; cập nhật checksum metadata. M3 lưu source snapshot lịch sử và audit lại 22 cấu hình đạt.
- 35 tests đạt; cả bốn cache ground truth nạp lại được; `python -m experiments.check_paths` kiểm tra 177 file text chia sẻ và không tìm thấy root cá nhân đã cấu hình.
- Xem [quy ước đường dẫn](LOCAL_PATHS.md). Không đưa `.env`, `.venv`, `tmp` hoặc `.git` vào gói source chia sẻ.

## 12. Cấu trúc kết quả dễ tái lập — 02/12/2026

- Hai run công bố đã chuyển sang `outputs/ann_smoke/reference/` và `outputs/benchmark_m3/reference/`; cập nhật liên kết và checksum metadata, không đổi số đo/raw predictions.
- Run mới dùng `run-001`, `run-002`, ... hoặc `--run-name reproduce-01`; không ghi đè thư mục có sẵn. Thời gian UTC chỉ còn là metadata.
- JSON dùng path tương đối với dấu `/`; `.env` mặc định `PROJECT_ROOT=.`. Audit không cần nhập run ID: `python -m experiments.benchmark_report`.
- 36 tests đạt, audit 22 cấu hình tại đường dẫn mới đạt. Có [hướng dẫn tái lập](REPRODUCIBILITY.md) và lệnh export raw results để chia sẻ cả NPZ đang gitignore.

## 13. M4 hoàn tất — 02/12/2026

- Source [LaTeX](../reports/mini-project/latex/main.tex), PDF 9 trang và ZIP được ghi nhận tại mốc này (đường dẫn đóng gói: `reports/mini-project/final_report.pdf`, `reports/mini-project/final_report_latex.zip`).
- `experiments.m4_figures` audit lại reference trước khi sinh hình/bảng; lưu checksum input, output và script trong `latex/generated/provenance.json`. Dùng PGFPlots, không cần matplotlib.
- Phân tích trade-off, batch/single latency, RSS/bundle, chi phí build và ước lượng hoàn vốn; công bố mẫu 256 evaluation query, giới hạn tuning một lượt và build một lần.
- 36 tests và dependency check đạt; audit 22 cấu hình đạt; demo cache 10K/1M đạt. Biên dịch Tectonic thành công, render/kiểm tra đủ 9 trang; không có overfull box hay missing glyph ở bản cuối.
- [Hướng dẫn M4 và demo](M4_REPORT_DEMO.md), [hướng dẫn LaTeX](../reports/mini-project/latex/README.md). M5 còn slide final, quay video và đóng gói/nộp bài; chưa đánh dấu hoàn tất.
- Nhóm đã chỉnh giọng văn báo cáo thành bài tái lập thực nghiệm các phương pháp đã công bố; mục 7.2 viết theo ngôi tác giả, phân biệt hậu kiểm nội bộ với tái lập từ bên ngoài. Không tuyên bố khớp nguyên vẹn thiết lập/số đo của bài báo gốc. PDF và ZIP LaTeX đã biên dịch, kiểm tra lại; số liệu giữ nguyên.


## Đối chiếu checkout — 10/12/2026

Nhóm giữ số trang và số tests trong các mục theo ngày như ghi nhận lịch sử.
Nguồn report hiện đã có phần phân tích bổ sung; PDF local ở
[latex/main.pdf](../reports/mini-project/latex/main.pdf). Các file đóng gói
`final_report.pdf` và `final_report_latex.zip` chưa có tại đường dẫn đầu ra của
script build. Lần rà soát này kiểm tra tài liệu với code/config và đường dẫn,
không chạy lại benchmark, biên dịch hoặc xác nhận bố cục PDF.


## Nguồn slide mini-project — 10/12/2026

Kịch bản 14 slide đã được duyệt. Nhóm đã tạo [nguồn Beamer](../reports/mini-project/slides/main.tex),
file theme và speaker notes xưng “nhóm”; [hướng dẫn local](../reports/mini-project/slides/README.md).
Deck gồm đúng 14 frame chính, bốn phần dự phòng vẫn ở kịch bản. Lần này chỉ kiểm
tra nguồn và số liệu, chưa biên dịch PDF, kiểm tra hiển thị hoặc quay video.
Các checkbox hoàn thiện slide/video và nộp bài chưa đánh dấu hoàn tất.
