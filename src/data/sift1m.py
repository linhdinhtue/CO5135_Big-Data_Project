"""CLI: python -m src.data.sift1m {download,validate,prepare,all}."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
from urllib.request import Request, urlopen

import h5py
import numpy as np

from src.paths import ROOT, portable, resolve_path, protect_console

protect_console()
SCHEMA_VERSION = 1


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    payload = json.dumps(portable(value), indent=2, ensure_ascii=False) + "\n"
    # Windows/OneDrive or antivirus may briefly hold the destination open.
    # Keep atomic replacement, and never delete the last valid checkpoint.
    for attempt in range(10):
        try:
            temporary.write_text(payload, encoding="utf-8")
            temporary.replace(path)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(min(0.05 * 2**attempt, 1.0))


def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("base_count", "query_count", "dimension", "ground_truth_k", "chunk_rows", "search_k", "num_threads", "query_batch_size"):
        if type(config[key]) is not int or config[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")
    sizes = config["subset_sizes"]
    if not sizes or any(type(n) is not int or not config["search_k"] <= n <= config["base_count"] for n in sizes):
        raise ValueError("subset_sizes must be between search_k and base_count")
    if sizes != sorted(set(sizes)):
        raise ValueError("subset_sizes must be unique and increasing")
    if not 0 < config["tuning_query_count"] < config["query_count"]:
        raise ValueError("Both tuning and evaluation queries must be nonempty")
    if config["ground_truth_k"] > config["base_count"]:
        raise ValueError("ground_truth_k exceeds base_count")
    return config


def resolve(path):
    """Configuration paths are relative to the repository, not the current directory."""
    return resolve_path(path)


def validate(path, config):
    """Scan all rows in bounded chunks, including published neighbor IDs."""
    shapes = {
        "train": (config["base_count"], config["dimension"]),
        "test": (config["query_count"], config["dimension"]),
        "neighbors": (config["query_count"], config["ground_truth_k"]),
        "distances": (config["query_count"], config["ground_truth_k"]),
    }
    details = {}
    with h5py.File(path, "r") as source:
        metric = source.attrs.get("distance", "")
        if isinstance(metric, bytes):
            metric = metric.decode()
        if metric != "euclidean":
            raise ValueError(f"Expected euclidean distance, got {metric!r}")
        for name, shape in shapes.items():
            if name not in source or source[name].shape != shape:
                raise ValueError(f"Expected {name} with shape {shape}")
            dataset = source[name]
            if dataset.dtype.kind not in "iuf":
                raise ValueError(f"{name} must be numeric")
            if name == "neighbors" and dataset.dtype.kind not in "iu":
                raise ValueError("neighbors must contain integer IDs")
            for start in range(0, shape[0], config["chunk_rows"]):
                block = dataset[start:start + config["chunk_rows"]]
                if not np.isfinite(block).all():
                    raise ValueError(f"Nonfinite values in {name} at row {start}")
                if name == "neighbors":
                    if (block < 0).any() or (block >= config["base_count"]).any():
                        raise ValueError("Ground truth IDs outside base dataset")
                    if (np.diff(np.sort(block, axis=1), axis=1) == 0).any():
                        raise ValueError("Duplicate ground truth IDs")
                if name == "distances" and ((block < 0).any() or (np.diff(block, axis=1) < 0).any()):
                    raise ValueError("Ground truth distances must be nonnegative and sorted")
            details[name] = {"shape": list(shape), "dtype": str(dataset.dtype)}
    digest = sha256(path)
    expected = config.get("expected_sha256")
    if expected and digest.lower() != expected.lower():
        raise ValueError("Source SHA-256 does not match expected_sha256")
    return {"sha256": digest, "bytes": Path(path).stat().st_size, "metric": "euclidean", "arrays": details}


def download(config):
    path = resolve(config["raw_path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = path.with_suffix(".manifest.json")
    if path.exists():
        info = validate(path, config)
        if metadata_path.exists():
            previous = json.loads(metadata_path.read_text(encoding="utf-8"))
            if previous["sha256"] != info["sha256"]:
                raise ValueError("Existing raw file changed since acquisition; inspect it before proceeding")
        else:
            write_json(metadata_path, {**info, "source_url": config["url"], "acquired_at_utc": None,
                                       "validated_at_utc": datetime.now(timezone.utc).isoformat(), "origin": "existing local file"})
        print(f"Reusing validated source: {path}", flush=True)
        return info
    partial = path.with_suffix(path.suffix + ".part")
    request = Request(config["url"], headers={"User-Agent": "Mozilla/5.0 SIFT1M-mini-project"})
    print(f"Downloading {config['url']}", flush=True)
    try:
        with urlopen(request, timeout=60) as response, partial.open("wb") as output:
            total = int(response.headers.get("Content-Length", "0"))
            received = 0
            next_report = 32 * 1024 * 1024
            for block in iter(lambda: response.read(1024 * 1024), b""):
                output.write(block)
                received += len(block)
                if received >= next_report:
                    print(f"Downloaded {received / 1024**2:.0f} MiB", flush=True)
                    next_report += 32 * 1024 * 1024
            if total and received != total:
                raise ValueError(f"Incomplete download: {received}/{total} bytes")
        info = validate(partial, config)
        partial.replace(path)
        write_json(metadata_path, {**info, "source_url": config["url"],
                                   "acquired_at_utc": datetime.now(timezone.utc).isoformat(), "origin": "download"})
        return info
    except Exception:
        # A partial file is never promoted to the canonical input.
        partial.unlink(missing_ok=True)
        raise


def prepare(config):
    raw = resolve(config["raw_path"])
    info = validate(raw, config)
    recipe = {"schema_version": SCHEMA_VERSION, "source_sha256": info["sha256"], "config": config,
              "numpy": np.__version__, "output_dtype": "float32"}
    fingerprint = hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()
    destination = resolve(config["processed_dir"]) / fingerprint[:16]
    destination.mkdir(parents=True, exist_ok=True)
    manifest_path = destination / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["fingerprint"] != fingerprint:
            raise ValueError("Fingerprint collision")
        for name, expected in manifest["files"].items():
            if not (destination / name).exists() or sha256(destination / name) != expected:
                raise ValueError(f"Prepared file missing or modified: {name}")
        print(f"Reusing verified preparation: {destination}", flush=True)
        return destination

    def save(name, array):
        target = destination / name
        temp = target.with_suffix(".tmp")
        with temp.open("wb") as stream:
            np.save(stream, array, allow_pickle=False)
        temp.replace(target)

    with h5py.File(raw, "r") as source:
        for key, name in (("train", "base.npy"), ("test", "queries.npy")):
            target = destination / name
            temporary = target.with_suffix(".tmp")
            array = np.lib.format.open_memmap(temporary, mode="w+", dtype="float32", shape=source[key].shape)
            for start in range(0, len(array), config["chunk_rows"]):
                block = source[key][start:start + config["chunk_rows"]].astype("float32")
                if not np.isfinite(block).all():
                    raise ValueError("Float32 conversion produced nonfinite vectors")
                array[start:start + len(block)] = block
            array.flush()
            del array  # Release Windows file handle before rename.
            temporary.replace(target)
        # These are full-set reference results, NEVER subset ground truth.
        save("fullset_neighbors.npy", source["neighbors"][:].astype("int64"))
        save("fullset_distances.npy", source["distances"][:].astype("float32"))

    rng = np.random.Generator(np.random.PCG64(config["seed"]))
    permutation = rng.permutation(config["base_count"])
    for size in config["subset_sizes"]:
        # Sorted original IDs enable efficient reads and explicit local→global mapping.
        save(f"base_ids_{size}.npy", np.sort(permutation[:size]))
    query_rng = np.random.Generator(np.random.PCG64(config["seed"] + 1))
    query_ids = query_rng.permutation(config["query_count"])
    split = config["tuning_query_count"]
    save("tuning_query_ids.npy", np.sort(query_ids[:split]))
    save("evaluation_query_ids.npy", np.sort(query_ids[split:]))
    files = {p.name: sha256(p) for p in sorted(destination.glob("*.npy"))}
    write_json(manifest_path, {**recipe, "fingerprint": fingerprint, "source": info,
                              "created_at_utc": datetime.now(timezone.utc).isoformat(),
                              "python": platform.python_version(), "h5py": h5py.__version__,
                              "files": files, "subset_ground_truth": "not computed",
                              "id_convention": "zero-based rows in original train/test; subset result IDs require base_ids mapping"})
    print(f"Prepared: {destination}", flush=True)
    return destination


def load_subset(directory, size, split="evaluation"):
    """Return float32 vectors and original IDs; caller owns in-memory subset arrays.

    Full base/query arrays are memory mapped. Only the requested subset is copied.
    No published full-set ground truth is returned for subset evaluation.
    """
    if split not in ("tuning", "evaluation"):
        raise ValueError("split must be tuning or evaluation")
    directory = Path(directory)
    if not (directory / "manifest.json").exists():
        raise ValueError("Preparation is incomplete (missing manifest)")
    base_ids = np.load(directory / f"base_ids_{size}.npy", allow_pickle=False)
    query_ids = np.load(directory / f"{split}_query_ids.npy", allow_pickle=False)
    base = np.load(directory / "base.npy", mmap_mode="r", allow_pickle=False)
    queries = np.load(directory / "queries.npy", mmap_mode="r", allow_pickle=False)
    return {"base": base[base_ids], "queries": queries[query_ids], "base_ids": base_ids, "query_ids": query_ids}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("download", "validate", "prepare", "all"))
    parser.add_argument("--config", type=Path, default=ROOT / "config/sift1m.json")
    args = parser.parse_args()
    config = load_config(args.config)
    if args.command in ("download", "all"):
        print(json.dumps(download(config), indent=2))
    if args.command == "validate":
        print(json.dumps(validate(resolve(config["raw_path"]), config), indent=2))
    if args.command in ("prepare", "all"):
        prepare(config)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
