"""Package published raw results using relative ZIP paths, without local data/env."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from src.paths import ROOT
from experiments.check_paths import main as check_paths


def main():
    check_paths()
    folders = [ROOT / "outputs/benchmark_m3/reference", ROOT / "outputs/ann_smoke/reference"]
    files = [ROOT / "outputs/benchmark_m3/lsh_pilot.json"]
    for folder in folders:
        if not folder.is_dir():
            raise FileNotFoundError(f"Missing reference: {folder.name}")
        files.extend(path for path in folder.rglob("*") if path.is_file()
                     and "__pycache__" not in path.parts and path.suffix in {".json", ".npz", ".csv", ".md", ".txt", ".log", ".py"})
    output = ROOT / "outputs/reference-results.zip"
    temporary = output.with_suffix(".zip.tmp")
    with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(temporary) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity check failed")
    temporary.replace(output)
    print(f"Exported {len(files)} files to outputs/reference-results.zip ({output.stat().st_size / 2**20:.2f} MiB)")


if __name__ == "__main__":
    main()
