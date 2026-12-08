# Nhóm rà soát mini-project và các phần cần bổ sung

Đây là ghi chép tự rà soát của nhóm sau khi chạy thực nghiệm và tổng hợp báo cáo M1–M4. Nhóm giữ các nhận xét tại thời điểm review và ghi phần đã xử lý ở cuối tài liệu.

Ngày review: 04/12/2026. Phạm vi: code `src/`, `experiments/`, kết quả
`outputs/benchmark_m3/reference/`, báo cáo `reports/mini-project/` (M1–M4).
Seminar chưa nằm trong review này.

## 1. Tổng quan

| Mốc | Trạng thái | Nhận xét |
| --- | --- | --- |
| M1 – Dữ liệu, ground truth | Hoàn tất | Ground truth tính riêng từng subset, đã đối chiếu full-set, xử lý tie rõ ràng. |
| M2 – Adapter Exact/LSH/HNSW/IVF | Hoàn tất | Interface thống nhất, validator kiểm tra lại mọi distance trả về. |
| M3 – Tuning + benchmark 10K→1M | Hoàn tất | Tách tuning/evaluation, chốt tham số trước, warm-up, 3 repeat, ghi trung thực case hụt ngưỡng. |
| M4 – Report LaTeX + hình | Hoàn tất | 9 trang, có giới hạn và provenance. |
| M5 – Slide, video, đóng gói, nộp | **Chưa làm** | Mới có outline/kịch bản nháp. |

**Nhận xét sau khi rà soát:** nhóm đã triển khai các phần trong proposal và
lưu kết quả để đối chiếu. Run reference cho thấy HNSW ~127× Exact ở 1M, IVF build
nhanh hơn HNSW ~15× và LSH Python chậm hơn Exact. Để diễn giải các số này rõ hơn,
nhóm cần kiểm tra ảnh hưởng của baseline, wrapper và cách đo latency trước khi
tổng hợp slide/video.

## 2. Vấn đề cần cải thiện (theo mức ưu tiên)

### [Cao] 2.1. Single-query latency đang đo overhead wrapper, không phải search

Bằng chứng từ `reports/mini-project/M3_BENCHMARK.md`:

| N | Method | Batch ms/query (1000/QPS) | Single p50 ms |
| --- | --- | ---: | ---: |
| 10K | exact | ~0,79 | 34,65 |
| 10K | hnsw (0,95) | ~0,91 | 21,89 |
| 1M | hnsw | ~0,36 | 10,96 |

- Single-query chậm hơn batch 25–40 lần, và HNSW 10K **chậm hơn** HNSW 1M →
  latency bị chi phối bởi chi phí cố định mỗi lời gọi, không phải thuật toán.
- Nguyên nhân khả nghi: mỗi `search()` gọi `threadpool_limits(...)` **và**
  `threadpool_info()` (quét toàn bộ native library đã nạp, chậm trên Windows):
  `src/search/exact.py` (dòng ~77–78), `src/search/lsh.py`,
  `src/search/faiss_adapters.py` (`faiss_threads` + `threadpool_info()`).
- Report (mục "Khả năng mở rộng của query") mới nêu là "giải thích khả dĩ".

**Hướng xử lý của nhóm:**
1. Profile nhanh 1 lời gọi single-query (cProfile) để xác nhận.
2. Thiết lập thread limit **một lần ngoài vòng đo** (hoặc cache `threadpool_info`
   ở build), chỉ giữ phần search trong timer.
3. Chạy lại riêng phase single-query (không cần chạy lại toàn bộ benchmark), cập
   nhật bảng/hình latency. Nếu không kịp: ghi rõ trong report + slide rằng p50/p95
   hiện tại chủ yếu là overhead API, **không dùng** để so sánh latency giữa
   các thuật toán.

### [Cao] 2.2. Baseline Exact yếu hơn ANN về implementation

- Exact: NumPy **float64**, 1 luồng. HNSW/IVF: Faiss native **float32**.
- Speedup 127× (HNSW 1M) vì vậy gộp cả lợi ích thuật toán lẫn lợi ích
  float32/native code → nhóm cần tách các yếu tố này khi diễn giải speedup.

**Hướng xử lý của nhóm:** thêm baseline `faiss.IndexFlatL2` (float32, cùng 1 luồng) chỉ cho
phần đo QPS — giữ Exact float64 hiện tại làm ground truth. Chi phí thấp (adapter
~20 dòng, mỗi N chạy vài giây đến vài phút). Báo cáo speedup so với cả hai baseline.

### [Trung bình] 2.3. QPS của HNSW/IVF bị giới hạn bởi rerank Python từng query

- `FaissANN.search` gọi `self._rerank(...)` trong vòng `for` Python cho từng
  query (`np.unique`, `_topk`, cấp phát mảng) → overhead cỡ ~0,1–0,3 ms/query,
  cùng bậc với thời gian search thật của Faiss.
- Hệ quả: QPS ANN bị **đánh giá thấp**, và các bất thường như HNSW 500K nhanh hơn
  100K, HNSW 10K (0,95) chậm hơn Exact có thể do overhead này chứ không phải thuật toán.

**Hướng xử lý của nhóm:** ghi thêm thời gian của riêng `index.search(...)` Faiss (không rerank)
vào metadata để tách "thuật toán" và "wrapper"; hoặc vector hóa rerank theo batch.
Tối thiểu: thêm câu giải thích trong report/slide.

### [Trung bình] 2.4. LSH: kết luận phải gắn với implementation

- LSH dùng dict/set Python, single-probe, rerank 20–44% base → luôn chậm hơn Exact
  (0,04–0,15×). Đây là kết quả của **cách cài đặt này**, không phải của LSH nói chung.
- Nhóm đã giới hạn nhận xét trong report và giữ cùng phạm vi ở **slide và lời thoại video**,
  tránh câu kiểu "LSH kém nhất".
- Tùy chọn nếu còn thời gian: thử Faiss `IndexLSH` hoặc multi-probe để có một
  điểm đối chiếu. Không bắt buộc.

### [Thấp] 2.5. Grid tuning thô

- `hnsw_ef_search_grid = [16, 32, 64, 128, 256]`: ở 1M cùng một cấu hình được chọn
  cho cả 0,90 và 0,95; ở 500K cấu hình 0,90 hụt ngưỡng trên evaluation (0,8996).
- Đường Recall–QPS chỉ có vài điểm.

**Hướng xử lý của nhóm:** không cần chạy lại; nêu rõ grid thô là giới hạn. Nếu chạy lại 2.1/2.3,
có thể thêm `ef_search` 24/48/96 để đường cong mượt hơn.

### [Thấp] 2.6. Mẫu evaluation nhỏ

- 256/9.000 query, 1 seed, build đo 1 lần. Đã ghi trong report; khi trình bày nên
  nói "trên mẫu 256 query", tránh khẳng định tổng quát.

### [Thấp] 2.7. Góc nhìn "Big Data"

- Toàn bộ chạy 1 máy, 1 luồng. Hợp lệ theo proposal (scalability theo N), nhưng
  nhóm chưa đo phân tán hay các quy mô vượt RAM. Nhóm dự kiến thêm 1 slide dự
  phòng: ước tính RAM khi N = 10M/100M (từ số đo bundle/RSS hiện có), khi nào cần
  IVF-PQ/sharding — nêu rõ là ước tính, không phải đo.

## 3. Việc hành chính còn thiếu

- [ ] Xác nhận đã nộp proposal trên LMS.
- [ ] Điền phân công 2 thành viên (TODO M0).
- [ ] Chạy lại smoke test trên môi trường sạch (máy khác / venv mới) theo README.
- [ ] Slide final, video 10–15 phút, upload YouTube, kiểm tra link, đóng gói, nộp
      (mục tiêu nội bộ 11/12, hạn 12/12).

## 4. Thứ tự nhóm dự kiến thực hiện

Checklist chi tiết: [TODO_IMPROVE_MINI_PROJECT.md](TODO_IMPROVE_MINI_PROJECT.md).

> **Cập nhật 04/12/2026:** mục 2.1–2.3 đã xử lý bằng run bổ sung
> `outputs/supplementary/supp-01` và Mục 7 trong report; 2.4–2.6 đã đưa vào report.
> Xem [EXTRA_ANALYSIS.md](../reports/mini-project/EXTRA_ANALYSIS.md).

1. (½ ngày) 2.1 + 2.3: profile, sửa timer, chạy lại phase single-query, đo thêm
   thời gian Faiss thuần.
2. (½ ngày) 2.2: thêm baseline Faiss Flat, cập nhật bảng speedup trong report.
3. Cập nhật report/hình bằng `experiments.m4_figures` + `experiments.build_report`.
4. Làm slide/video M5, áp dụng lưu ý 2.4, 2.6, 2.7.

Nếu thời gian không đủ cho bước 1–2: **giữ số liệu hiện tại**, bổ sung ghi chú
giới hạn tương ứng vào report và slide, ưu tiên hoàn thành M5 và seminar.
