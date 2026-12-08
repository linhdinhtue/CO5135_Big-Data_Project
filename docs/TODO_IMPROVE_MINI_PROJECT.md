# Công việc nhóm bổ sung cho mini-project (sau review 04/12/2026)

Nhóm dùng checklist này để theo dõi các phần cần bổ sung sau khi tự rà soát mini-project. Những mục đã hoàn thành được giữ cùng kết quả tương ứng; các mục chưa đánh dấu vẫn là phần việc còn lại.

Căn cứ: [MINI_PROJECT_REVIEW.md](MINI_PROJECT_REVIEW.md). Hạn nộp 12/12/2026, mục
tiêu nội bộ chốt package 11/12.

> **Trạng thái 04/12/2026:** đã xong B1–B6, D1–D3, phần report của C (PDF 13 trang,
> Mục 7 mới). Kết quả: [EXTRA_ANALYSIS.md](../reports/mini-project/EXTRA_ANALYSIS.md),
> run `outputs/supplementary/supp-01` (26 cấu hình, recall khớp reference 100%).
> Phát hiện chính: (1) Faiss Flat nhanh hơn Exact NumPy ~3,3–3,8× từ 100K → so với
> Faiss Flat, HNSW 1M nhanh ~20×, IVF @0,95 chỉ ~1,1–1,6×; (2) p50 single-query của
> wrapper có ~5–9 ms overhead (HNSW 1M: 5,94 → 0,33 ms khi bỏ overhead); (3) HNSW
> ~1,2 KB/vector → máy 16 GiB chứa tối đa ~14M vector nếu không nén.
> Còn lại: slide/video (C, E), D4/D5 tùy chọn, mục hành chính E.

**Cách nhóm thực hiện:**
- Phần đã hợp lý thì giữ nguyên (mục A).
- Khai thác tối đa kết quả đã có trong `outputs/benchmark_m3/reference/` (mục B).
- Chỉ chạy thực nghiệm mới cho những gì dữ liệu cũ **không trả lời được** (mục D),
  và tái sử dụng mọi thứ đã có thay vì làm lại: subset, ground truth cache,
  query split, 256 evaluation query IDs, tham số đã chốt (`selection.json`),
  khung worker/validator/audit. Không chạy lại toàn bộ M3.

## A. Giữ nguyên — không sửa

| Phần | Lý do giữ |
| --- | --- |
| Dữ liệu SIFT1M, subset lồng nhau, query split 1.000/9.000 | Đúng proposal, đã kiểm tra |
| Ground truth từng subset, tie-break, cache fingerprint | Đã đối chiếu full-set; sửa `exact.py`/`ground_truth.py` sẽ mất cache |
| 4 adapter + validator | Đã kiểm tra trên 400.000 neighbor pairs |
| Protocol M3 (tuning tách evaluation, chốt trước, warm-up, 3 repeat) | Đúng phương pháp luận |
| Run `reference`, `metrics.csv`, `target_comparisons.csv`, audit | Là nguồn số liệu của toàn bộ report; không ghi đè |
| Kết luận chính: HNSW nhanh nhất ở N lớn, IVF build rẻ, LSH (bản này) chậm | Khớp số liệu và tài liệu |
| Ghi "không đạt" HNSW 500K @0,90 | Giữ đúng kết quả quan sát được |
| Ước lượng hoàn vốn build, mục giới hạn trong report | Hợp lý |

## B. Phân tích thêm từ kết quả đã có (ưu tiên cao, không đo mới)

Nhóm triển khai một script `experiments/m4_extra_analysis.py` chỉ **đọc**
`outputs/benchmark_m3/reference/` (metrics.csv, `tune_*/result.json`,
`eval_*/result.json`, `lsh_pilot.json`), sinh bảng/hình `.tex` vào
`reports/mini-project/latex/generated/` + provenance (SHA input), giống
`experiments/m4_figures.py`. Không đổi các file generated hiện có.

### B1. Đường cong Recall–QPS đầy đủ từ dữ liệu tuning

Hiện tại hình Recall–QPS chỉ vẽ 1–2 điểm đã chọn/method (`m4_figures.py`,
`only marks`, `xmin=0.89`) → chưa thể hiện trade-off. Dữ liệu tuning đã có đủ grid
ở mọi N: HNSW `ef_search` 16–256 (5 điểm), IVF `nprobe` 4–128 (4 điểm), LSH 2
ứng viên + 13 cấu hình pilot ở 10K.

- [x] Vẽ đường Recall@10–QPS cho HNSW/IVF ở 4 mức N từ `tune_n*_{hnsw,ivf}_0`,
      thêm điểm Exact (recall 1) và LSH; mở rộng trục recall từ ~0,70.
- [x] Đánh dấu điểm evaluation đã chọn chồng lên đường tuning.
- [x] Chú thích rõ: điểm đường cong là **tuning split, 256 query, 1 lượt đo**; không
      dùng để chọn lại tham số.
- [x] Nhận xét: ví dụ 1M, HNSW ef 16→256: recall 0,805→0,997, QPS 4.429→709;
      IVF nprobe 4→128: 0,705→1,000, QPS 2.559→100 → IVF trả giá QPS nhanh hơn khi đẩy recall.

### B2. Phân tích scaling định lượng theo N

Từ 4 điểm N (cấu hình 0,95), hồi quy log–log `metric ∝ N^b`:

| Method | b (ms/query) | b (build) |
| --- | ---: | ---: |
| Exact | 0,90 | 0,98 |
| LSH | 0,79 | 0,77 |
| IVF | 0,32 | 0,91 |
| HNSW | −0,23 | 1,05 |

- [x] Thêm bảng này vào report (slide: làm ở C) + 1 slide: Exact ≈ tuyến tính (đúng O(N)); LSH gần
      tuyến tính vì candidate cố định ~20,8% base; HNSW gần như không đổi theo N;
      build của mọi method ≈ tuyến tính.
- [x] Ghi rõ: chỉ 4 điểm, cấu hình thay đổi theo N, có overhead → là **xu hướng thực
      nghiệm**, không phải chứng minh độ phức tạp. HNSW b < 0 là do overhead cố định
      (xem B3), không có nghĩa nhanh hơn khi N tăng.

Phần này giúp nhóm mô tả rõ hơn xu hướng theo N trong các cấu hình đã đo.

### B3. Diễn giải single-query latency bằng bằng chứng sẵn có

Không đo lại. Dùng số trong `metrics.csv` để chứng minh p50 bị chi phối bởi overhead:

| Method | single p50 / batch ms/query @10K | @1M |
| --- | ---: | ---: |
| Exact | 44,1× | 3,5× |
| IVF | 31,1× | 4,5× |
| HNSW | 24,1× | 30,9× |
| LSH | 2,3× | 0,9× |

- [x] Thêm bảng tỷ lệ này. Lập luận: chi phí cố định mỗi lời gọi (thiết lập
      thread, `threadpool_info()`, rerank Python) cỡ ~10–30 ms; với LSH (search thật
      đã chậm) tỷ lệ ≈ 1, với method nhanh tỷ lệ lớn → p50 không phản ánh thuật toán.
- [x] Sửa câu "giải thích khả dĩ" trong report (mục "Khả năng mở rộng của query")
      thành nhận định có số liệu; khuyến nghị **dùng batch ms/query để so sánh**
      thuật toán, p50/p95 chỉ là latency end-to-end của wrapper Python này.
- [x] Trong hình `query_scaling`, thêm chú thích cho 2 ô single-query p50/p95.

### B4. Bộ nhớ theo vector và ngoại suy quy mô (góc nhìn Big Data)

Bundle/vector ở 1M: HNSW ≈ 1.176 B, IVF ≈ 1.041 B, Exact ≈ 1.040 B, LSH ≈ 683 B
(raw float32 128-D = 512 B).

- [ ] Bảng bytes/vector + phân rã ước tính (vector float32/float64, ID, graph/list).
- [x] Ngoại suy tuyến tính RAM cho N = 10M, 100M, 1B và so với RAM máy đo (15,8 GiB)
      → chỉ ra ngưỡng không còn chạy 1 máy được, dẫn tới IVF-PQ / sharding / phân tán.
      Ghi rõ "ước tính, không đo".
- [ ] 1 slide "Khi dữ liệu thật sự Big" dựa trên bảng này — trả lời trước câu hỏi
      vì sao project môn Big Data chạy 1 máy.

### B5. Độ ổn định và nhiễu đo

- [x] Từ `std_seconds/median_seconds` trong metrics.csv: CV median ≈ 10%, max ≈ 48%.
      Bảng/đoạn ngắn: cấu hình nào nhiễu nhất, có ảnh hưởng kết luận không (so với
      khoảng cách giữa method thường là 5–100×).
- [x] Chỉ ra điểm tuning nghịch lý do đo 1 lượt (IVF 10K: nprobe 4 → 1.308 QPS <
      nprobe 16 → 2.522 QPS) → minh họa vì sao evaluation phải lặp 3 lần. Nhóm đưa trường hợp này
      vào phần thảo luận về cách đo.

### B6. Phân tích sâu LSH từ dữ liệu pilot

- [x] Từ `outputs/benchmark_m3/lsh_pilot.json` (13 cấu hình × 1.000 query): vẽ
      recall và candidate fraction theo (L, K, w) → thấy rõ trade-off "recall cao ⇔
      rerank nhiều candidate".
- [x] Kết luận diễn đạt đúng: "LSH p-stable, single-probe, dict Python trong project
      này" chậm hơn Exact vì rerank 20–44% base; nêu multi-probe/native là hướng mở
      (không triển khai).

## C. Cập nhật report và slide (bắt buộc sau B)

- [x] `reports/mini-project/latex/main.tex`: thêm B1 (thay/bổ sung hình Recall–QPS),
      B2, B3, B4, B5 ngắn gọn và mục "Thực nghiệm bổ sung" cho D1–D3 (ghi rõ là run
      khác reference); giữ nguyên các bảng và số reference cũ.
- [x] Sửa phần "Batch và single-query…" và "Biến thiên giữa các quy mô đo" theo B2/B3.
- [x] Biên dịch lại PDF, cập nhật `final_report_latex.zip`, kiểm tra số trong text
      khớp CSV (`M4_VALIDATION.json`) và số trang.
- [x] Cập nhật `README.md` (lệnh chạy `experiments.m4_extra_analysis`); `docs/M4_REPORT_DEMO.md` chưa cần đổi.
- [ ] Slide (M5): dùng hình B1, bảng B2, slide B4; lời thoại theo B3/B6; mọi hình ghi
      nguồn run và "256 evaluation query, 1 luồng CPU".
- [ ] Slide dự phòng Q&A: HNSW 500K hụt 0,90; vì sao p50 cao; vì sao LSH chậm;
      exact float64 vs Faiss float32 (xem D2).

## D. Thực nghiệm bổ sung (chạy mới, tái sử dụng tối đa)

Một script `experiments/supplementary.py`, kết quả ghi `outputs/supplementary/<run>/`
(metrics.csv + manifest: versions, hardware, source SHA, query IDs). **Bổ sung**
run reference, không thay thế; không sửa `exact.py`/`ground_truth.py`.

**Tái sử dụng, không làm lại:** subset + ground truth cache (`src.data`), 256
evaluation query IDs từ `eval_*/job.json`, tham số đã chốt từ `selection.json`,
hàm `select_sample`/`create_index`/`validate_search_result`/`recall_at_k` và
`MemorySampler` từ `experiments/benchmark_worker.py`, điều kiện đo y hệt (1 luồng,
batch 128, warm-up 16, 3 repeat). **Không đo lại** batch QPS/recall/build/RSS của
4 method cũ — dùng số reference. Index cũ đã bị xóa sau đo nên phải build lại
(HNSW 1M ≈ 6 phút); tận dụng lần build đó cho cả D1 và D3.

- [x] **D1. Single-query latency "sạch"** (xác nhận B3 bằng đo trực tiếp):
      đặt `threadpool_limits(1)` + `faiss.omp_set_num_threads(1)` một lần ngoài vòng
      đo, monkeypatch `threadpool_info` trong script (không sửa source). Đo 16 query
      × 3 repeat như cũ cho 4 method × 4 N; kiểm tra ID trùng batch. Báo cáo cạnh
      cột p50 cũ → định lượng được overhead.
- [x] **D2. Baseline Faiss `IndexFlatL2`** (float32, 1 luồng, rerank float64 như
      HNSW/IVF): adapter mới `src/search/faiss_flat.py` + unit test so với
      `ExactSearch`. Đo batch QPS + single (cách D1) ở 4 N, recall phải = 1 (trừ tie).
      Thêm cột "speedup / Faiss Flat" cạnh speedup cũ → tách lợi ích thuật toán khỏi
      lợi ích float32/native.
- [x] **D3. Tách thời gian Faiss thuần vs rerank Python** cho HNSW/IVF (dùng lại
      index đã build ở D1): đo riêng `index.index.search(...)` và tổng
      `index.search(...)` → giải thích các bất thường (HNSW 500K nhanh hơn 100K,
      b < 0 ở B2).
- [ ] **D4 (tùy chọn). Evaluation thêm điểm cho đường cong**: chạy toàn bộ grid
      `ef_search`/`nprobe` đã có trên 256 evaluation query (3 repeat) bằng index
      của D1/D3 → đường Recall–QPS trên evaluation, bổ sung B1 (tuning). Không dùng
      để chọn lại tham số.
- [ ] **D5 (tùy chọn). Độ ổn định**: thêm 1–2 sample seed evaluation ở 1M cho
      Exact/HNSW/IVF → khoảng min–max recall/QPS.
- [x] Unit test cho adapter mới và phần đọc reference; chạy toàn bộ tests (hiện 36).
- [x] Ghi lệnh chạy và cách audit vào `docs/REPRODUCIBILITY.md` và README.

Ước lượng: viết script ½–1 ngày; chạy D1–D3 cho 4 N dưới ~1 giờ máy (Exact 1M
~12 s/lượt batch; HNSW 1M build ~6 phút; IVF 1M ~24 s).

## E. Hành chính và nộp

- [ ] Xác nhận đã nộp proposal trên LMS.
- [ ] Điền phân công 2 thành viên (`TODO_MINI_PROJECT.md` M0 và bảng dưới).
- [ ] Chạy lại trên venv mới: install → tests → `experiments.ann_smoke` →
      `experiments.m4_figures` → `experiments.m4_extra_analysis`.
- [ ] Video 10–15 phút, upload YouTube, kiểm tra link ở tab ẩn danh.
- [ ] Đóng gói (không kèm dữ liệu lớn, `.venv`, `.env`), nộp trước 12/12, lưu xác nhận.

## Lịch nhóm dự kiến

| Ngày | Việc | Phụ trách |
| --- | --- | --- |
| 04–05/12 | Người 1: B1, B2, B3 · Người 2: D1–D3 (script + chạy) | |
| 06/12 | B4, B5, B6; D4/D5 nếu kịp | |
| 07/12 | C – report (gộp kết quả B + D) | |
| 08–09/12 | C – slide, kịch bản, quay video | |
| 10/12 | E – kiểm tra môi trường sạch, upload | |
| 11/12 | Chốt package | |
| 12/12 | Nộp | |
