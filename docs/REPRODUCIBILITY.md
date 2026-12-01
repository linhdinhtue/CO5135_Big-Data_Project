# Kiểm tra và tái lập kết quả

## Cấu trúc dùng chung

```text
config/                         # seed, split, grid, threads
data/                           # tải/tạo lại qua pipeline
outputs/
  ann_smoke/reference/          # kết quả M2 đã công bố
  benchmark_m3/
    reference/                  # kết quả M3 đã công bố
      metrics.csv
      target_comparisons.csv
      manifest.json
      selection.json
      summary.json
      source_snapshot/
      eval_n.../                # job, raw NPZ, timing, bộ nhớ
    run-001/                    # mặc định khi chạy mới
    reproduce-01/               # ví dụ tên tự đặt
reports/mini-project/           # báo cáo đọc trực tiếp
```

Mọi path dữ liệu bên trong metadata tính từ repository root, dùng dấu `/`.
Không cần đường dẫn máy của người tạo project, không bắt buộc `.env`.
Tên run mới không được trùng thư mục có sẵn; dùng `--resume` nếu muốn tiếp tục
chính run đó. Giữ `reference` làm mốc so sánh; không resume run lịch sử bằng code mới.

## Xem và kiểm tra kết quả có sẵn

Mở `reports/mini-project/M3_BENCHMARK.md` và CSV trong `reference` để xem số liệu.
Audit đầy đủ cần source, các file `result_*.npz` trong run và dữ liệu SIFT1M/ground
truth. Raw NPZ đang gitignore: khi chia sẻ phải gửi cả thư mục reference (bao gồm
NPZ), hoặc dùng gói `reference-results.zip` do lệnh export bên dưới tạo. Giải nén
gói tại repository root. Chỉ clone Git không bảo đảm có đủ raw predictions.

Chạy từ repository root, Python 3.10, môi trường Windows đã kiểm chứng:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe -m src.data.sift1m all
.\.venv\Scripts\python.exe -m src.data.ground_truth all
.\.venv\Scripts\python.exe -m experiments.benchmark_report
```

Lệnh cuối mặc định audit `outputs/benchmark_m3/reference`: kiểm tra source snapshot,
checksum, ID/query alignment, tính lại distances và recall từ predictions. Không
cần chạy lại benchmark nhiều giờ chỉ để audit. Nếu đã có data/cache hợp lệ,
pipeline dùng lại chúng. Path tương đối hỗ trợ di chuyển repo; chưa khẳng định
timing hoặc dependency của mọi hệ điều hành sẽ giống môi trường Windows này.

## Chạy thí nghiệm mới

```powershell
.\.venv\Scripts\python.exe -m experiments.lsh_pilot
.\.venv\Scripts\python.exe -m experiments.benchmark_m3 --run-name reproduce-01
.\.venv\Scripts\python.exe -m experiments.benchmark_report outputs/benchmark_m3/reproduce-01
```

Bỏ `--run-name` để tự chọn `run-001`, `run-002`, ... Nếu gián đoạn:

```powershell
.\.venv\Scripts\python.exe -m experiments.benchmark_m3 --resume outputs/benchmark_m3/reproduce-01
```

Resume yêu cầu cùng config/source. Tuning có tiêu chí chọn theo thời gian nên lựa
chọn và timing giữa các máy có thể khác; không dùng kết quả evaluation để chọn lại.
Protocol hiện dùng 256 query evaluation, 3 repeat, một luồng; xem manifest và
`docs/M3_BENCHMARK.md` để biết giới hạn. Thời gian UTC chỉ là dấu thời gian metadata.

## Đóng gói raw results

```powershell
.\.venv\Scripts\python.exe -m experiments.export_reference
```

Gói chỉ chứa hai thư mục reference và LSH pilot; gửi kèm source/config/docs hoặc
repository. Không bao gồm `.env`, `.venv`, SIFT1M hay cache ground truth.
