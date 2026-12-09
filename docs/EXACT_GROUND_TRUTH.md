# Exact Search và ground truth cho SIFT1M

Nhóm dùng Exact Search để tính đáp án tham chiếu riêng cho từng subset. Các lệnh và quy ước dưới đây phục vụ việc tạo lại, nạp và kiểm tra ground truth.

## Phạm vi đã triển khai

- `src/search/exact.py`: exhaustive L2 baseline với `build(base, config)` và `search(queries, k)`.
- `src/data/ground_truth.py`: tạo, kiểm tra, cache ground truth riêng cho từng subset.
- `src/metrics.py`: Recall@k theo tập original ID, hỗ trợ kết quả thiếu và ID lặp.
- `config/ground_truth.json`: k = 10, query batch = 128, base chunk = 32.768, BLAS threads = 1.

Mỗi subset được tìm kiếm độc lập trên toàn bộ base vectors thuộc subset đó, cho đủ
10.000 query gốc. Không lấy/lọc published full-set top-100 để tạo ground truth subset.
Query tuning/evaluation tiếp tục dùng split 1.000/9.000 đã lưu trong data pipeline.

## Chạy từ repository root

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Smoke test dữ liệu thật: subset 10K, đủ 10.000 query
.\.venv\Scripts\python.exe -m src.data.ground_truth all --sizes 10000

# Tất cả subset theo config/sift1m.json
.\.venv\Scripts\python.exe -m src.data.ground_truth all

# Tách riêng bước tính và kiểm tra; generate dùng lại cache hợp lệ
.\.venv\Scripts\python.exe -m src.data.ground_truth generate
.\.venv\Scripts\python.exe -m src.data.ground_truth verify
```

Tham số `--config` chọn cấu hình ground truth; `--data-config` chọn cấu hình dữ liệu.
CLI gọi `prepare` để kiểm tra raw và checksum các prepared files trước khi dùng.
Không chạy nhiều tiến trình cùng ghi một cache. Run bị dừng giữa chừng chưa có
manifest được tính lại ở lần chạy sau; các subset đã hoàn tất được giữ và tái sử dụng.

## Thuật toán, khoảng cách và đồng hạng

1. Build tạo bản sao float64 của base vectors, trừ một vector gốc chung để giảm
   cancellation khi dữ liệu có độ dịch lớn, và tính trước squared norms.
2. Với mỗi query batch và base chunk, tính squared L2 bằng phép nhân ma trận BLAS:
   `||q||² + ||x||² - 2 q·x`.
3. Lấy top-k của chunk và gộp vào top-k hiện có. Khi partition cắt ngang một nhóm
   đồng hạng, xét đầy đủ các phần tử ở ngưỡng rồi chọn theo original ID.
4. Thứ tự kết quả: squared L2 tăng dần, tiếp theo original base ID tăng dần.

Tìm kiếm exhaustive trong số học float64 không phải bảo đảm arbitrary precision cho
mọi dữ liệu thực. Runner SIFT kiểm tra tọa độ nguyên trong [0,255], dimension <=1024;
các giá trị/intermediate dùng cho dữ liệu này nằm trong miền integer biểu diễn chính
xác của float64. Dữ liệu ngoài điều kiện này bị runner từ chối để tránh tuyên bố sai
về ground truth. Adapter ExactSearch vẫn nhận dữ liệu thực finite với giới hạn số học
floating point thông thường.

API trả `squared_distances`, không lấy căn trong search. Khi so với `fullset_distances.npy`
(Euclidean L2 float32), lấy căn squared distances. Nhóm quy đổi về cùng đơn vị trước khi đối chiếu.

Tham khảo API nền tảng:
[NumPy partition](https://numpy.org/doc/2.2/reference/generated/numpy.partition.html)
không bảo đảm thứ tự các phần tử đồng hạng; code bổ sung tie-breaking rõ ràng.
[threadpoolctl](https://github.com/joblib/threadpoolctl) được dùng để áp số luồng BLAS
trong search; trạng thái threadpool thực tế được ghi vào manifest.

## Bộ nhớ và chi phí

Không tạo ma trận 10.000 × 1.000.000. Distance block lớn nhất theo cấu hình hiện tại
là 128 × 32.768 × 8 bytes = 32 MiB. Partition có thêm bản sao cùng kích thước,
ngoài các buffer BLAS và mảng top-k nhỏ.

Base float64 có thể chiếm khoảng 1,024 GB ở N=1M, bên cạnh raw/memory map, bản sao
float32 tạm khi build và các buffer khác. Ước lượng base ở đây khác với distance workspace 32 MiB nêu trên; tổng RSS còn gồm các phần bộ nhớ khác. Chưa đo peak RAM trong đợt ground-truth này.

Manifest ghi build time và ground-truth search time. Đây là thời gian một lần tạo
ground truth, chưa warm-up/lặp đo theo quy trình benchmark; không dùng làm bảng kết
luận tốc độ Exact vs ANN. Thời gian chuẩn bị ground truth phải nằm ngoài query time
của ANN trong các thực nghiệm tiếp theo.

## Cache và quy ước ID

```text
data/ground_truth/sift1m/n<SIZE>/<fingerprint>/
  topk.npz
  manifest.json
  verification.json
outputs/ground_truth/
  verification_summary.json
```

`topk.npz` lưu:

| Mảng | Ý nghĩa |
| --- | --- |
| `local_ids` | Vị trí hàng trong base subset đã sort original IDs |
| `original_ids` | ID hàng trong full base gốc |
| `squared_distances` | Squared L2 float64 |
| `query_ids` | Hàng query gốc; cache toàn bộ lưu thứ tự 0..9999 |

Fingerprint gồm preparation/source hashes, subset ID hash, query hash, k, metric,
tie policy, batch/chunk, threads, phiên bản thư viện và hash source code exact/generator.
Đổi k, subset, dữ liệu hoặc code sẽ tạo cache khác. Manifest ghi cuối cùng, checksum
kết quả được kiểm tra trước khi sử dụng. Cache bị sửa/hỏng sẽ báo lỗi.

Prepared manifest cũ ghi `subset_ground_truth: not computed` mô tả riêng artifact
chuẩn bị dữ liệu tại thời điểm tạo; không sửa ngược artifact đó. Trạng thái ground
truth hiện hành nằm trong các manifest và verification của bước này.

`verification_summary.json` phản ánh các subset được kiểm tra trong lần CLI gần nhất;
nếu chạy `--sizes 10000`, summary chỉ bao gồm subset đó. Cache/verification của các
subset khác vẫn còn, không bị xóa.

## Dùng ground truth trong benchmark

```python
from src.data.sift1m import ROOT, load_config, load_subset, prepare
from src.data.ground_truth import read_settings, load_ground_truth
from src.search.exact import ExactSearch
from src.metrics import recall_at_k

prepared = prepare(load_config(ROOT / "config/sift1m.json"))
settings = read_settings(ROOT / "config/ground_truth.json")
data = load_subset(prepared, 10000, "evaluation")
truth = load_ground_truth(prepared, 10000, settings, "evaluation")
index = ExactSearch().build(data["base"], settings, original_ids=data["base_ids"])
prediction = index.search(data["queries"], settings["k"])
score = recall_at_k(prediction["original_ids"], truth["original_ids"], settings["k"])
```

Loader ground truth trả đúng thứ tự query của `load_subset`. Nếu ANN trả local IDs,
chuyển qua `data['base_ids'][local_ids]` trước khi tính recall; xử lý sentinel thiếu
neighbor trước phép indexing để tránh `-1` trỏ nhầm vào phần tử cuối.
Recall theo canonical IDs có thể phạt lựa chọn đồng hạng khác; khi phân tích ANN,
cần nêu quy ước này. Kiểm tra published full-set bên dưới xử lý riêng đồng hạng.

## Kiểm tra tính đúng

- Unit tests: đáp án brute-force bằng phép trừ trực tiếp và full sort; nhiều kích
  thước chunk/batch; k=1/k=N; dữ liệu trùng và tie ở ranh giới chunk; ID gốc không
  theo thứ tự; dữ liệu dịch lớn; input không hợp lệ; thread limit; recall thiếu/trùng;
  cache invalidation/corruption và split alignment.
- Mỗi subset thật: validate shape, ID range, uniqueness, mapping, khoảng cách tăng
  dần và tie policy cho đủ 10.000 query.
- Mỗi subset thật: 12 query lấy mẫu cố định được vét cạn độc lập bằng phép trừ
  vector, bình phương, cộng và full sort (không dùng BLAS identity/partition merge).
- Mỗi subset thật: tính lại khoảng cách trực tiếp tới mọi neighbor trả về của đủ
  10.000 query. Bước này kiểm tra distance; tính tối ưu top-k được kiểm tra bởi
  oracle mẫu và published full-set, không gọi đây là hai lần vét cạn toàn bộ subset.
- Full-set 1M: so với published top-10 trên cả 10.000 query; kiểm tra ranked
  distances, strict ID Recall@10, và xác minh mọi khác biệt ID ở ranh giới là tie
  có squared distance bằng nhau. Khác biệt không phải tie làm verification thất bại.

Các số liệu chạy thực tế và fingerprint được lưu trong
`outputs/ground_truth/verification_summary.json` và report của đợt triển khai.
