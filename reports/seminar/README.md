# Seminar CO5135 — ANN Search at Scale

| File | Nội dung |
| --- | --- |
| `SEMINAR_OUTLINE_SCRIPT.md` | Outline 14 slide, lời dẫn, phân vai, hỏi đáp |
| `slides/seminar_slides.tex` → `.pdf` | Slide Beamer 16:9, sơ đồ TikZ tự vẽ |
| `latex/main.tex` → `seminar_document.pdf` | Tài liệu tổng quan (documents) 8 trang |
| `../../docs/seminar/reading-matrix.md` | 26 nguồn + ma trận so sánh; tick khi đã đọc |

Biên dịch (cần XeLaTeX + font TeX Gyre, có sẵn trong TeX Live):

```bash
cd reports/seminar/slides && xelatex seminar_slides.tex && xelatex seminar_slides.tex
cd reports/seminar/latex && xelatex main.tex && xelatex main.tex && mv main.pdf seminar_document.pdf
```

Trạng thái: **bản nháp v1 (04/12/2026)**. Trích dẫn chưa được đối chiếu toàn văn —
xem cảnh báo đầu `reading-matrix.md` trước khi quay/nộp.
