"""Compile supplied LaTeX with Tectonic or XeLaTeX; no benchmark rerun required."""
import argparse
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

from src.paths import ROOT, portable_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=["tectonic", "xelatex"], default="tectonic")
    args = parser.parse_args()
    binary = shutil.which(args.engine)
    if not binary:
        raise SystemExit(f"Install {args.engine} and add it to PATH; see LaTeX README")
    source = ROOT / "reports/mini-project/latex"
    build = ROOT / "tmp/m4/build"
    build.mkdir(parents=True, exist_ok=True)
    command = ([binary, "--keep-logs", "--outdir", str(build), "main.tex"] if args.engine == "tectonic"
               else [binary, "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={build}", "main.tex"])
    for _ in range(1 if args.engine == "tectonic" else 2):
        result = subprocess.run(command, cwd=source, capture_output=True, encoding="utf-8", errors="replace")
        print(portable_text(result.stdout + result.stderr))
        if result.returncode:
            raise SystemExit(result.returncode)
    pdf = build / "main.pdf"
    if not pdf.is_file():
        raise SystemExit("Compiler did not create main.pdf")
    shutil.copy2(pdf, ROOT / "reports/mini-project/final_report.pdf")
    archive_path = ROOT / "reports/mini-project/final_report_latex.zip"
    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file() and path.suffix in {".tex", ".sty", ".json", ".md", ".png", ".jpg", ".jpeg"}:
                archive.write(path, path.relative_to(source).as_posix())
    with ZipFile(archive_path) as archive:
        if archive.testzip() is not None:
            raise SystemExit("LaTeX ZIP integrity check failed")
    print("Built reports/mini-project/final_report.pdf")
    print("Packaged reports/mini-project/final_report_latex.zip for XeLaTeX/Overleaf")


if __name__ == "__main__":
    main()
