"""Generate/verify/cache exact top-k for every prepared SIFT1M subset."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import platform
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import threadpoolctl

from src.data.sift1m import ROOT, load_config, prepare, resolve, sha256, write_json
from src.metrics import recall_at_k
from src.search.exact import ExactSearch, positive_int

SCHEMA_VERSION = 1


def read_settings(path):
    settings = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("k", "query_batch_size", "base_chunk_size", "num_threads", "verification_queries_per_subset"):
        positive_int(settings[key], key)
    return settings


def _recipe(prepared, size, settings):
    manifest = json.loads((prepared / "manifest.json").read_text(encoding="utf-8"))
    if size not in manifest["config"]["subset_sizes"]:
        raise ValueError(f"Subset {size} not in preparation")
    if settings["k"] > size:
        raise ValueError("k exceeds subset size")
    recipe = {
        "schema_version": SCHEMA_VERSION, "prepared_fingerprint": manifest["fingerprint"],
        "source_sha256": manifest["source_sha256"], "subset_size": size,
        "base_ids_sha256": manifest["files"][f"base_ids_{size}.npy"],
        "queries_sha256": manifest["files"]["queries.npy"],
        "k": settings["k"], "metric": "squared_euclidean", "dtype": "float64",
        "tie_break": "distance ascending, then original base ID ascending",
        "query_order": "all original test rows, 0..query_count-1",
        "query_batch_size": settings["query_batch_size"], "base_chunk_size": settings["base_chunk_size"],
        "num_threads": settings["num_threads"], "numpy": np.__version__,
        "threadpoolctl": threadpoolctl.__version__,
        "exact_source_sha256": sha256(ROOT / "src/search/exact.py"),
        "generator_source_sha256": sha256(Path(__file__)),
    }
    fingerprint = hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()
    folder = resolve(settings["output_dir"]) / f"n{size}" / fingerprint[:16]
    return recipe, fingerprint, folder


def _load_checked(folder, fingerprint):
    metadata = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if metadata["fingerprint"] != fingerprint or sha256(folder / "topk.npz") != metadata["result_sha256"]:
        raise ValueError("Ground-truth cache fingerprint/checksum mismatch")
    with np.load(folder / "topk.npz", allow_pickle=False) as archive:
        return {name: archive[name] for name in archive.files}, metadata


def validate_result(result, base_ids, query_count, k):
    shape = (query_count, k)
    for name in ("local_ids", "original_ids", "squared_distances"):
        if result[name].shape != shape:
            raise ValueError(f"Unexpected {name} shape")
    local, ids, distances = result["local_ids"], result["original_ids"], result["squared_distances"]
    if local.dtype.kind not in "iu" or ids.dtype.kind not in "iu":
        raise ValueError("Neighbor IDs must be integers")
    if (local < 0).any() or (local >= len(base_ids)).any():
        raise ValueError("Local ID outside subset")
    if not np.array_equal(base_ids[local], ids):
        raise ValueError("Incorrect original ID mapping")
    if not np.isfinite(distances).all() or (distances < 0).any() or (np.diff(distances, axis=1) < 0).any():
        raise ValueError("Invalid/sorted distances")
    if (np.diff(np.sort(ids, axis=1), axis=1) == 0).any():
        raise ValueError("Duplicate neighbors")
    if ((np.diff(distances, axis=1) == 0) & (np.diff(ids, axis=1) < 0)).any():
        raise ValueError("Noncanonical ties")
    if not np.array_equal(result["query_ids"], np.arange(query_count)):
        raise ValueError("Incorrect query order")


def _assert_sift_integer_vectors(vectors, chunk=8192):
    # SIFT descriptors in [0,255] allow exact integer squared distances in f64.
    # 128 * 255**2 is far below 2**53, including centered-dot intermediates.
    if vectors.shape[1] > 1024:
        raise ValueError("SIFT integer-distance guarantee requires dimension <= 1024")
    for start in range(0, len(vectors), chunk):
        block = vectors[start:start + chunk]
        if not np.isfinite(block).all() or (block < 0).any() or (block > 255).any() or not np.equal(block, np.floor(block)).all():
            raise ValueError("Ground-truth runner requires integer-valued SIFT coordinates in [0,255]")


def generate(prepared, size, settings):
    prepared = Path(prepared)
    recipe, fingerprint, folder = _recipe(prepared, size, settings)
    if (folder / "manifest.json").exists():
        result, _ = _load_checked(folder, fingerprint)
        base_ids = np.load(prepared / f"base_ids_{size}.npy", allow_pickle=False)
        queries = np.load(prepared / "queries.npy", mmap_mode="r", allow_pickle=False)
        validate_result(result, base_ids, len(queries), settings["k"])
        print(f"Verified cache N={size}: {folder}", flush=True)
        return folder
    base_ids = np.load(prepared / f"base_ids_{size}.npy", allow_pickle=False)
    base = np.load(prepared / "base.npy", mmap_mode="r", allow_pickle=False)[base_ids]
    queries = np.load(prepared / "queries.npy", mmap_mode="r", allow_pickle=False)
    _assert_sift_integer_vectors(base)
    _assert_sift_integer_vectors(queries)
    start = perf_counter()
    index = ExactSearch().build(base, settings, original_ids=base_ids)
    build_seconds = perf_counter() - start
    del base
    start = perf_counter()
    last_report = [start]

    def progress(done, total):
        now = perf_counter()
        if now - last_report[0] >= 15 or done == total:
            print(f"N={size}: {done}/{total} queries, {now - start:.1f}s", flush=True)
            last_report[0] = now

    result = index.search(queries, settings["k"], progress=progress)
    search_seconds = perf_counter() - start
    result["query_ids"] = np.arange(len(queries), dtype=np.int64)
    validate_result(result, base_ids, len(queries), settings["k"])
    folder.mkdir(parents=True, exist_ok=True)
    temporary = folder / "topk.npz.tmp"
    with temporary.open("wb") as stream:
        np.savez(stream, **result)
    temporary.replace(folder / "topk.npz")
    write_json(folder / "manifest.json", {
        **recipe, "fingerprint": fingerprint, "result_sha256": sha256(folder / "topk.npz"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "query_count": len(queries),
        "build_seconds": build_seconds, "ground_truth_search_seconds": search_seconds,
        "timing_note": "one ground-truth generation run, not a warmed/repeated performance benchmark",
        "python": platform.python_version(), "platform": platform.platform(),
        "processor": platform.processor(), "threadpools_during_search": index.threadpools,
        "integer_sift_check": "passed", "verification": "run verify/all for independent checks",
    })
    print(f"Saved N={size}: {folder}", flush=True)
    return folder


def verify(prepared, size, settings):
    """Independent subtraction+full-sort oracle and full-set reference comparison."""
    prepared = Path(prepared)
    _, fingerprint, folder = _recipe(prepared, size, settings)
    result, metadata = _load_checked(folder, fingerprint)
    base_ids = np.load(prepared / f"base_ids_{size}.npy", allow_pickle=False)
    base = np.load(prepared / "base.npy", mmap_mode="r", allow_pickle=False)
    queries = np.load(prepared / "queries.npy", mmap_mode="r", allow_pickle=False)
    k = settings["k"]
    validate_result(result, base_ids, len(queries), k)
    rng = np.random.default_rng(settings["verification_seed"])
    selected = np.sort(rng.choice(len(queries), min(settings["verification_queries_per_subset"], len(queries)), replace=False))
    for qid in selected:
        # This oracle does NOT use the BLAS norm identity or partition/merge logic.
        distances = np.empty(size, dtype=np.float64)
        for start in range(0, size, 8192):
            delta = base[base_ids[start:start + 8192]].astype(np.float64) - queries[qid].astype(np.float64)
            distances[start:start + len(delta)] = np.sum(delta * delta, axis=1)
        order = np.lexsort((base_ids, distances))[:k]
        if not np.array_equal(base_ids[order], result["original_ids"][qid]):
            raise ValueError(f"Independent oracle ID mismatch N={size}, query={qid}")
        if not np.array_equal(distances[order], result["squared_distances"][qid]):
            raise ValueError(f"Independent oracle distance mismatch N={size}, query={qid}")

    # Check each returned distance for ALL queries independently, in small chunks.
    for start in range(0, len(queries), 128):
        ids = result["original_ids"][start:start + 128]
        delta = base[ids].astype(np.float64) - queries[start:start + len(ids), None].astype(np.float64)
        direct = np.sum(delta * delta, axis=2)
        if not np.array_equal(direct, result["squared_distances"][start:start + len(ids)]):
            raise ValueError("Returned neighbor distance mismatch")

    report = {
        "subset_size": size, "fingerprint": fingerprint, "status": "passed", "k": k,
        "result_sha256": metadata["result_sha256"], "query_count": len(queries),
        "independent_exhaustive_query_ids": selected.tolist(),
        "independent_exhaustive_count": len(selected), "all_returned_distances_checked": True,
        "shape_id_mapping_unique_sorted_ties": "passed", "fullset_reference": None,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    if size == len(base) and np.array_equal(base_ids, np.arange(len(base))):
        published_ids = np.load(prepared / "fullset_neighbors.npy", mmap_mode="r", allow_pickle=False)
        published_distances = np.load(prepared / "fullset_distances.npy", mmap_mode="r", allow_pickle=False)
        if k > published_ids.shape[1]:
            raise ValueError("Requested k exceeds published ground truth for reference verification")
        published_ids = published_ids[:, :k]
        distance_error = float(np.max(np.abs(np.sqrt(result["squared_distances"]) - published_distances[:, :k])))
        if not np.allclose(np.sqrt(result["squared_distances"]), published_distances[:, :k], rtol=1e-6, atol=1e-5):
            raise ValueError("Full-set published distance mismatch")
        differing_rows = 0
        for qid, expected in enumerate(published_ids):
            own = result["original_ids"][qid]
            delta = base[expected].astype(np.float64) - queries[qid].astype(np.float64)
            expected_d2 = np.sum(delta * delta, axis=1)
            if not np.array_equal(np.sort(expected_d2), result["squared_distances"][qid]):
                raise ValueError(f"Published neighbors have different exact distances: query={qid}")
            missed = np.setdiff1d(expected, own)
            added = np.setdiff1d(own, expected)
            if len(missed):
                differing_rows += 1
                boundary = result["squared_distances"][qid, -1]
                alternatives = np.concatenate((missed, added))
                delta = base[alternatives].astype(np.float64) - queries[qid].astype(np.float64)
                if not np.all(np.sum(delta * delta, axis=1) == boundary):
                    raise ValueError("Non-tie ID difference from published reference")
        report["fullset_reference"] = {
            "queries_checked": len(queries), "strict_id_recall_at_k": recall_at_k(result["original_ids"], published_ids, k),
            "boundary_tie_differing_rows": differing_rows, "all_exact_ranked_distances_match": True,
            "max_absolute_L2_error_vs_float32_reference": distance_error,
        }
    write_json(folder / "verification.json", report)
    print(f"Verification passed N={size}: oracle={len(selected)}, all {len(queries)} rows checked", flush=True)
    return report


def load_ground_truth(prepared, size, settings, split="evaluation"):
    """Return rows aligned with load_subset query ordering, after cache validation."""
    if split not in ("tuning", "evaluation"):
        raise ValueError("Unknown query split")
    prepared = Path(prepared)
    _, fingerprint, folder = _recipe(prepared, size, settings)
    result, _ = _load_checked(folder, fingerprint)
    query_ids = np.load(prepared / f"{split}_query_ids.npy", allow_pickle=False)
    return {name: array[query_ids] for name, array in result.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "verify", "all"))
    parser.add_argument("--data-config", type=Path, default=ROOT / "config/sift1m.json")
    parser.add_argument("--config", type=Path, default=ROOT / "config/ground_truth.json")
    parser.add_argument("--sizes", nargs="+", type=int)
    args = parser.parse_args()
    data_config, settings = load_config(args.data_config), read_settings(args.config)
    prepared = prepare(data_config)  # Validate provenance and every prepared file hash.
    sizes = args.sizes or data_config["subset_sizes"]
    reports = []
    for size in sizes:
        if args.command in ("generate", "all"):
            generate(prepared, size, settings)
        if args.command in ("verify", "all"):
            reports.append(verify(prepared, size, settings))
    if reports:
        write_json(ROOT / "outputs/ground_truth/verification_summary.json", {
            "prepared_fingerprint": json.loads((prepared / "manifest.json").read_text())["fingerprint"],
            "settings": settings, "subsets_checked_in_this_invocation": sizes, "reports": reports})


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, FloatingPointError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
