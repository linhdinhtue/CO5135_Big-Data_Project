# Kiểm tra LSH, HNSW và IVF trên subset 10K

Nhóm tổng hợp lần chạy kiểm tra chức năng trên subset 10K trong báo cáo này. Các nhận xét phản ánh giai đoạn smoke test, trước phần tuning và benchmark M3.

Ngày cập nhật: **12/11/2026**. Thư mục kết quả: `outputs/ann_smoke/reference/`.

**Kết quả nhóm ghi nhận:** bốn adapter đáp ứng giao diện chung và đạt kiểm tra output trên 10K.
LSH preset ban đầu có recall thấp; M3 tuning/benchmark còn cần thực hiện.

## Thiết kế lần chạy

- SIFT1M subset 10.000 base vectors, 128 chiều, squared L2, top-10.
- Cùng danh sách base IDs, cùng ground truth exact đã xác minh.
- 1.000 query tuning và 9.000 query evaluation, không giao nhau.
- Cấu hình cố định trước khi xem evaluation, không tuning trong lần chạy.
- NumPy 2.2.6, h5py 3.14.0, threadpoolctl 3.6.0, faiss-cpu 1.13.2; Python 3.10.11 Windows x64.
- Query batch 128, BLAS một luồng; HNSW/IVF thêm OpenMP một luồng.
- Exact không thay đổi source code nên sử dụng được ground-truth cache cũ.

## Kết quả recall và tính đúng

| Phương pháp | Recall@10 tuning | Recall@10 evaluation | Query thiếu top-10 (cả hai split) | Kiểm tra output |
| --- | ---: | ---: | ---: | --- |
| Exact | 100,000% | 100,000% | 0 | Đạt; ID và distance khớp cache chính xác |
| LSH | 32,670% | 32,901% | 0 | Đạt |
| HNSW-Flat | 99,690% | 99,750% | 0 | Đạt |
| IVF-Flat | 95,900% | 95,986% | 0 | Đạt |

Nhóm đã kiểm tra tổng cộng 40.000 hàng kết quả, 400.000 query–neighbor pairs: shape, ID range,
mapping, uniqueness, sorted distance, tie-breaking và khoảng cách tính lại trực tiếp
đều đạt. Validation chứng minh output hợp lệ; chỉ số recall thể hiện mức gần đúng.

## Cấu hình và chi phí quan sát được

| Phương pháp | Preset chính | Build adapter (giây) | Search 9.000 evaluation queries (giây) |
| --- | --- | ---: | ---: |
| Exact | query batch 128, base chunk 32.768 | 0,012 | 5,594 |
| LSH | 24 tables, 4 hashes/table, bucket width 250 | 2,180 | 10,917 |
| HNSW-Flat | M=16, efConstruction=100, efSearch=64, 64 candidates rerank | 1,462 | 3,379 |
| IVF-Flat | nlist=100, nprobe=10, 10K train vectors, 20 iterations, 64 candidates rerank | 0,642 | 4,672 |

Các thời gian là **một lần chạy smoke**, chưa warm-up/lặp đo theo M3, gồm overhead
adapter và rerank. Không dùng để khẳng định phương pháp nào luôn nhanh hơn hoặc
so tốc độ tại cùng recall. Chưa đo index size hay peak RSS.

IVF train 0,524 giây, add 0,048 giây; build adapter còn gồm chọn/copy dữ liệu và setup.
Training dùng base subset, không dùng query. Local/original training IDs được lưu.

## Phân tích LSH

LSH dùng p-stable Gaussian hash phù hợp L2, exact rerank sau hợp bucket. Trên evaluation,
số candidate trung bình 404,21, trung vị 396, min 75, max 841 trên 10K base vectors.
Không query nào thiếu 10 candidate, nhưng nhiều true neighbors không vào các bucket
được dò, nên recall chỉ khoảng 32,90%. Không có fallback exact.

Giá trị này chưa đạt mục tiêu 0,90/0,95. Ở bước tiếp theo, nhóm dự kiến thử grid
w/K/L trên tuning split và đo candidate cost. Nhóm giữ nguyên preset của lần
smoke này để tách kết quả kiểm tra ban đầu khỏi các lần tuning sau. HNSW/IVF trong lần này đạt recall cao hơn,
nhưng chưa được tuning/so sánh tại cùng ngưỡng recall với LSH.

## Tests và bằng chứng

- **25 unit tests đạt:** 9 tests ANN mới và 16 tests Exact/data/ground truth cũ.
- Tests ANN bao gồm đồng hạng, duplicate candidates, thiếu bucket/list results,
  không exact fallback, ID mapping, input lỗi, thread limit/restoration, seed
  repeatability, và full-candidate HNSW/IVF so với brute-force oracle độc lập.
- `pip check`: không có dependency conflict.
- [Summary gốc](../../outputs/ann_smoke/reference/summary.json): config, metrics,
  source hashes, threadpool runtime và artifact checksums.
- [Hướng dẫn adapter/runner](../../docs/ANN_ADAPTERS.md).

Chạy lại bằng:

```powershell
.\.venv\Scripts\python.exe -m experiments.ann_smoke
```

Run mới có ID riêng và không ghi đè bộ số liệu gốc. M2 hoàn tất; M3 còn tuning,
benchmark nhiều lần, tài nguyên và các subset lớn hơn.
