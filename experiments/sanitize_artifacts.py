"""Migrate local paths in text artifacts, preserving numerical data and hash links."""
import json
import argparse
from pathlib import Path

from src.paths import ROOT, portable, portable_text
from src.data.sift1m import sha256, write_json


def replace_hashes(value, hashes):
    if isinstance(value, dict):
        return {key: replace_hashes(item, hashes) for key, item in value.items()}
    if isinstance(value, list):
        return [replace_hashes(item, hashes) for item in value]
    return hashes.get(value, value) if isinstance(value, str) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="append", default=[], metavar="OLD=NEW", help="Update references after renaming a run folder")
    args = parser.parse_args()
    replacements = dict(item.split("=", 1) for item in args.replace)
    def rename(value):
        if isinstance(value, dict):
            return {key: rename(item) for key, item in value.items()}
        if isinstance(value, list):
            return [rename(item) for item in value]
        if isinstance(value, str):
            for old, new in replacements.items():
                value = value.replace(old, new)
        return value
    paths = [path for area in ("outputs", "data", "reports", "docs") for path in (ROOT / area).rglob("*")
             if path.is_file() and path.suffix in {".json", ".log", ".md", ".txt", ".csv"}]
    hashes, changed = {}, set()
    for path in paths:
        before = sha256(path)
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".json":
            value = json.loads(text)
            clean = portable(rename(value))
            if path.name == "manifest.json" and (path.parent / "source_snapshot").is_dir():
                clean["source_snapshot"] = "source_snapshot"
                clean["privacy_migration"] = "Local path redaction only; timings, parameters and raw prediction checksums unchanged. Source hashes refer to archived run source."
            if clean != value:
                write_json(path, clean)
        else:
            clean = portable_text(rename(text))
            if clean != text:
                path.write_text(clean, encoding="utf-8")
        after = sha256(path)
        if before != after:
            hashes[before] = after
            changed.add(path)
    # Metadata forms a directed acyclic chain: job -> result -> summary.
    for _ in range(12):
        updates = {}
        for path in paths:
            if path.suffix != ".json":
                continue
            value = json.loads(path.read_text(encoding="utf-8"))
            clean = replace_hashes(value, hashes)
            if clean != value:
                before = sha256(path)
                write_json(path, clean)
                updates[before] = sha256(path)
                changed.add(path)
        if not updates:
            break
        hashes.update(updates)
    else:
        raise RuntimeError("Metadata checksum links did not converge")
    print(f"Sanitized {len(changed)} text artifacts; binary data untouched")


if __name__ == "__main__":
    main()
