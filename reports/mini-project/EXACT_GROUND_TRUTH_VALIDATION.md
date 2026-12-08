# Xác minh Exact Search và ground truth SIFT1M

Nhóm ghi lại cách xác minh Exact Search và ground truth trước khi dùng chúng làm mốc đối chiếu ANN. Đây là bước kiểm tra nội bộ của nhóm trên dữ liệu và kết quả đã lưu.

Ngày báo cáo: 01/12/2026. Kết quả: **đạt cả bốn subset**.

## Cấu hình và phạm vi

- SIFT1M: 128 chiều, L2, 10.000 query cho mỗi subset, top-10.
- Query batch 128, base chunk 32.768, float64, OpenBLAS 0.3.29 với 1 luồng đã xác minh trong runtime.
- Python 3.10.11, NumPy 2.2.6, h5py 3.14.0, threadpoolctl 3.6.0, Windows x64.
- Tie-breaking: squared distance tăng dần, sau đó original base ID tăng dần.
- Prepared fingerprint: `be6d181e6a66946f19913a5b1a0342e37c92e6ab368a9fa56e56b27ddeb67029`.
- Source SHA-256: `dd6f0a6ed6b7ebb8934680f861a33ed01ff33991eaee4fd60914d854a0ca5984`.

## Kết quả theo subset

| N | Query × k | Build (giây) | Tạo ground truth/search (giây) | Oracle độc lập | Kiểm tra mọi distance trả về | Cache fingerprint prefix |
| --- | --- | ---: | ---: | --- | --- | --- |
| 10.000 | 10.000 × 10 | 0,007 | 2,708 | 12/12 đạt | Đạt | `b502f1f84923cb54` |
| 100.000 | 10.000 × 10 | 0,102 | 33,800 | 12/12 đạt | Đạt | `dbb15ad535bc072f` |
| 500.000 | 10.000 × 10 | 0,686 | 191,927 | 12/12 đạt | Đạt | `87dbdf9a13c67c68` |
| 1.000.000 | 10.000 × 10 | 1,141 | 308,538 | 12/12 đạt | Đạt | `3ece57bf3998dbe9` |

Thời gian trên lấy từ manifest của từng lần tạo artifact. Đây **không phải benchmark
hiệu năng cuối kỳ**: chưa warm-up/lặp đo, có tác vụ khác trên máy và chưa đo peak RAM.
Nhóm dùng bảng này để ghi nhận chi phí tạo ground truth, chưa dùng nó để so sánh tốc độ các thuật toán.

## Cách xác minh và kết quả

1. **Toàn bộ 40.000 hàng kết quả:** đúng shape, ID hợp lệ/không trùng, local-to-original
   mapping đúng, khoảng cách tăng dần và tie policy đúng.
2. **12 query cố định mỗi subset:** tính exhaustive bằng phép trừ vector trực tiếp,
   tổng bình phương và full sort; ID và squared distance khớp chính xác. Đây là
   48 cặp subset–query, dùng cùng 12 query gốc giữa các subset, không phải 48 query
   gốc khác nhau. Oracle không dùng norm identity hoặc partition/merge của baseline.
3. **Mọi neighbor trả về:** tính lại squared distance bằng phép trừ vector trực tiếp;
   tất cả khớp chính xác. Tổng cộng kiểm tra 400.000 cặp query–neighbor.
4. **Full-set so với published ground truth:** kiểm tra đủ 10.000 query, kết quả chi tiết bên dưới.
5. **Cache và loader:** chạy lại generation dùng cache cho cả bốn subset, checksum đạt;
   tám tổ hợp subset × tuning/evaluation khớp original query IDs và local-to-original
   base ID mapping. Mỗi subset có 1.000 tuning query và 9.000 evaluation query.
6. **Tests:** 16 tests đạt; 15 tests chạy thành công trong đợt đầu, sau đó bổ sung test
   điều kiện SIFT integer và chạy lại toàn bộ nhóm ground truth (5 tests) thành công.
   Các tests còn lại không thay đổi. `pip check` không có dependency conflict.

## Đối chiếu full-set và đồng hạng

- Strict ID Recall@10 so với bộ chuẩn: **0,99935 = 99,935%**.
- Có **65/10.000 query** khác tập ID ở ranh giới top-10.
- Với từng query đó, cả ID bị thay thế lẫn ID thay vào đều có squared distance
  chính xác bằng khoảng cách của hàng xóm thứ 10. Không phát hiện khác biệt ngoài tie.
- Dãy squared distances của top-10 khớp chính xác với khoảng cách tính lại từ
  published neighbor vectors trên cả 10.000 query.
- Khi lấy căn để so với Euclidean distance float32 đã xuất bản, sai lệch tuyệt đối
  lớn nhất là **0,000015258570272180805**, phù hợp sai số biểu diễn float32.

Vì vậy, strict ID recall không bằng 1 không phải do approximate search hay bỏ sót
neighbor gần hơn. Nhóm dùng tie policy xác định khi tạo artifact; vì vậy recall theo canonical IDs
có thể tính một lựa chọn đồng hạng khác là miss.

## Bằng chứng và tái lập

- [Verification summary](../../outputs/ground_truth/verification_summary.json): fingerprint,
  checksum kết quả, danh sách query oracle và đối chiếu full-set.
- [Cache/loader checks](../../outputs/ground_truth/cache_loading_check.json): tám tổ hợp đã kiểm tra.
- Raw artifacts và manifest: `data/ground_truth/sift1m/n<SIZE>/<fingerprint>/`.
- [Hướng dẫn chạy và API](../../docs/EXACT_GROUND_TRUTH.md).

Lệnh tái lập:

```powershell
.\.venv\Scripts\python.exe -m src.data.ground_truth all
```

Cache hiện có sẽ được kiểm tra và sử dụng lại; bước verify vẫn chạy. Thay config hoặc
source code liên quan làm thay fingerprint, tạo kết quả riêng. Không đưa cache lớn
vào Git; giữ code/config cùng report/summary nhỏ để truy nguyên.

## Tiến độ tại thời điểm báo cáo

Hoàn tất M1 và nhánh Exact trong M2. Chưa triển khai LSH/HNSW/IVF, chưa chạy
benchmark so sánh M3; report này là báo cáo xác minh kỹ thuật, chưa phải final report.
