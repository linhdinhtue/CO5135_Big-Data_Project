# Phân tích bổ sung từ run reference (không đo mới)

Nhóm phân tích thêm dữ liệu reference và trình bày riêng kết quả đo bổ sung D1–D3. Hai phần dùng các run khác nhau; các tỷ lệ tốc độ được đối chiếu trong cùng run.

Nhóm dùng `python -m experiments.m4_extra_analysis` để tổng hợp số liệu từ `outputs/benchmark_m3/reference/` (đã audit) và `outputs/benchmark_m3/lsh_pilot.json`; phần D1–D3 dùng run bổ sung được chỉ ra bên dưới. Khi sinh lại, script chọn run qua `outputs/supplementary/latest.json`. Checksum input/output trong `reports/mini-project/latex/generated/extra_provenance.json`.

## B2. Scaling theo N: hồi quy log–log `metric ∝ N^b` (cấu hình 0,95; R² trong ngoặc)

| Method | b ms/query | b build | b peak RSS | b bundle |
| --- | ---: | ---: | ---: | ---: |
| exact | 0.90 (0.98) | 0.98 (0.99) | 0.59 (0.99) | 1.00 (1.00) |
| lsh | 0.79 (0.98) | 0.77 (0.99) | 0.59 (0.99) | 0.99 (1.00) |
| hnsw | -0.23 (0.89) | 1.05 (1.00) | 0.66 (0.99) | 1.00 (1.00) |
| ivf | 0.32 (0.55) | 0.91 (0.95) | 0.65 (1.00) | 1.00 (1.00) |

Chỉ 4 điểm N, cấu hình thay đổi theo N và có overhead cố định: đây là xu hướng thực nghiệm, không phải chứng minh độ phức tạp.

## B3. Single-query p50 so với batch ms/query

| Method | 10K | 1M |
| --- | ---: | ---: |
| exact | 44.1× | 3.5× |
| lsh | 2.3× | 0.9× |
| hnsw | 24.1× | 30.9× |
| ivf | 31.1× | 4.5× |

## B4. Bộ nhớ theo vector ở 1M và ngoại suy tuyến tính bundle (ước tính, không đo)

| Method | Bundle B/vector | RSS B/vector | 10M GiB | 100M GiB | 1B GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| exact | 1040 | 1734 | 9.7 | 96.9 | 968.6 |
| lsh | 683 | 1495 | 6.4 | 63.6 | 636.1 |
| hnsw | 1176 | 1829 | 11.0 | 109.5 | 1095.5 |
| ivf | 1041 | 1816 | 9.7 | 96.9 | 969.1 |

## B5. Độ ổn định thời gian đo (CV = std/median của 3 lượt evaluation)

| Method | CV min | CV median | CV max |
| --- | ---: | ---: | ---: |
| exact | 16.9% | 22.2% | 48.4% |
| lsh | 1.4% | 6.2% | 30.0% |
| hnsw | 1.3% | 7.1% | 14.2% |
| ivf | 1.1% | 10.2% | 27.3% |

CV lớn nhất: exact N=100,000 (48.4%).

Nghịch lý trên grid tuning (tham số tìm rộng hơn nhưng QPS cao hơn > 5%, do đo 1 lượt):

- N=10,000 ivf: 4 → 16: QPS 1308 → 2522

## B6. LSH pilot 10K (1.000 tuning query)

| L | K | w | Recall@10 | Candidate % base | QPS |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 4 | 250 | 0.3267 | 4.0% | 859 |
| 24 | 4 | 400 | 0.7701 | 19.1% | 324 |
| 32 | 5 | 500 | 0.8587 | 20.7% | 229 |
| 24 | 4 | 450 | 0.8670 | 26.7% | 171 |
| 32 | 4 | 450 | 0.9241 | 33.6% | 146 |
| 64 | 5 | 500 | 0.9678 | 34.7% | 129 |
| 48 | 4 | 450 | 0.9735 | 42.9% | 72 |
| 32 | 4 | 500 | 0.9626 | 43.5% | 151 |
| 16 | 2 | 400 | 0.9867 | 75.6% | 67 |
| 24 | 3 | 700 | 0.9996 | 90.5% | 59 |
| 24 | 2 | 500 | 0.9995 | 94.7% | 60 |
| 32 | 3 | 900 | 1.0000 | 99.4% | 49 |
| 16 | 2 | 1000 | 1.0000 | 99.9% | 54 |

## B1. Đường Recall–QPS từ grid tuning (256 tuning query, 1 lượt đo)

- N=10,000 hnsw (ef_search: recall/QPS): 16: 0.920/2021, 32: 0.982/1706, 64: 0.997/1745, 128: 1.000/1286, 256: 1.000/876
- N=10,000 ivf (nprobe: recall/QPS): 4: 0.800/1308, 16: 0.987/2522, 64: 1.000/2143, 100: 1.000/1546
- N=100,000 hnsw (ef_search: recall/QPS): 16: 0.852/3199, 32: 0.937/3062, 64: 0.980/1800, 128: 0.996/1226, 256: 0.999/958
- N=100,000 ivf (nprobe: recall/QPS): 4: 0.741/2754, 16: 0.962/1926, 64: 1.000/704, 128: 1.000/391
- N=500,000 hnsw (ef_search: recall/QPS): 16: 0.806/5179, 32: 0.912/3352, 64: 0.962/2313, 128: 0.989/1133, 256: 0.998/1054
- N=500,000 ivf (nprobe: recall/QPS): 4: 0.700/2733, 16: 0.938/1043, 64: 0.998/335, 128: 1.000/138
- N=1,000,000 hnsw (ef_search: recall/QPS): 16: 0.805/4429, 32: 0.898/3337, 64: 0.961/2491, 128: 0.988/1039, 256: 0.997/709
- N=1,000,000 ivf (nprobe: recall/QPS): 4: 0.705/2559, 16: 0.932/820, 64: 0.996/153, 128: 1.000/100

## D1–D3. Thực nghiệm bổ sung (run riêng, máy khác reference)

Run `outputs/supplementary/supp-01`; CPU Intel64 Family 6 Model 141 Stepping 1, GenuineIntel; Python 3.11.9; RAM 31.5 GiB. Recall khớp reference ở mọi cấu hình: **có**. Cấu hình 0,95; QPS và speedup dùng chế độ clean, chỉ so sánh trong cùng run.

| N | Method | Recall | QPS clean | × Exact NumPy | × Faiss Flat | p50 wrapper ms | p50 clean ms | p50 Faiss core ms | Rerank share |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | exact | 1.00000 | 6336.7 | 1.00 | 1.02 | 5.62 | 0.39 | - | - |
| 10,000 | flat | 1.00000 | 6217.7 | 0.98 | 1.00 | 4.76 | 0.29 | 0.18 | 67% |
| 10,000 | lsh | 0.96562 | 194.6 | 0.03 | 0.03 | 13.61 | 4.48 | - | - |
| 10,000 | hnsw | 0.99883 | 6079.0 | 0.96 | 0.98 | 7.20 | 0.31 | 0.06 | 65% |
| 10,000 | ivf | 0.98633 | 5593.0 | 0.88 | 0.90 | 8.87 | 0.30 | 0.06 | 71% |
| 100,000 | exact | 1.00000 | 533.9 | 1.00 | 0.30 | 14.00 | 8.48 | - | - |
| 100,000 | flat | 1.00000 | 1762.2 | 3.30 | 1.00 | 10.85 | 4.05 | 4.53 | 18% |
| 100,000 | lsh | 0.98984 | 15.8 | 0.03 | 0.01 | 63.48 | 66.84 | - | - |
| 100,000 | hnsw | 0.98164 | 4026.9 | 7.54 | 2.29 | 9.21 | 0.27 | 0.11 | 39% |
| 100,000 | ivf | 0.96719 | 2640.5 | 4.95 | 1.50 | 7.62 | 0.57 | 0.29 | 26% |
| 500,000 | exact | 1.00000 | 93.1 | 1.00 | 0.27 | 68.19 | 66.25 | - | - |
| 500,000 | flat | 1.00000 | 349.3 | 3.75 | 1.00 | 32.64 | 25.56 | 27.28 | ≈0% (nhiễu) |
| 500,000 | lsh | 0.95391 | 7.5 | 0.08 | 0.02 | 143.69 | 154.88 | - | - |
| 500,000 | hnsw | 0.96758 | 3665.4 | 39.37 | 10.49 | 6.23 | 0.39 | 0.31 | 12% |
| 500,000 | ivf | 0.99922 | 394.0 | 4.23 | 1.13 | 9.60 | 3.17 | 2.75 | 4% |
| 1,000,000 | exact | 1.00000 | 51.2 | 1.00 | 0.26 | 117.03 | 120.91 | - | - |
| 1,000,000 | flat | 1.00000 | 195.7 | 3.82 | 1.00 | 56.34 | 52.41 | 45.98 | ≈0% (nhiễu) |
| 1,000,000 | lsh | 0.96016 | 3.8 | 0.07 | 0.02 | 302.26 | 289.44 | - | - |
| 1,000,000 | hnsw | 0.96328 | 3926.2 | 76.66 | 20.06 | 5.94 | 0.33 | 0.20 | 37% |
| 1,000,000 | ivf | 0.99453 | 317.5 | 6.20 | 1.62 | 10.21 | 3.64 | 3.32 | 3% |
