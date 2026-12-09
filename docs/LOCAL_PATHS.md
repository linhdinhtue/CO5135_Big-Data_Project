# Đường dẫn riêng và artifact có thể chia sẻ

Nhóm lưu đường dẫn theo cấu trúc repository để có thể chuyển project sang máy khác và chạy lại. Cấu hình riêng của máy được tách khỏi source chia sẻ.

- `.env` chỉ lưu trên máy, đã bị Git bỏ qua. `.env.example` là template dùng chung.
- `PROJECT_ROOT=.` trỏ tới checkout chứa `.env`; bỏ `.env` cũng tự tìm đúng repo.
  Khi chuyển máy, tạo lại `.venv` và sửa hoặc tạo lại `.env` từ template.
- Nếu cần vị trí ngoài repo, khai báo biến kết thúc bằng `_ROOT` trong `.env`,
  chẳng hạn `DATA_ROOT`, rồi dùng `${DATA_ROOT}/...` trong config. Không viết
  đường dẫn máy trực tiếp vào config hoặc tài liệu. Parser đọc giá trị literal,
  không chạy shell; biến môi trường hiện có được ưu tiên.
- `src/paths.py` xử lý resolve đường dẫn, đổi root đã cấu hình thành placeholder
  khi lưu JSON và lọc root khỏi stdout/stderr. Đường dẫn `USERPROFILE`, `TEMP`,
  thư mục ứng dụng từ môi trường cũng được che bằng tên biến tương ứng.
- Metadata DLL từ threadpoolctl cũng đi qua bộ lọc JSON. Số liệu, ID, distances
  và binary dataset/predictions không bị sửa.

Hiện tại JSON dùng path tương đối bình thường (`data/...`, `outputs/...`) với dấu
`/`, không cần `${PROJECT_ROOT}` cho file bên trong repo. Placeholder cũ vẫn đọc
được để tương thích; placeholder còn dùng trong log và đường dẫn ngoài repo.
Các run ANN smoke và M3 đã công bố ở `reference/`; hai runner này tự tăng
`run-001`, `run-002`, ... hoặc nhận `--run-name`. Runner bổ sung dùng tên mặc định
`supp-01`, không tự tăng tên; khi đo mới cần chỉ định tên chưa tồn tại. Timestamp UTC chỉ giữ trong metadata phục vụ truy nguyên.

Trước khi chia sẻ:

```powershell
.\.venv\Scripts\python.exe -m experiments.check_paths
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Chỉ đóng gói source, config template, docs/report và artifact cần thiết. Không
đóng gói `.env`, `.venv`, `tmp`, `.git`; virtualenv và lịch sử Git có thể giữ
đường dẫn cũ ngoài phạm vi bộ lọc. Công cụ này kiểm tra text của dự án, không
chỉnh sửa nội dung PDF/binary hoặc lịch sử chat/Git.

## Artifact M3 trước khi chuyển đổi

Nhóm đã thay root máy bằng placeholder trong metadata/log đã có. Các checksum liên
kết job → result → summary được cập nhật theo nội dung metadata mới. Raw NPZ,
tham số, timings, recall và checksum prediction giữ nguyên.

Run M3 hoàn tất giữ `source_snapshot/` với checksum source lúc đo; audit xác minh
snapshot này, không giả định source hiện tại giống source lịch sử. Run cũ dùng để
đọc/audit; không resume với code mới. Chạy benchmark mới tạo run mới và khóa thêm
source của lớp cấu hình/serialization. Nhóm giữ hash source của lần đo gốc để phân biệt với code cập nhật sau này.

`python -m experiments.sanitize_artifacts` có thể che các root đã cấu hình trong
text artifact cũ và cập nhật chuỗi checksum metadata. Sau đó chạy lại audit M3.
Không dùng công cụ này trong khi worker đang ghi kết quả.
