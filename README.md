# CO5135_Big-Data_Project

Nhóm thực hiện bài thực nghiệm tái lập các phương pháp tìm kiếm tương tự trên SIFT1M, rồi tổng hợp kết quả trong báo cáo. README này trình bày cách chuẩn bị môi trường, chạy lại code và đối chiếu kết quả của nhóm.

Scalable Similarity Search for High-Dimensional Big Data: Exact vs. ANN.

## Cấu hình đường dẫn riêng

Khi cần cấu hình riêng, sao chép `.env.example` thành `.env`. `PROJECT_ROOT=.`
tự dùng checkout hiện tại; có thể đặt đường dẫn thực trong `.env` (đã gitignore).
Nhóm loại `.env`, `.venv` và `tmp` khỏi gói source chia sẻ.
Code tự tìm repo nếu không có `.env`; biến môi trường có ưu tiên hơn file.
JSON lưu đường dẫn tương đối dạng `data/...`, `outputs/...` với dấu `/`;
log che root máy bằng placeholder. `.env` không bắt buộc khi dùng cấu trúc mặc định.
Xem [quy ước đường dẫn và kiểm tra trước khi chia sẻ](docs/LOCAL_PATHS.md).

## Setup và dữ liệu SIFT1M

Python 3.10 (đã chọn cho môi trường Windows của dự án). Chạy từ thư mục gốc:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.data.sift1m all
```

Không cần activate môi trường. Xem [hướng dẫn pipeline](docs/DATA_PIPELINE.md),
[TODO mini-project](docs/TODO_MINI_PROJECT.md) và [TODO seminar](docs/TODO_SEMINAR.md).

## Exact Search và ground truth

```powershell
.\.venv\Scripts\python.exe -m src.data.ground_truth all
```

Tính exact top-10 riêng cho từng subset, kiểm tra và dùng lại cache hợp lệ.
Xem [hướng dẫn Exact Search](docs/EXACT_GROUND_TRUTH.md).

## LSH, HNSW, IVF: kiểm tra 10K

```powershell
.\.venv\Scripts\python.exe -m experiments.ann_smoke
```

Chạy cả bốn adapter cùng giao diện trên subset 10K, lưu recall, kiểm tra output và
raw results. Xem [hướng dẫn ANN](docs/ANN_ADAPTERS.md) và
[báo cáo chạy thử](reports/mini-project/ANN_SMOKE_10K.md).
## Tuning và benchmark M3

```powershell
.\.venv\Scripts\python.exe -m experiments.lsh_pilot
.\.venv\Scripts\python.exe -m experiments.benchmark_m3
```

Nhóm tuning riêng, khóa tham số rồi benchmark 10K/100K/500K/1M với query sample cố
định, warm-up, 3 lần đo, single-query latency, RSS và adapter bundle size.
Xem [protocol và cách resume/audit](docs/M3_BENCHMARK.md) và
[kết quả M3 đã audit](reports/mini-project/M3_BENCHMARK.md). Run ngày 02/12/2026
đã hoàn tất cả bốn quy mô, dùng mẫu 256 evaluation queries và 3 lượt đo query;
Nhóm đã hậu kiểm benchmark; báo cáo M4 và hướng dẫn tái tạo nằm bên dưới.

## Báo cáo M4 bằng LaTeX

Nhóm đã hoàn tất M4: [PDF 13 trang](reports/mini-project/final_report.pdf),
[source LaTeX](reports/mini-project/latex/main.tex) và
[gói Overleaf](reports/mini-project/final_report_latex.zip).

```powershell
.\.venv\Scripts\python.exe -m experiments.m4_figures
.\.venv\Scripts\python.exe -m experiments.build_report
.\.venv\Scripts\python.exe -m experiments.demo_results --size 10000
```

Biểu đồ PGFPlots được sinh từ reference đã audit. Nếu chỉ cần biên dịch PDF,
dùng source LaTeX và các file generated có sẵn, không cần chạy lại dataset/benchmark.
Xem [hướng dẫn LaTeX](reports/mini-project/latex/README.md) và
[demo cache](docs/M4_REPORT_DEMO.md). 36 tests đạt; M5 còn slide/video/nộp bài.

## Kiểm tra và tái lập kết quả

Nhóm lưu kết quả dùng trong báo cáo ở `outputs/benchmark_m3/reference/` và
`outputs/ann_smoke/reference/`. Mở `reports/mini-project/M3_BENCHMARK.md` hoặc
`outputs/benchmark_m3/reference/metrics.csv` để xem số liệu mà không cần chạy code.
Xem [hướng dẫn tái lập](docs/REPRODUCIBILITY.md) để audit raw predictions hoặc đo lại.
Run mới mặc định tên `run-001`, `run-002`, ...; dùng `--run-name reproduce-01`
để đặt tên riêng. Thời gian UTC chỉ là metadata, không còn là tên thư mục.

## Bổ sung sau khi nhóm rà soát (04/12/2026)

```powershell
.\.venv\Scripts\python.exe -m experiments.m4_extra_analysis   # chỉ đọc reference
.\.venv\Scripts\python.exe -m experiments.supplementary      # đo bổ sung D1-D3
```

Phân tích thêm từ kết quả đã audit (đường Recall–QPS đầy đủ, scaling theo N, bộ nhớ
và ngoại suy, độ ổn định, LSH pilot) và run bổ sung `outputs/supplementary/supp-01`
(baseline Faiss Flat, single-query bỏ overhead, tách Faiss/rerank). Report đã thêm
Mục 7 (13 trang). Xem [EXTRA_ANALYSIS.md](reports/mini-project/EXTRA_ANALYSIS.md),
[review](docs/MINI_PROJECT_REVIEW.md) và [TODO cải thiện](docs/TODO_IMPROVE_MINI_PROJECT.md).
