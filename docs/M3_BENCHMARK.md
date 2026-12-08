# M3: tuning, benchmark lặp và đo bộ nhớ

Nhóm ghi lại quy trình tuning, đo lặp và đo bộ nhớ đã dùng cho M3. Khi chạy lại thực nghiệm, nhóm giữ nguyên query split và cấu hình của run để đối chiếu kết quả.

## Chạy từ repository root

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Chỉ đọc tuning split, thử grid LSH nhỏ trên 10K.
.\.venv\Scripts\python.exe -m experiments.lsh_pilot

# Tuning từng N, chốt mọi cấu hình rồi mới evaluation.
.\.venv\Scripts\python.exe -m experiments.benchmark_m3 --run-name reproduce-01

# Tiếp tục một run bị gián đoạn; thay đường dẫn bằng run directory được in ra.
.\.venv\Scripts\python.exe -m experiments.benchmark_m3 --resume outputs/benchmark_m3/reproduce-01

# Audit lại raw results và sinh CSV/report sau khi toàn bộ run hoàn tất.
.\.venv\Scripts\python.exe -m experiments.benchmark_report outputs/benchmark_m3/reference
```

`config/benchmark_m3.json` là cấu hình chính. `outputs/benchmark_m3/latest.json`
chỉ tới run directory hiện hành; `lsh_pilot.json` lưu toàn bộ trial pilot, không chỉ
cấu hình thắng. Resume pilot bổ sung các cấu hình chưa chạy với cùng query IDs và
source adapter; không ghi đè trial cũ đã hoàn tất.

## Protocol đã chọn trước evaluation

| Hạng mục | Thiết kế |
| --- | --- |
| N | 10K, 100K, 500K, 1M |
| k, metric | top-10, squared Euclidean |
| Pilot LSH | Đủ 1.000 tuning queries trên 10K |
| Tuning mỗi N | 256 query lấy từ tuning split với seed cố định |
| Evaluation mỗi N | 256 query lấy từ evaluation split 9.000 query, seed riêng |
| Query IDs | Giống nhau giữa N/method; tuning và evaluation không giao nhau |
| Warm-up | 16 query trước mỗi cấu hình |
| Batch timing | 3 lượt trên cùng 256 query, batch size 128; median/std/min/max |
| Single-query latency | 16 query × 3 lượt, đo từng lời gọi; p50/p95 của 48 mẫu |
| Threads | BLAS 1; Faiss OpenMP 1 |
| Build | Một lần/worker, HNSW/IVF reuse index khi chỉ đổi query parameters |
| Tiến trình | Worker riêng theo method/N; chạy tuần tự |

Số query được chủ động lấy mẫu để chạy đủ 4 quy mô với đo lặp trong ngân sách thời
gian của máy. Nhóm chỉ báo cáo kết quả trên mẫu này, chưa đo đủ 9.000 evaluation queries.
Các chỉ số latency từ 48 mẫu không phải bằng chứng SLA hoặc p99 production.

M2 đã dùng evaluation 10K để smoke check; M3 không dùng các số đó để chọn tham số.
Vì vậy, nhóm không xem evaluation 10K là tập hoàn toàn chưa từng được quan sát. Với mỗi run M3, không
job evaluation nào bắt đầu trước khi `selection.json` chứa mọi lựa chọn của cả 4 N
được ghi; từng worker kiểm tra checksum selection trước khi chạy.

## Tuning và lựa chọn

- LSH: pilot w/K/L trên 10K. Chọn cấu hình nhanh nhất quan sát được thỏa 0,90 và
  0,95; bổ sung một cấu hình ít công việc hơn đạt ít nhất 0,85 trên pilot nếu khác.
  Sau đó kiểm tra lại các ứng viên đó trên tuning split của từng N.
- HNSW: M=16, efConstruction=100; efSearch ∈ {16,32,64,128,256}; rerank 10 candidates
  để efSearch không bị chặn ngầm ở 64 như preset smoke cũ.
- IVF: nlist=max(100,floor(sqrt(N))), training chỉ từ base, tối đa 100K vector;
  nprobe ∈ {4,16,64,128}, cắt ở nlist và loại trùng; rerank 32 candidates.
- Tuning query timing một lượt/cấu hình sau warm-up, nên tiêu chí “nhanh nhất” có
  nhiễu và chỉ áp dụng trong grid nhóm đã khảo sát, chưa bảo đảm tối ưu toàn cục.
- Nếu không cấu hình nào đạt một ngưỡng, lưu rõ `target_met_on_tuning=false` và dùng
  cấu hình recall tốt nhất để ghi nhận giới hạn, không báo như đã đạt ngưỡng.
- Nếu evaluation không đạt ngưỡng dù tuning đạt, bảng so sánh ghi “Không đạt” và
  không điền speedup cho ngưỡng đó; không tuning lại trên evaluation.

LSH vẫn là single-probe p-stable L2, không exact fallback. Candidate rerank được
chia chunk 8.192 vector và giữ top-k từng chunk để không cấp phát delta matrix cho
toàn bộ candidate set. Thay đổi này được kiểm tra với full-sort/exact oracle; không
thay hash family hoặc ground truth. Candidate count LSH là số vector đã rerank,
còn candidate count Faiss không phải toàn bộ số node/list vectors đã quét.

## Timing và kiểm tra

Thời gian query bao gồm candidate generation, native search, Python adapter và
float64 rerank. Data load, build/training, ground-truth generation, validation,
ghi artifact và serialization không nằm trong timer query.

- Mỗi repeat được kiểm tra shape, ID range/mapping, uniqueness, tie order, padding,
  tính lại mọi distance trả về và Recall@10 với cache exact.
- Digest kết quả phải giống giữa các repeat cùng mode/config; Exact phải recall=1.
- Single-query results được kiểm tra riêng; ANN có thể khác batch do đường tính
  native, khi đó lưu agreement/recall riêng, không âm thầm gộp quality của hai mode.
- QPS = Q / median tổng thời gian batch. Amortized batch ms/query không phải latency
  single-query; hai trường được ghi riêng.
- Std dùng NumPy population std trên 3 thời gian lặp; không phải standard error hay
  confidence interval. Chưa lặp build hoặc chạy nhiều random seeds.

## Bộ nhớ và kích thước index

`psutil==7.0.0` sample RSS mỗi 20 ms trong worker, theo phase load/build/warmup/search/
validation/single-query. Lưu baseline sau load, RSS sau build, delta quan sát được,
peak process RSS và Windows peak working set trước serialization.

RSS bao gồm interpreter, input vectors, adapter/index và buffer. Delta sau build chỉ
là mức chênh RSS quan sát được, không phải phép đo chính xác ownership của index.
Sampling có thể bỏ lỡ spike rất ngắn; OS lifetime peak bao gồm các phase trước đó.
Thread sampler có overhead nhỏ, được dùng cùng cách cho mọi worker. Không đo RSS
trong một process giữ lại nhiều method index rồi so trực tiếp.

Để đo disk size, serialize bundle không nén thực vào `tmp/benchmark_serialization`:

- Exact: centered float64 base, norms, origin, original IDs.
- LSH: toàn bộ adapter state (base, projections, offsets, hash tables, ID mapping).
- HNSW/IVF: native Faiss index và base/IDs phục vụ rerank trong adapter.

Ghi bytes và SHA-256 từng file, rồi xóa scratch bằng temporary-directory context.
Đây là **adapter bundle size**, không phải native index size thuần hoặc peak RAM.
Serialization nằm ngoài các phase compute-memory được báo cáo; không giữ nhiều GB
index trên đĩa sau khi chỉ đo kích thước.

Nguồn API: [psutil](https://psutil.readthedocs.io/),
[Faiss index I/O](https://github.com/facebookresearch/faiss/wiki/Index-IO%2C-cloning-and-hyper-parameter-tuning).

## Checkpoint và provenance

```text
outputs/benchmark_m3/reference/  # run mới: run-001 hoặc tên --run-name
  manifest.json            # config, versions, sample IDs, source hashes
  tuning_progress.json
  tune_n<N>_<METHOD>_<I>/  # job.json, result.json, worker.log, result_*.npz
  selection.json           # frozen only after all tuning finishes
  eval_n<N>_<METHOD>_<I>/  # job.json, result.json, raw predictions, timings/memory
  evaluation_progress.json
  summary.json             # only after all evaluation jobs pass
  audit.json
  metrics.csv
  target_comparisons.csv
```

Resume kiểm tra config/source, job checksum và raw result checksum. Job hoàn tất
được dùng lại; job lỗi chạy lại. Không trộn kết quả nếu thay adapter hoặc runner.
I/O checkpoint có retry giới hạn cho file lock tạm thời của Windows/OneDrive;
atomic replace giữ checkpoint hợp lệ cũ nếu thao tác mới chưa thành công.

Run đầu từng gặp file lock khi ghi checkpoint IVF 100K; lỗi này không phải lỗi
thuật toán. Đã bổ sung retry và test giả lập transient lock; lần resume dùng lại
các job hợp lệ. Thay đổi này chỉ ở helper I/O `write_json`, không thay search/config,
ground truth hoặc tiêu chí lựa chọn. Source hashes trong run khóa adapter/runner;
helper I/O không nằm trong bộ hash đó.

## Trạng thái và báo cáo

Sau khi run/audit hoàn tất, xem `reports/mini-project/M3_BENCHMARK.md` cùng metrics CSV.
Nhóm dùng kết quả này để tổng hợp biểu đồ và báo cáo M4. Phạm vi một dataset
và một máy chưa đủ để kết luận cho mọi workload ANN.
