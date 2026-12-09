# Tìm kiếm tương tự trên SIFT1M: Exact Search và ANN

**CO5135 — Big Data · Scalable Similarity Search for High-Dimensional Big Data**

| Thành viên | Mã số học viên |
| --- | --- |
| Đinh Trương Tuệ Linh | 2570441 |
| Đinh Thị Thu Thủy | 2570508 |

Nhóm dùng kho mã này để triển khai và chạy lại Exact Search, LSH, HNSW và IVF,
đối chiếu kết quả, rồi tổng hợp các đánh đổi giữa độ chính xác, tốc độ và tài nguyên.
Đây là bài tái lập thực nghiệm các phương pháp đã công bố trong điều kiện của nhóm;
thiết lập được điều chỉnh cho phạm vi môn học, chưa tái lập nguyên vẹn một bài báo cụ thể.

| Bắt đầu ở đâu? | Tài liệu / lệnh |
| --- | --- |
| Xem kết quả thực nghiệm và phân tích | [Kết quả M3](reports/mini-project/M3_BENCHMARK.md), [ Phân tích bổ sung](reports/mini-project/EXTRA_ANALYSIS.md) |
| Đọc báo cáo mini-project | [Báo cáo của Mini Project](reports/mini-project/latex/main.pdf) |
| Kiểm tra hoặc chạy lại kết quả | [Hướng dẫn tái lập](docs/REPRODUCIBILITY.md), [protocol benchmark](docs/M3_BENCHMARK.md) |
| Chuẩn bị slide mini-project | [Outline và kịch bản](reports/mini-project/SLIDE_OUTLINE_SCRIPT_REVIEW.md) |
| Đọc phần seminar | [Tài liệu seminar](reports/seminar/README.md), [reading matrix](docs/seminar/reading-matrix.md) |
| Theo dõi phần việc còn lại | [TODO mini-project](docs/TODO_MINI_PROJECT.md), [TODO seminar](docs/TODO_SEMINAR.md) |
| Kiểm tra code nhanh sau cài đặt | `python -m unittest discover -s tests -v` (dùng Python trong môi trường đã cài dependencies) |


## 1. Kết quả nổi bật

Trên **1 triệu vector**, các cấu hình ANN chọn cho ngưỡng recall tối thiểu **0,95**
cho kết quả dưới đây. Đây là run reference, dùng cùng mẫu **256 query evaluation**;
QPS tính từ median thời gian của **3 lượt đo batch** sau warm-up.

| Phương pháp | Recall@10 | QPS | Build (s) | Peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Exact — NumPy float64 | 1.00000 | 22.12 | 2.05 | 1653.7 |
| LSH — p-stable single-probe | 0.96016 | 2.25 | 111.92 | 1426.2 |
| HNSW — Faiss | 0.96328 | 2815.97 | 360.51 | 1743.9 |
| IVF-Flat — Faiss | 0.99453 | 227.38 | 24.01 | 1732.0 |

Nguồn: [bảng số liệu của report](reports/mini-project/latex/generated/metrics_table.tex)
và [phân tích M3](reports/mini-project/M3_BENCHMARK.md).
Build đo một lần; RSS là bộ nhớ toàn process, không phải kích thước index riêng.

- **HNSW có throughput cao ở 1M**, đổi lại thời gian build và bộ nhớ lớn.
  Mức tăng tốc khoảng 127 lần lấy Exact NumPy float64 làm mốc. Trong run bổ sung,
  so với baseline vét cạn Faiss float32, HNSW 1M nhanh hơn khoảng 20 lần.
- **IVF-Flat build nhanh hơn HNSW**, nhưng throughput thấp hơn tại các cấu hình
  này. Recall thực tế của hai phương pháp khác nhau; nhóm so sánh theo ngưỡng
  tối thiểu, không phải tại cùng một giá trị recall chính xác.
- **LSH tăng recall sau tuning nhưng vẫn chậm hơn Exact**. Kết quả gắn với cách
  cài đặt single-probe bằng Python và lượng candidate lớn trong thực nghiệm của
  nhóm, không đại diện cho mọi biến thể LSH.

Ở 10K, Exact vẫn có throughput cạnh tranh. Nhóm phân tích riêng batch throughput,
single-query latency và chi phí build trong [report](reports/mini-project/latex/main.pdf).
Run bổ sung chạy trên máy khác, nên các tỷ lệ tốc độ được đối chiếu **trong cùng run**.

## 2. Bài toán và phạm vi

Với mỗi query, nhóm tìm **10 vector gần nhất theo khoảng cách L2** trên SIFT1M.
Các tập base 10K, 100K, 500K và 1M có ID lồng nhau, giữ nguyên 128 chiều.
Nhóm tính ground truth riêng cho từng subset để đánh giá các phương pháp ANN.

Ba câu hỏi dẫn dắt phần thực nghiệm:

1. Khi tăng số vector, Exact và ANN thay đổi recall, throughput như thế nào?
2. Để đạt ngưỡng recall 0,90 hoặc 0,95, mỗi phương pháp đánh đổi bao nhiêu
   thời gian xây chỉ mục và bộ nhớ?
3. Kiểu dữ liệu, thư viện và wrapper ảnh hưởng thế nào đến kết quả so sánh?

| Phần của project | Nội dung nhóm thực hiện |
| --- | --- |
| Mini-project | Triển khai code, chuẩn bị SIFT1M, tính ground truth, tuning, benchmark và phân tích số đo |
| Seminar | Tổng hợp các hướng tìm kiếm tương tự ở quy mô lớn từ tài liệu; dùng kết quả mini-project làm minh họa có giới hạn |

Nhóm khảo sát trên CPU, một dataset và workload tĩnh. Kết quả chưa bao phủ GPU,
hệ thống phân tán, cập nhật index hay tác động của việc thay đổi số chiều.
Phạm vi ban đầu nằm trong [proposal](0_mini_project_proposal.pdf).


## 3. Thiết kế thực nghiệm và cách đối chiếu

Nhóm tách 10.000 query thành **1.000 tuning** và **9.000 evaluation** không giao nhau.
Ground truth exact top-10 được tính cho toàn bộ query trên từng subset; benchmark M3
dùng mẫu 256 query evaluation cố định, không đo toàn bộ 9.000 query.

| Bước | Cách nhóm thực hiện |
| --- | --- |
| Chuẩn bị dữ liệu | Kiểm tra shape, dtype, ID, checksum và quan hệ lồng nhau của các subset |
| Ground truth | Tính exact top-10 riêng cho từng subset; kiểm tra bằng phép tính trực tiếp và đối chiếu khoảng cách |
| Tuning | Pilot LSH trước, sau đó tuning theo từng quy mô; khóa cấu hình trước evaluation |
| Đo hiệu năng | Warm-up, 3 lượt đo batch; đo single-query riêng; build và bộ nhớ trong worker riêng |
| Hậu kiểm | Nạp raw predictions, kiểm tra checksum/query ID/khoảng cách và tính lại recall cho 22 cấu hình evaluation |
| Tổng hợp | Sinh bảng và biểu đồ từ kết quả đã hậu kiểm, lưu thông tin truy nguyên đầu vào/đầu ra |

Việc hậu kiểm xác nhận tính nhất quán của dữ liệu đã lưu; chạy lại trên máy khác
có thể cho thời gian và lựa chọn tham số khác. Quy trình chi tiết ở
[protocol M3](docs/M3_BENCHMARK.md).

## 4. Cấu trúc kho mã

| Thư mục / file | Nội dung |
| --- | --- |
| `src/` | Data loader, ground truth, các search adapter và metrics |
| `config/` | Cấu hình dữ liệu, thuật toán và benchmark |
| `experiments/` | Entry point chạy thử, tuning, benchmark, hậu kiểm và tổng hợp report |
| `tests/` | Kiểm tra code và tính đúng |
| `data/` | Dữ liệu tải về, dữ liệu xử lý và cache |
| `outputs/` | Kết quả từng run, metadata và raw predictions |
| `reports/mini-project/` | Báo cáo kết quả, nguồn LaTeX và sản phẩm mini-project |
| `reports/seminar/` | Outline, slide và tài liệu tổng quan seminar |
| `docs/` | Hướng dẫn chạy, kế hoạch và ghi chép phân tích |
| `requirement.txt` | Phiên bản các thư viện Python |

## 5. Cài đặt và chạy lại

### Chuẩn bị môi trường và dữ liệu

Python 3.10 (đã chọn cho môi trường Windows của dự án). Chạy từ thư mục gốc:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.data.sift1m all
```

Không cần activate môi trường. Xem [hướng dẫn pipeline](docs/DATA_PIPELINE.md),
[TODO mini-project](docs/TODO_MINI_PROJECT.md) và [TODO seminar](docs/TODO_SEMINAR.md).

### Cấu hình đường dẫn khi chuyển máy

Khi cần cấu hình riêng, sao chép `.env.example` thành `.env`. `PROJECT_ROOT=.`
tự dùng checkout hiện tại; có thể đặt đường dẫn thực trong `.env` (đã gitignore).
Nhóm loại `.env`, `.venv` và `tmp` khỏi gói source chia sẻ.
Code tự tìm repo nếu không có `.env`; biến môi trường có ưu tiên hơn file.
JSON lưu đường dẫn tương đối dạng `data/...`, `outputs/...` với dấu `/`;
log che root máy bằng placeholder. `.env` không bắt buộc khi dùng cấu trúc mặc định.
Xem [quy ước đường dẫn và kiểm tra trước khi chia sẻ](docs/LOCAL_PATHS.md).

### Exact Search và ground truth

```powershell
.\.venv\Scripts\python.exe -m src.data.ground_truth all
```

Tính exact top-10 riêng cho từng subset, kiểm tra và dùng lại cache hợp lệ.
Xem [hướng dẫn Exact Search](docs/EXACT_GROUND_TRUTH.md).

### Kiểm tra các adapter trên 10K

```powershell
.\.venv\Scripts\python.exe -m experiments.ann_smoke
```

Chạy cả bốn adapter cùng giao diện trên subset 10K, lưu recall, kiểm tra output và
raw results. Xem [hướng dẫn ANN](docs/ANN_ADAPTERS.md) và
[báo cáo chạy thử](reports/mini-project/ANN_SMOKE_10K.md).

### Tuning và benchmark

```powershell
.\.venv\Scripts\python.exe -m experiments.lsh_pilot
.\.venv\Scripts\python.exe -m experiments.benchmark_m3
```

Nhóm tuning riêng, khóa tham số rồi benchmark 10K/100K/500K/1M với query sample cố
định, warm-up, 3 lần đo, single-query latency, RSS và adapter bundle size.
Xem [protocol và cách resume/audit](docs/M3_BENCHMARK.md) và
[kết quả M3 đã audit](reports/mini-project/M3_BENCHMARK.md). Run ngày 02/12/2026
đã hoàn tất cả bốn quy mô, dùng mẫu 256 evaluation queries và 3 lượt đo query;
Nhóm đã hậu kiểm benchmark; hướng dẫn tái tạo báo cáo nằm bên dưới.

### Đối chiếu kết quả đã lưu

Nhóm lưu kết quả dùng trong báo cáo ở `outputs/benchmark_m3/reference/` và
`outputs/ann_smoke/reference/`. Mở `reports/mini-project/M3_BENCHMARK.md` hoặc
`outputs/benchmark_m3/reference/metrics.csv` để xem số liệu mà không cần chạy code.
Xem [hướng dẫn tái lập](docs/REPRODUCIBILITY.md) để audit raw predictions hoặc đo lại.
Run mới mặc định tên `run-001`, `run-002`, ...; dùng `--run-name reproduce-01`
để đặt tên riêng. Thời gian UTC chỉ là metadata, không còn là tên thư mục.

## 6. Báo cáo LaTeX và demo

Nguồn M4 nằm tại [main.tex](reports/mini-project/latex/main.tex). Lệnh build tạo
`reports/mini-project/latex/main.pdf` PDF biên dịch trực tiếp từ thư mục LaTeX nằm ở [latex/main.pdf](reports/mini-project/latex/main.pdf).

```powershell
.\.venv\Scripts\python.exe -m experiments.m4_figures
.\.venv\Scripts\python.exe -m experiments.build_report
.\.venv\Scripts\python.exe -m experiments.demo_results --size 10000
```

Biểu đồ PGFPlots được sinh từ reference đã audit. Nếu chỉ cần biên dịch PDF,
dùng toàn bộ thư mục LaTeX, gồm `main.tex`, `hcmut-bigdata.sty`, `images/`
và `generated/`, không cần chạy lại dataset/benchmark.
Xem [hướng dẫn LaTeX](reports/mini-project/latex/README.md) và
[demo cache](docs/M4_REPORT_DEMO.md). M5 còn phần hoàn thiện slide/video và nộp bài, theo trạng thái trong TODO.
Demo phát lại kết quả đã lưu, không phải đo tốc độ live.

### Phân tích và thực nghiệm bổ sung

```powershell
.\.venv\Scripts\python.exe -m experiments.m4_extra_analysis   # tổng hợp reference và kết quả bổ sung đã lưu
.\.venv\Scripts\python.exe -m experiments.supplementary --run-name supp-02  # tên mới, chưa tồn tại
```

Phân tích thêm từ kết quả đã audit (đường Recall–QPS đầy đủ, scaling theo N, bộ nhớ
và ngoại suy, độ ổn định, LSH pilot) và run bổ sung `outputs/supplementary/supp-01`
(baseline Faiss Flat, single-query bỏ overhead, tách Faiss/rerank). Phần này đã được tổng hợp vào Mục 7 của report.
Để tái tạo đầy đủ bảng bổ sung, cần có kết quả đo tương ứng trước khi tổng hợp. Xem [EXTRA_ANALYSIS.md](reports/mini-project/EXTRA_ANALYSIS.md),
[review](docs/MINI_PROJECT_REVIEW.md) và [TODO cải thiện](docs/TODO_IMPROVE_MINI_PROJECT.md).

`supplementary` mặc định dùng tên `supp-01`, không tự tăng như M3; nhóm chọn tên
chưa tồn tại cho lần đo mới. Sau khi đo, chạy lại `m4_extra_analysis` để tổng hợp
run mà `outputs/supplementary/latest.json` đang trỏ tới. Lệnh này ghi đè báo cáo
Markdown và bảng bổ sung, nên phần diễn giải LaTeX cần được đối chiếu lại nếu đổi run.

## 7. Seminar và phần trình bày

Seminar mở rộng góc nhìn từ các thuật toán đã chạy sang những hướng tìm kiếm tương
tự ở quy mô lớn. Nhóm phân biệt nhận định tổng hợp từ tài liệu với số đo mini-project.

- [Thư mục seminar](reports/seminar/README.md): bản nháp slide, tài liệu và cách biên dịch.
- [Reading matrix](docs/seminar/reading-matrix.md): nguồn tham khảo và tình trạng đối chiếu.
- [Kế hoạch seminar](docs/TODO_SEMINAR.md): phạm vi, phân công dự kiến và phần việc còn lại.
- [Kịch bản mini-project](reports/mini-project/SLIDE_OUTLINE_SCRIPT_REVIEW.md): outline và lời dẫn để nhóm thống nhất trước khi làm slide.

Nhóm theo dõi riêng việc hoàn thiện slide, quay video, đóng gói và nộp bài trong
[TODO mini-project](docs/TODO_MINI_PROJECT.md).
