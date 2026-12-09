# Môi trường và pipeline SIFT1M

Nhóm chuẩn bị SIFT1M theo quy trình dưới đây để các lần chạy lại dùng cùng dữ liệu, subset và query split.

## Phạm vi

Ở giai đoạn dữ liệu, nhóm thiết lập môi trường Python, tải SIFT1M, kiểm tra schema/nội dung,
chuẩn hóa float32, tạo subset lồng nhau và tách query tuning/evaluation.
Exact ground truth subset được triển khai ở bước riêng, xem
[Exact Search và ground truth](EXACT_GROUND_TRUTH.md). Các adapter ANN đã có
[hướng dẫn riêng](ANN_ADAPTERS.md); benchmark so sánh đầy đủ được mô tả tại [M3](M3_BENCHMARK.md).

## 1. Môi trường

Chạy các lệnh từ thư mục gốc repository:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`requirement.txt` pin NumPy 2.2.6 và h5py 3.14.0 cho giai đoạn dữ liệu;
threadpoolctl 3.6.0 được bổ sung cho bước Exact Search;
test dùng unittest có sẵn trong Python. Python mục tiêu: 3.10, Windows x64.
Không cần sửa execution policy hoặc activate PowerShell environment.
Linux/macOS dùng `.venv/bin/python` thay `.venv\Scripts\python.exe`.

Nhóm đối chiếu phiên bản thư viện với các trang phát hành:
[NumPy](https://pypi.org/project/numpy/2.2.6/) và
[h5py](https://pypi.org/project/h5py/3.14.0/).
Đây là các phiên bản nhóm dùng cho môi trường đã chạy, không nhất thiết là bản mới nhất.

## 2. Chạy pipeline

```powershell
# Tải + validate + chuẩn bị dữ liệu
.\.venv\Scripts\python.exe -m src.data.sift1m all

# Hoặc từng bước riêng
.\.venv\Scripts\python.exe -m src.data.sift1m download
.\.venv\Scripts\python.exe -m src.data.sift1m validate
.\.venv\Scripts\python.exe -m src.data.sift1m prepare
```

Thêm `--config config/sift1m.json` để chọn cấu hình khác.
Đường dẫn raw/processed bên trong config luôn tính từ repository root.

Nguồn chính thức dùng trong pipeline:
[ANN-Benchmarks datasets](https://github.com/erikbern/ann-benchmarks#data-sets),
[mã nguồn lấy dataset](https://github.com/erikbern/ann-benchmarks/blob/main/ann_benchmarks/datasets.py),
[SIFT HDF5](https://ann-benchmarks.com/sift-128-euclidean.hdf5).

Download dùng HTTPS, ghi `.part`, kiểm tra kích thước HTTP nếu có và validate
HDF5 trước khi đổi tên. Khi tải lỗi, file tạm bị xóa; chạy lại sẽ tải từ đầu,
chưa hỗ trợ resume. File raw có sẵn được kiểm tra lại, không tự tải đè.
Không chạy hai tiến trình pipeline cùng ghi vào một cấu hình/thư mục.

## 3. Validation và provenance

Schema yêu cầu:

| Mảng HDF5 | Kích thước | Ý nghĩa |
| --- | --- | --- |
| `train` | 1.000.000 × 128 | Base/database vectors; không phải tập query tuning |
| `test` | 10.000 × 128 | Query vectors |
| `neighbors` | 10.000 × 100 | Original base IDs của top-100 full-set |
| `distances` | 10.000 × 100 | Khoảng cách Euclidean full-set tương ứng |

Kiểm tra metric `euclidean`, shape, numeric dtype, toàn bộ giá trị finite,
neighbor ID nguyên/đúng phạm vi/không trùng trong mỗi hàng và distance không âm,
tăng không giảm. Đọc theo chunk 8.192 hàng, không cấp phát ma trận pairwise distance.
Đây là kiểm tra cấu trúc/nội dung, chưa đối chiếu tính chính xác toán học của mọi
ground-truth neighbor bằng exact search.

Raw manifest lưu URL, thời điểm tải UTC, SHA-256, số byte, shape và dtype.
`expected_sha256: null` nghĩa là chưa có checksum độc lập từ nhà phát hành;
Nhóm tự tính SHA-256 để truy nguyên và phát hiện thay đổi; nhóm chưa đối chiếu
với checksum chính thức của nhà phát hành. Có thể điền checksum đáng tin cậy vào config.

## 4. Subsets và query split

- Seed base = 42, generator PCG64; lấy prefix của cùng permutation cho
  N = 10K, 100K, 500K, 1M, rồi sort original IDs để đọc hiệu quả.
- Tính lồng nhau là theo tập ID; thứ tự hàng của subset nhỏ không nhất thiết là
  prefix của subset lớn sau khi sort.
- Query dùng generator riêng seed = 43: 1.000 query tuning, 9.000 query evaluation,
  không giao nhau và bao phủ đủ 10.000 query.
- Tất cả phương pháp dùng chung các file ID; không lấy lại sample riêng mỗi run.
- Không chuẩn hóa hay đổi metric của vector. Lưu vector float32 và ID int64.
- Config còn có `search_k=10`, `num_threads=1`, `query_batch_size=128` cho giai đoạn
  benchmark sau; pipeline dữ liệu chưa thực thi search. Bước ground truth dùng
  cấu hình riêng `config/ground_truth.json` và thực sự áp BLAS thread limit.

## 5. Output và cách dùng loader

```text
data/raw/
  sift-128-euclidean.hdf5
  sift-128-euclidean.manifest.json
data/processed/sift1m/<fingerprint>/
  manifest.json
  base.npy
  queries.npy
  base_ids_10000.npy
  base_ids_100000.npy
  base_ids_500000.npy
  base_ids_1000000.npy
  tuning_query_ids.npy
  evaluation_query_ids.npy
  fullset_neighbors.npy
  fullset_distances.npy
```

Fingerprint phụ thuộc SHA-256 raw, config, schema version và NumPy version.
Manifest được ghi cuối cùng để đánh dấu preparation hoàn tất và chứa checksum
từng output. Chạy `prepare` lại kiểm tra checksum trước khi dùng cache; thay đổi
recipe (raw checksum, config, schema version, NumPy hoặc output dtype) tạo thư mục mới. Code hiện không hash file source Python vào fingerprint preparation. Nếu output bị sửa/hỏng, pipeline báo lỗi để kiểm tra,
không âm thầm chấp nhận. Bản preparation dở chưa có manifest sẽ được tạo lại.

```python
from src.data.sift1m import load_subset

# Thay <fingerprint> bằng thư mục mà lệnh prepare in ra.
data = load_subset("data/processed/sift1m/<fingerprint>", 10000, "evaluation")
base = data["base"]
queries = data["queries"]
# Nếu index trả local row ID, đổi sang original base ID bằng:
# global_ids = data["base_ids"][local_ids]
```

Loader memory-map base/query rồi copy subset được yêu cầu vào RAM. Full base
float32 chiếm khoảng 512 MB, chưa gồm overhead. Dự trù ít nhất 2 GB đĩa cho raw
và một bản prepared, thêm dung lượng nếu giữ nhiều fingerprint. Loader kiểm tra
manifest tồn tại; chạy `prepare` trước khi benchmark để xác minh checksum cache.

**Không dùng `fullset_neighbors.npy` làm ground truth cho N < 1M.** Data loader
không trả ground truth subset; dùng `src.data.ground_truth` để tính/nạp exact top-k
trên chính tập base được chọn, với ID mapping, tie-breaking và fingerprint riêng.

## 6. Kiểm tra tự động

Tests dùng HDF5 tổng hợp nhỏ, chạy offline, kiểm tra các tình huống:

- subset lồng nhau, query split rời nhau, ID mapping và tái lập với seed;
- từ chối NaN, checksum sai và ground-truth ID ngoài phạm vi;
- phát hiện cache bị thay đổi;
- tải thành công và dùng lại raw đã kiểm tra;
- tải thiếu không được công nhận là file raw hoàn chỉnh.

Các tests này không thay thế kiểm tra pipeline trên SIFT1M thật.

## 7. Kết quả chạy thực tế ngày 01/12/2026

- Python 3.10.11, NumPy 2.2.6, h5py 3.14.0; `pip check` đạt.
- 6 unit tests đạt; đã chạy `all` thành công trên nguồn SIFT1M thật.
- Raw: 525.128.288 bytes, SHA-256 tự tính:
  `dd6f0a6ed6b7ebb8934680f861a33ed01ff33991eaee4fd60914d854a0ca5984`.
- Dữ liệu nguồn: train/test/distances float32, neighbors int32; shape đúng bảng trên.
- Bản prepared: `data/processed/sift1m/be6d181e6a66946f/`.
- Chạy lại `prepare` xác minh checksum cache thành công.
- Kiểm tra dữ liệu thật: bốn tập ID có đúng kích thước và lồng nhau; tuning/evaluation
  không giao nhau và phủ đủ 10.000 query; loader 10K trả đúng vector theo original ID.
- Đây là kết quả riêng của giai đoạn data pipeline; kết quả benchmark triển khai sau đó nằm trong [báo cáo M3](../reports/mini-project/M3_BENCHMARK.md).
