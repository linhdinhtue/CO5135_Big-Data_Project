"""Fail if shareable text contains this machine's configured absolute roots."""
from src.paths import ROOT, portable_text


def main():
    directories = ("src", "experiments", "tests", "config", "docs", "reports", "outputs", "data")
    paths = [path for name in directories for path in (ROOT / name).rglob("*")
             if path.is_file() and path.suffix in {".py", ".json", ".log", ".txt", ".md", ".csv", ".yaml", ".yml", ".tex", ".bib"}]
    paths.extend(ROOT / name for name in ("README.md", ".env.example", "requirement.txt"))
    leaks = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if portable_text(text) != text:
            leaks.append(path.relative_to(ROOT).as_posix())
    if leaks:
        raise SystemExit("Local paths found in: " + ", ".join(leaks))
    print(f"Path privacy check passed: {len(paths)} shareable text files")


if __name__ == "__main__":
    main()
