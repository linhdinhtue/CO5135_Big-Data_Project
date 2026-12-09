# M3: Tuning và benchmark SIFT1M

Nhóm tổng hợp kết quả tuning và benchmark trên SIFT1M từ các file đã hậu kiểm. Các nhận xét dưới đây giới hạn trong dữ liệu, cấu hình và môi trường của lần thực nghiệm này.

Ngày cập nhật: 02/12/2026.

Run: `reference`. Audit raw results/checksum/recall: **đạt**.

Máy đo: Windows-10-10.0.19044-SP0; CPU Intel64 Family 6 Model 142 Stepping 10, GenuineIntel; RAM vật lý 15.83 GiB.
Runtime: Python 3.10.11; NumPy 2.2.6; Faiss 1.13.2; psutil 7.0.0.

## Thiết kế

- Pilot LSH trên đủ 1.000 tuning query; tuning mỗi N trên 256 query từ tuning split.
- Evaluation trên 256 query lấy cố định từ evaluation split 9.000 query, cùng IDs cho mọi N/phương pháp. Đây là benchmark lấy mẫu, không phải toàn bộ evaluation split.
- Chốt tất cả lựa chọn 0,90/0,95 trước evaluation; không đổi tham số dựa trên evaluation. 10K evaluation đã được dùng kiểm tra smoke trong M2, không được coi là tập hoàn toàn chưa từng quan sát.
- Warm-up 16 query; đo batch 3 lần, báo median/std/min/max; batch size 128. Single-query đo riêng 16 query × 3 lần, p50/p95 từ 48 mẫu (không phải p99 hay SLA).
- Một build cho mỗi worker; HNSW/IVF tái sử dụng cùng index cho các query parameters đã chọn. Build time không phải trung bình nhiều lần.
- Một luồng BLAS; Faiss một luồng OpenMP. Worker tuần tự, tiến trình riêng giữa các method/N; không loại bỏ hoàn toàn nhiễu ứng dụng nền.
- Search timing gồm candidate generation/rerank/API overhead; không gồm load, build, validation, I/O artifact hoặc ground-truth generation.
- RSS được sample mỗi 20 ms, bao gồm Python/input/index. Peak sampling có thể bỏ lỡ đỉnh rất ngắn; OS lifetime peak trước serialization lưu riêng. Index disk là bundle không nén gồm index + rerank state; không đồng nhất với RSS.

## Kết quả evaluation

| N | Method | Ngưỡng đã chọn | Recall@10 | QPS median | Single p50/p95 ms | Build s | RSS peak MiB | Bundle MiB |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| 10,000 | exact | baseline | 1.00000 | 1273.37 | 34.65/55.70 | 0.02 | 97.3 | 9.9 |
| 10,000 | lsh | 0.9/0.95 | 0.96562 | 103.62 | 21.91/28.61 | 2.81 | 83.3 | 6.7 |
| 10,000 | hnsw | 0.9 | 0.93008 | 3018.53 | 26.60/37.86 | 2.77 | 75.6 | 11.2 |
| 10,000 | hnsw | 0.95 | 0.99883 | 1102.71 | 21.89/28.81 | 2.77 | 75.6 | 11.2 |
| 10,000 | ivf | 0.9/0.95 | 0.98633 | 885.57 | 35.12/68.79 | 0.33 | 81.6 | 10.0 |
| 100,000 | exact | baseline | 1.00000 | 301.11 | 20.74/25.68 | 0.18 | 396.2 | 99.2 |
| 100,000 | lsh | 0.9 | 0.93242 | 18.93 | 75.65/136.82 | 24.32 | 398.6 | 65.2 |
| 100,000 | lsh | 0.95 | 0.98984 | 13.16 | 93.76/150.38 | 14.44 | 392.8 | 62.1 |
| 100,000 | hnsw | 0.9 | 0.94492 | 3956.14 | 12.52/17.22 | 32.17 | 389.5 | 112.2 |
| 100,000 | hnsw | 0.95 | 0.98164 | 1438.20 | 27.34/36.53 | 32.17 | 389.5 | 112.2 |
| 100,000 | ivf | 0.9/0.95 | 0.96719 | 1542.99 | 19.78/28.34 | 7.08 | 382.2 | 99.3 |
| 500,000 | exact | baseline | 1.00000 | 40.17 | 74.24/89.81 | 0.69 | 862.4 | 495.9 |
| 500,000 | lsh | 0.9/0.95 | 0.95391 | 6.14 | 160.16/210.48 | 43.71 | 764.7 | 326.3 |
| 500,000 | hnsw | 0.9 | 0.89961 | 4357.64 | 8.85/9.33 | 160.37 | 898.4 | 560.9 |
| 500,000 | hnsw | 0.95 | 0.96758 | 3047.66 | 11.96/12.64 | 160.37 | 898.4 | 560.9 |
| 500,000 | ivf | 0.9 | 0.94219 | 1170.98 | 14.71/19.87 | 14.26 | 924.6 | 496.3 |
| 500,000 | ivf | 0.95 | 0.99922 | 311.56 | 25.47/45.14 | 14.26 | 924.6 | 496.3 |
| 1,000,000 | exact | baseline | 1.00000 | 22.12 | 156.50/206.21 | 2.05 | 1653.7 | 991.8 |
| 1,000,000 | lsh | 0.9/0.95 | 0.96016 | 2.25 | 381.90/559.80 | 111.92 | 1426.2 | 651.3 |
| 1,000,000 | hnsw | 0.9/0.95 | 0.96328 | 2815.97 | 10.96/12.14 | 360.51 | 1743.9 | 1121.8 |
| 1,000,000 | ivf | 0.9 | 0.92617 | 766.84 | 16.08/20.74 | 24.01 | 1732.0 | 992.3 |
| 1,000,000 | ivf | 0.95 | 0.99453 | 227.38 | 19.80/23.88 | 24.01 | 1732.0 | 992.3 |

## So sánh tại ngưỡng recall tối thiểu

Nhóm chỉ ghi speedup khi cấu hình đã chọn đạt ngưỡng trên cả tuning và evaluation. Các recall thực tế có thể khác nhau dù cùng vượt một ngưỡng.

| N | Method | Ngưỡng | Recall eval | Đạt? | Speedup/Exact |
| --- | --- | ---: | ---: | --- | ---: |
| 10,000 | lsh | 0.90 | 0.96562 | Có | 0.08x |
| 10,000 | lsh | 0.95 | 0.96562 | Có | 0.08x |
| 10,000 | hnsw | 0.90 | 0.93008 | Có | 2.37x |
| 10,000 | hnsw | 0.95 | 0.99883 | Có | 0.87x |
| 10,000 | ivf | 0.90 | 0.98633 | Có | 0.70x |
| 10,000 | ivf | 0.95 | 0.98633 | Có | 0.70x |
| 100,000 | lsh | 0.90 | 0.93242 | Có | 0.06x |
| 100,000 | lsh | 0.95 | 0.98984 | Có | 0.04x |
| 100,000 | hnsw | 0.90 | 0.94492 | Có | 13.14x |
| 100,000 | hnsw | 0.95 | 0.98164 | Có | 4.78x |
| 100,000 | ivf | 0.90 | 0.96719 | Có | 5.12x |
| 100,000 | ivf | 0.95 | 0.96719 | Có | 5.12x |
| 500,000 | lsh | 0.90 | 0.95391 | Có | 0.15x |
| 500,000 | lsh | 0.95 | 0.95391 | Có | 0.15x |
| 500,000 | hnsw | 0.90 | 0.89961 | Không đạt | - |
| 500,000 | hnsw | 0.95 | 0.96758 | Có | 75.87x |
| 500,000 | ivf | 0.90 | 0.94219 | Có | 29.15x |
| 500,000 | ivf | 0.95 | 0.99922 | Có | 7.76x |
| 1,000,000 | lsh | 0.90 | 0.96016 | Có | 0.10x |
| 1,000,000 | lsh | 0.95 | 0.96016 | Có | 0.10x |
| 1,000,000 | hnsw | 0.90 | 0.96328 | Có | 127.33x |
| 1,000,000 | hnsw | 0.95 | 0.96328 | Có | 127.33x |
| 1,000,000 | ivf | 0.90 | 0.92617 | Có | 34.67x |
| 1,000,000 | ivf | 0.95 | 0.99453 | Có | 10.28x |

## LSH và giới hạn diễn giải

LSH được cải thiện bằng tuning hash width/K/L và rerank chia chunk. Nhóm giữ cơ chế tìm candidate của LSH, không thêm exact fallback. Recall cao có thể phải xét nhiều candidate; nhóm đối chiếu tỷ lệ dưới đây với QPS để đánh giá cả chất lượng lẫn tốc độ.

| N | Cấu hình | Mean candidates | Tỷ lệ base |
| --- | --- | ---: | ---: |
| 10,000 | L=32, K=4, w=500.0 | 4416.0 | 44.2% |
| 100,000 | L=32, K=5, w=500.0 | 20826.8 | 20.8% |
| 100,000 | L=32, K=4, w=500.0 | 44168.8 | 44.2% |
| 500,000 | L=32, K=5, w=500.0 | 104086.2 | 20.8% |
| 1,000,000 | L=32, K=5, w=500.0 | 208240.9 | 20.8% |

## Bằng chứng và hạn chế

- [Metrics CSV](../../outputs/benchmark_m3/reference/metrics.csv), [so sánh ngưỡng](../../outputs/benchmark_m3/reference/target_comparisons.csv), [audit](../../outputs/benchmark_m3/reference/audit.json).
- [Manifest](../../outputs/benchmark_m3/reference/manifest.json), [cấu hình chốt](../../outputs/benchmark_m3/reference/selection.json), [raw summary](../../outputs/benchmark_m3/reference/summary.json).
- Raw NPZ theo từng job còn trên đĩa và có checksum; timings từng repeat, RSS phase, query IDs, versions/source hashes nằm trong JSON.
- 256 evaluation queries là mẫu có seed từ split gốc; không đủ để khẳng định SLA hoặc tổng quát cho dataset khác. Chưa có khoảng tin cậy giữa nhiều seed/dataset.
- Tuning chọn tốc độ từ một lượt query cho mỗi candidate, nên có nhiễu; evaluation đo lặp 3 lần. Grid là phạm vi nhỏ có chủ đích, không phải tối ưu toàn cục.
- LSH Python dict/set và exact float64 so với Faiss native float32 + rerank có chi phí implementation khác nhau; kết luận chỉ áp dụng các adapter/config/máy đo này.
- Strict ID recall dùng ground truth canonical; lựa chọn đồng hạng khác vẫn có thể bị tính miss. Không sửa ground truth hoặc chọn tham số từ evaluation để tăng điểm.
- Bundle index được serialize để đo bytes rồi xóa scratch; bao gồm state cần rerank, không phải compressed native index thuần. Chưa benchmark load-time index.

M3 đã có số liệu cho cả bốn mức N. Biểu đồ và final report M4: xem [source LaTeX](latex/main.tex), [PDF local](latex/main.pdf) và [hướng dẫn M4](../../docs/M4_REPORT_DEMO.md).
