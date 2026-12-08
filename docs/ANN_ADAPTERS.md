# LSH, HNSW, IVF và giao diện tìm kiếm chung

Nhóm dùng chung giao diện tìm kiếm cho Exact, LSH, HNSW và IVF để đối chiếu kết quả trên cùng dữ liệu. Tài liệu này mô tả các adapter và cách chạy lại bước kiểm tra 10K.

## Chạy kiểm tra subset 10K

Từ repository root, dùng môi trường đã chuẩn bị:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m experiments.ann_smoke
```

Runner kiểm tra đủ Exact/LSH/HNSW/IVF trên cùng subset 10K, với 1.000 query tuning
và 9.000 query evaluation. Nó sử dụng ground truth đã có; nếu chưa có, chạy
`python -m src.data.ground_truth all --sizes 10000` bằng Python trong `.venv` trước.

Cấu hình: `config/ann_smoke_10k.json`. Mọi preset được cố định trước khi đọc kết quả
evaluation; runner không tuning tham số. Lệnh chỉ nhận subset 10K để không vô tình
chạy workload lớn trong bước kiểm tra chức năng.

## Hợp đồng chung

`src/search/common.py` định nghĩa structural `SearchIndex` Protocol. Exact giữ nguyên
implementation để bảo toàn fingerprint ground truth đã xác minh; cả bốn adapter
cùng đáp ứng giao diện dưới đây, được kiểm tra trong tests và runner:

```python
from src.search.registry import create_index

index = create_index("hnsw")  # exact | lsh | hnsw | ivf
index.build(base, config, original_ids=base_ids)
result = index.search(queries, k=10)
```

| Trường | Quy ước |
| --- | --- |
| `local_ids` | Vị trí hàng trong base subset, shape `(Q,k)`, int64 |
| `original_ids` | Original base IDs, cùng shape, int64 |
| `squared_distances` | Squared Euclidean/L2, cùng shape, float64 |
| `candidate_counts` | Chỉ ANN: số ứng viên riêng biệt được rerank cho mỗi query |

- `build` trả chính index; `search` hỗ trợ callback `progress(done,total)` và query rỗng.
- ANN lưu bản sao base float32, đúng dtype SIFT hiện tại; candidate reranking dùng
  phép trừ trực tiếp/tổng bình phương float64. Với dữ liệu float64 khác SIFT, lưu ý
  ANN chuyển sang float32 trước index/rerank, còn Exact giữ float64.
- ID kết quả hợp lệ không trùng. Thứ tự: squared L2, rồi original ID tăng dần.
- Tie-break của ANN áp dụng **trong tập candidate tìm được**, không bảo đảm chọn
  original ID nhỏ nhất trong tất cả vector đồng hạng ngoài candidate set.
- Nếu tìm thiếu k: pad cả hai mảng ID bằng `-1`, distance bằng `+inf`, ở cuối hàng.
  Không dùng `base_ids[-1]` để map sentinel; chỉ map các local ID không âm.
- Recall@k đếm giao tập ID chia cho k; thiếu kết quả vẫn chia k, ID lặp không tăng điểm.
- Không adapter nào âm thầm fallback sang exact khi thiếu ứng viên.
- `validate_search_result` kiểm tra shape, range, mapping, uniqueness, tie ordering,
  padding và tính lại trực tiếp khoảng cách tới mọi neighbor trả về. Recall được
  đánh giá riêng với ground truth; validation đạt không đồng nghĩa recall cao.

## LSH: Euclidean p-stable

Implementation: `src/search/lsh.py`, NumPy, không dùng binary/cosine LSH thay thế L2.

Hash thành phần: `h(x) = floor((a·x + b)/w)` với `a ~ N(0,I)`, `b ~ Uniform(0,w)`.
Ghép K hash thành khóa mỗi bảng, dùng L bảng độc lập. Query tìm đúng một bucket
trong mỗi bảng; lấy hợp ID, loại trùng và rerank toàn bộ hợp ứng viên bằng L2.
Không multi-probe và không giới hạn candidate budget ở phiên bản này.

Preset 10K: L=24, K=4, w=250, seed=42. `candidate_counts` là số vector trong hợp
bucket thực sự được rerank. Chi phí Python dict/set và rerank được tính trong thời
gian search; không thể so implementation này với Faiss rồi kết luận chung về ưu
nhược điểm lý thuyết của các họ thuật toán.

Nguồn thuật toán: [Datar et al., p-stable LSH (2004)](https://research.google/pubs/locality-sensitive-hashing-scheme-based-on-p-stable-distributions/).

## HNSW-Flat

Implementation: Faiss CPU `IndexHNSWFlat(..., METRIC_L2)` trong `src/search/faiss_adapters.py`.
Preset: M=16, efConstruction=100, efSearch=64, rerank_candidates=64, seed=42.

- Insertion theo thứ tự base đầu vào, RNG seed cố định, build/search một luồng.
- Faiss trả `min(N,max(k,rerank_candidates))` ứng viên; adapter rerank bằng float64.
- efSearch thực dùng là `max(configured_ef_search, requested_candidates)`; lưu trong
  metadata. Khi tuning phải tính đến ràng buộc này để không so các cấu hình thực ra giống nhau.
- `candidate_counts` là số ứng viên trả về để rerank, **không phải** số node graph đã duyệt.

## IVF-Flat

Implementation: Faiss CPU `IndexIVFFlat` với `IndexFlatL2` làm coarse quantizer;
không dùng PQ/quantization nén vector. Preset: nlist=100, nprobe=10, training=10.000
base vectors, 20 iterations, rerank_candidates=64, seed=42.

- Training chỉ sample từ base subset bằng seed cố định; không có query trong `build`.
- Lưu local/original training IDs và checksum; tắt subsampling ngầm lần hai bằng
  cách đặt đủ `max_points_per_centroid` cho tập training đã chọn.
- Ghi riêng thời gian train/add, bên cạnh tổng thời gian build adapter.
- Search dò nprobe list, lấy ứng viên Faiss và rerank float64; list quá ít vector
  có thể trả thiếu, khi đó giữ padding minh bạch.
- `candidate_counts` chỉ tính các ứng viên rerank, **không phải** mọi vector đã quét
  trong các inverted lists. Không so trực tiếp số này với candidate count LSH để
  suy ra mức công việc truy vấn.

Nguồn backend: [Faiss indexes](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes),
[tham số tốc độ/độ chính xác](https://github.com/facebookresearch/faiss/wiki/How-to-make-Faiss-run-faster),
[wheel faiss-cpu 1.13.2](https://pypi.org/project/faiss-cpu/1.13.2/).

## Luồng, tính tái lập và output

- `faiss-cpu==1.13.2` đã cài và kiểm tra trên Windows x64 / CPython 3.10.11.
- NumPy BLAS bị giới hạn một luồng; Faiss giới hạn cả OpenMP lẫn BLAS và khôi phục
  trạng thái trước đó khi xong. Không chạy song song các adapter trong cùng process
  vì native thread settings được thay đổi tạm thời.
- Exact/LSH không dùng OpenMP. Metadata của chúng có thể thấy OpenMP=8 do thư viện
  Faiss đã được import; các phép tính của hai adapter này vẫn dùng BLAS=1.
- Test seed repeatability áp dụng cùng version/hardware và một luồng; không tuyên bố
  kết quả index bitwise giống nhau giữa mọi nền tảng hoặc version.

Mỗi run tạo thư mục mới:

```text
outputs/ann_smoke/reference/  # run mới: run-001 hoặc tên --run-name
  summary.json
  exact_tuning.npz / exact_evaluation.npz
  lsh_tuning.npz / lsh_evaluation.npz
  hnsw_tuning.npz / hnsw_evaluation.npz
  ivf_tuning.npz / ivf_evaluation.npz
  ivf_training_ids.npz
outputs/ann_smoke/latest.json
```

Summary gồm config, code hashes, prepared fingerprint, phiên bản, build time,
Recall@10, search time, QPS một lần chạy, candidate statistics, thiếu kết quả,
threadpool runtime và checksum artifact. Raw NPZ được gitignore; summary nhỏ vẫn
có thể đưa vào repository. Run lỗi được ghi trạng thái failed, không cập nhật latest.

## Trạng thái và bước sau

Xem [báo cáo chạy thử 10K](../reports/mini-project/ANN_SMOKE_10K.md).
Đợt smoke này hoàn tất M2 về implementation và kiểm tra chức năng. Các bước M3 sau đó đã được triển khai và đo thực tế; xem [protocol M3](M3_BENCHMARK.md) và [kết quả M3](../reports/mini-project/M3_BENCHMARK.md). Kế hoạch chuyển tiếp từ M2 gồm:

1. Tuning bằng query tuning: grid nhỏ cho LSH (w/K/L), HNSW (efSearch/candidate budget),
   IVF (nprobe/nlist); không chọn tham số từ evaluation recall.
2. Chốt cấu hình trước final evaluation, so tốc độ tại cùng mức recall mục tiêu.
3. Warm-up, lặp query timing, đo index size/peak RAM và chạy nhiều mức N.
4. Nêu rõ evaluation 10K đã được dùng làm smoke check; không tái sử dụng nó làm tập tuning.

LSH preset smoke chưa đạt recall 0,90/0,95. Điều này là kết quả thực nghiệm của
cấu hình, không được che bằng exact fallback hay mô tả thành “benchmark đã đạt”.
