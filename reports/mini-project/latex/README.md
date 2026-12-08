# Final report LaTeX

Nhóm lưu source LaTeX cùng các hình và bảng đã sinh để có thể biên dịch lại báo cáo mà không phải đo lại benchmark. Khi cập nhật số liệu, nhóm chạy lại bước tổng hợp và đối chiếu phần diễn giải trước khi biên dịch.

`main.tex` là source chính, tiếng Việt UTF-8; dùng XeLaTeX hoặc Tectonic (XeTeX).
Font TeX Gyre Termes và PGFPlots có trong TeX Live/Tectonic; không cần font máy
cá nhân hoặc matplotlib. Không dùng pdfLaTeX vì source có `fontspec`.

## Chỉ biên dịch, không cần dataset/Python

Upload toàn bộ thư mục `latex/` lên Overleaf, chọn compiler **XeLaTeX** và
main document `main.tex`. Các file `generated/*.tex` đã chứa số liệu đã audit.
Hoặc đứng trong thư mục này và chạy `xelatex main.tex` hai lần / `tectonic main.tex`.
Tectonic có thể cần mạng ở lần đầu để lấy các gói TeX chưa cache.

## Tái tạo từ kết quả benchmark

Từ repository root, sau khi có dữ liệu, ground truth và raw reference results:

```powershell
.\.venv\Scripts\python.exe -m experiments.m4_figures
.\.venv\Scripts\python.exe -m experiments.build_report
# Nếu dùng TeX Live/MiKTeX thay vì Tectonic:
.\.venv\Scripts\python.exe -m experiments.build_report --engine xelatex
```

Lệnh đầu audit 22 cấu hình trước khi sinh ba hình PGFPlots (12 ô đồ thị), hai
bảng và `generated/provenance.json`. Kiểm tra checksum tránh dùng CSV cũ; bảng
và đường scaling dùng lựa chọn đã khóa cho 0,95, Recall–QPS dùng tất cả cấu hình.
Không chỉnh các file generated bằng tay. Chỉnh nội dung phân tích trong `main.tex`.

Mục 7 dùng thêm `generated/extra_*.tex` từ
`.\.venv\Scripts\python.exe -m experiments.m4_extra_analysis` (đọc reference và run
`outputs/supplementary/supp-01`; checksum trong `generated/extra_provenance.json`).

Lệnh build lưu PDF ở `reports/mini-project/final_report.pdf`; log/intermediate ở
`tmp/m4/build`, không đưa vào source chia sẻ. Khi số liệu thay đổi phải cập nhật
phần diễn giải bằng chữ, không chỉ tái tạo hình/bảng. Mốc tham chiếu của bản này
là `outputs/benchmark_m3/reference`, không phải run tùy ý hay số liệu minh họa.

Đóng gói riêng thư mục này thành ZIP để gửi source LaTeX, bao gồm generated và
README. Raw benchmark chuyển bằng `outputs/reference-results.zip` nếu người
nhận muốn audit từ predictions. Không cần gửi dữ liệu lớn để chỉ biên dịch PDF.
