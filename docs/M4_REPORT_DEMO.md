# M4: biểu đồ, báo cáo LaTeX và demo cache

Nhóm tổng hợp số liệu đã hậu kiểm thành biểu đồ và báo cáo LaTeX. Phần demo dùng kết quả đã lưu để trình bày cách đối chiếu đầu ra, không đo lại hiệu năng trong lúc quay.

## Đầu ra và tái tạo

- Source: [main.tex](../reports/mini-project/latex/main.tex), kèm `.sty`, `images/` và `generated/`.
- PDF local hiện có: [latex/main.pdf](../reports/mini-project/latex/main.pdf).
  Script build tạo `reports/mini-project/final_report.pdf` và `final_report_latex.zip`;
  đây là đường dẫn đầu ra, hiện chưa có trong checkout.
- `python -m experiments.m4_figures`: audit reference rồi sinh PGFPlots, bảng và
  checksum provenance. Mọi trục có đơn vị; log scale được ghi trong caption.
- `python -m experiments.build_report`: biên dịch PDF bằng Tectonic; có lựa chọn
  `--engine xelatex`. Hướng dẫn Overleaf trong README của thư mục LaTeX.
- Setup, tải dữ liệu, smoke và benchmark: README và `docs/REPRODUCIBILITY.md`.

Ba hình tổng hợp gồm Recall–QPS, throughput/batch time/single p50/p95 theo N,
build/RSS/bundle/speedup theo N. Scaling chọn ngưỡng 0,95 đã khóa trước evaluation;
không vẽ cấu hình hụt ngưỡng 0,90 như thể đạt. Phân tích phân biệt batch và single,
RSS với disk size, số đo với ước lượng hoàn vốn build.

## Demo 3–4 phút, không cần chạy benchmark dài

1. Mở báo cáo, nêu dataset 128 chiều và mẫu evaluation 256 query; chỉ rõ đây là
   **demo replay kết quả đã lưu**, không phải live performance measurement.
2. Chạy `.\.venv\Scripts\python.exe -m experiments.demo_results --size 10000`.
   Chỉ ra cùng original query ID và top-10 của bốn phương pháp. Lệnh kiểm tra hash
   raw NPZ, alignment và tính lại recall so với kết quả Exact đã audit.
3. Chạy lại với `--size 1000000`; đối chiếu recall/QPS đã ghi với các hình report.
   Nếu muốn xem query khác dùng `--query-row 1` (hợp lệ 0–255).
4. Nêu trade-off: HNSW throughput tốt nhưng build cao; IVF build nhanh hơn;
   LSH tăng recall nhưng candidate lớn, chậm hơn Exact. Chỉ vào ngưỡng HNSW 500K
   0,90 hụt nhẹ để giải thích vì sao không tuning lại trên evaluation.
5. Mở `generated/provenance.json` và `reference/audit.json` để chỉ nguồn số liệu.

Demo chỉ cần environment Python và reference NPZ, không tải SIFT1M trong lúc quay.
Audit đầy đủ distance vẫn cần base vectors và ground truth; replay này không
thay thế bước audit đó. Quay video, slide final và nộp bài thuộc M5.
