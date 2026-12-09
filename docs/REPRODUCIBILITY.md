# Kiểm tra và tái lập kết quả

Nhóm lưu kết quả tham chiếu cùng cấu hình và mã nguồn để chạy lại hoặc kiểm tra các số liệu đã đưa vào báo cáo. Tài liệu tách riêng việc đọc kết quả đã lưu, hậu kiểm và thực hiện một lượt đo mới.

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
      eval_n.../                # job, timing, bộ nhớ; raw NPZ cần gói riêng khi clone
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
gói tại repository root. Raw predictions nằm trong gói kết quả riêng, nên clone Git chưa đủ cho bước hậu kiểm này.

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

## Chạy lại thực nghiệm trong run mới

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

## Phân tích bổ sung và thực nghiệm D (sau review 04/12/2026)

```powershell
# Đọc reference/pilot và run bổ sung theo latest.json, không cần dataset:
.\.venv\Scripts\python.exe -m experiments.m4_extra_analysis
# Đo bổ sung D1-D3 (cần data + ground truth; ~45 phút một luồng):
.\.venv\Scripts\python.exe -m experiments.supplementary --run-name supp-02
.\.venv\Scripts\python.exe -m experiments.m4_extra_analysis
```

`supplementary` dùng lại `eval_*/job.json` của reference (tham số đã khóa, 256 query,
thiết lập ground truth), kiểm tra dataset fingerprint và query IDs khớp reference,
không sửa source dùng cho reference. Mỗi cấu hình đo: batch/single theo cách M3
(*wrapper*), batch/single khi thiết lập luồng một lần ngoài timer (*clean*), lời gọi
Faiss thuần (*core*), và thêm baseline Faiss `IndexFlatL2`. Không đo lại RSS/bundle.
Kết quả ở `outputs/supplementary/<run>/` (`metrics.csv`, `manifest.json`,
`size_*.json`). Mặc định tên là `supp-01`, không tự tăng. Khi chạy mới, nhóm chọn
tên chưa tồn tại như `supp-02`: nếu trùng tên, code dùng lại các N đã xong nhưng
vẫn ghi lại manifest/metrics của lần gọi hiện tại, không kiểm tra resume chặt như M3. Run `supp-01` chạy
trên máy khác reference: chỉ so sánh tỷ lệ trong cùng run; recall khớp reference ở
cả 26 cấu hình. `m4_extra_analysis` đọc run trong `outputs/supplementary/latest.json`
và sinh `reports/mini-project/EXTRA_ANALYSIS.md` + `latex/generated/extra_*.tex`.
Lệnh tổng hợp ghi đè các đầu ra này; cần đối chiếu lại phần diễn giải trong report
nếu latest đã chuyển sang run mới. Nếu thiếu latest, script bỏ qua bảng bổ sung,
không tự chạy D1–D3 hoặc xác nhận các bảng bổ sung cũ còn phù hợp.

Nếu sau proxy công ty cần xác thực, `urllib`/Tectonic có thể lỗi 407; tải file raw
bằng trình duyệt hoặc `curl --proxy-negotiate -U :` vào `data/raw/` rồi chạy lại
pipeline (file có sẵn sẽ được validate và dùng lại).

## Đóng gói raw results

```powershell
.\.venv\Scripts\python.exe -m experiments.export_reference
```

Gói chỉ chứa hai thư mục reference và LSH pilot; gửi kèm source/config/docs hoặc
repository. Không bao gồm `.env`, `.venv`, SIFT1M, cache ground truth hoặc
`outputs/supplementary/`. Để chia sẻ phần D1–D3, gửi thêm thư mục supplementary
gồm run đã dùng và `latest.json` tương ứng.
