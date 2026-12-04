"""Supplementary measurements on top of the frozen reference run (D1-D3).

Reuses the reference evaluation jobs (frozen parameters, 256 query positions,
ground-truth settings) and the same prepared dataset. Re-measures on the current
machine, in one run, so all numbers here are mutually comparable:

* batch QPS as in M3 (wrapper) and with per-call thread setup removed ("clean");
* single-query latency: wrapper (as M3), clean, and Faiss-core only;
* Faiss-only search time vs Python rerank share for HNSW/IVF/Flat (D3);
* an extra exhaustive baseline, Faiss IndexFlatL2 (D2).

Does not modify any source used by the reference run; overhead removal is a
temporary monkeypatch inside this process only.
"""
import argparse
from contextlib import contextmanager, nullcontext
import csv
import gc
import json
import platform
from datetime import datetime, timezone
from time import perf_counter

import faiss
import numpy as np
import psutil
from threadpoolctl import threadpool_info, threadpool_limits

import src.search.exact as exact_module
import src.search.faiss_adapters as faiss_module
import src.search.lsh as lsh_module
from experiments.benchmark_worker import result_digest, select_sample
from src.data.ground_truth import load_ground_truth
from src.data.sift1m import ROOT, load_config, load_subset, prepare, sha256, write_json
from src.metrics import recall_at_k
from src.search.common import validate_search_result
from src.search.faiss_flat import FlatSearch
from src.search.registry import create_index

REFERENCE = ROOT / "outputs/benchmark_m3/reference"
OUTPUT_ROOT = ROOT / "outputs/supplementary"
SIZES = (10000, 100000, 500000, 1000000)
METHODS = ("exact", "flat", "lsh", "hnsw", "ivf")
FLAT_CONFIG = {"seed": 42, "num_threads": 1, "query_batch_size": 128, "rerank_candidates": 32}
SOURCES = ("experiments/supplementary.py", "experiments/benchmark_worker.py", "src/search/faiss_flat.py",
           "src/search/faiss_adapters.py", "src/search/exact.py", "src/search/lsh.py", "src/search/common.py",
           "src/metrics.py", "src/data/ground_truth.py", "src/data/sift1m.py")


@contextmanager
def clean_overhead():
    """Apply 1-thread limits once and turn per-call thread setup into no-ops."""
    with threadpool_limits(limits=1):
        previous = faiss.omp_get_max_threads()
        faiss.omp_set_num_threads(1)
        info = threadpool_info()
        patches = [(exact_module, "threadpool_limits", lambda *a, **k: nullcontext()),
                   (exact_module, "threadpool_info", lambda: info),
                   (lsh_module, "threadpool_limits", lambda *a, **k: nullcontext()),
                   (lsh_module, "threadpool_info", lambda: info),
                   (faiss_module, "faiss_threads", lambda count: nullcontext()),
                   (faiss_module, "threadpool_info", lambda: info)]
        originals = [(module, name, getattr(module, name)) for module, name, _ in patches]
        try:
            for module, name, value in patches:
                setattr(module, name, value)
            yield info
        finally:
            for module, name, value in originals:
                setattr(module, name, value)
            faiss.omp_set_num_threads(previous)


def candidate_count(index, k):
    count = min(len(index.base), max(k, index.rerank_candidates))
    if hasattr(index.index, "hnsw"):
        index.index.hnsw.efSearch = max(index.ef_search, count)
    return count


def faiss_core(index, queries, k):
    count = candidate_count(index, k)
    for start in range(0, len(queries), index.query_batch_size):
        index.index.search(queries[start:start + index.query_batch_size], count)


def timed(function, repeats):
    times = []
    for _ in range(repeats):
        start = perf_counter()
        function()
        times.append(perf_counter() - start)
    return times


def stats(times, count):
    median = float(np.median(times))
    return {"seconds": times, "median_seconds": median, "qps": count / median,
            "ms_per_query": 1000 * median / count, "cv": float(np.std(times) / median)}


def latency(function, queries, repeats):
    values = []
    for _ in range(repeats):
        for row in range(len(queries)):
            start = perf_counter()
            function(queries[row:row + 1])
            values.append(1000 * (perf_counter() - start))
    return {"ms": values, "p50_ms": float(np.median(values)), "p95_ms": float(np.percentile(values, 95))}


def reference_jobs(size, method):
    if method == "flat":
        return [{"directory": None, "variants": [FLAT_CONFIG], "reference_trials": [None]}]
    jobs = []
    for directory in sorted(REFERENCE.glob(f"eval_n{size}_{method}_*")):
        job = json.loads((directory / "job.json").read_text(encoding="utf-8"))
        result = json.loads((directory / "result.json").read_text(encoding="utf-8"))
        trials = {json.dumps(t["parameters"], sort_keys=True): t for t in result["trials"]}
        jobs.append({"directory": directory.relative_to(ROOT).as_posix(), "variants": job["variants"],
                     "build_seconds_reference": result["build_seconds"],
                     "reference_trials": [trials.get(json.dumps(v, sort_keys=True)) for v in job["variants"]]})
    return jobs


def measure_variant(index, method, queries, expected, data, k, config):
    warm, repeats, single_n = config["warmup_queries"], config["repeats"], config["single_latency_queries"]
    index.search(queries[:warm], k)
    holder = {}

    def run_wrapper():
        holder["result"] = index.search(queries, k)

    wrapper = stats(timed(run_wrapper, repeats), len(queries))
    result = holder["result"]
    validate_search_result(result, data["base"], queries, data["base_ids"], k)
    digest = result_digest(result)
    singles = queries[:single_n]
    row = {"recall_at_10": recall_at_k(result["original_ids"], expected, k), "batch_wrapper": wrapper,
           "single_wrapper": latency(lambda q: index.search(q, k), singles, repeats)}
    with clean_overhead() as info:
        row["clean_threadpools"] = [{"user_api": p["user_api"], "num_threads": p["num_threads"]} for p in info]
        index.search(queries[:warm], k)
        row["batch_clean"] = stats(timed(run_wrapper, repeats), len(queries))
        if result_digest(holder["result"]) != digest:
            raise ValueError("Clean-mode batch result differs from wrapper result")
        row["single_clean"] = latency(lambda q: index.search(q, k), singles, repeats)
        agree = all(np.array_equal(index.search(singles[r:r + 1], k)["original_ids"][0], result["original_ids"][r])
                    for r in range(len(singles)))
        row["single_batch_ids_agree"] = agree
        if method == "exact" and not agree:
            raise ValueError("Exact single-query result differs from batch")
        if hasattr(index, "index"):
            faiss_core(index, queries[:warm], k)
            row["batch_faiss_core"] = stats(timed(lambda: faiss_core(index, queries, k), repeats), len(queries))
            row["single_faiss_core"] = latency(lambda q: faiss_core(index, q, k), singles, repeats)
            row["rerank_share_of_clean_batch"] = 1 - row["batch_faiss_core"]["median_seconds"] / row["batch_clean"]["median_seconds"]
            row["requested_candidates"] = candidate_count(index, k)
    if "candidate_counts" in result:
        row["mean_candidates"] = float(result["candidate_counts"].mean())
    return row


def run_size(size, methods, config, prepared, out):
    path = out / f"size_{size}.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"size": size, "methods": {}}
    pending = [m for m in methods if m not in done["methods"]]
    if not pending:
        print(f"N={size}: already measured, reusing {path.name}", flush=True)
        return done
    data = load_subset(prepared, size, "evaluation")
    truth = load_ground_truth(prepared, size, config["truth_settings"], "evaluation")
    queries, expected, query_ids = select_sample(data, truth, config["positions"])
    if query_ids.tolist() != config["query_ids"]:
        raise ValueError("Evaluation query IDs differ from the reference run")
    for method in pending:
        entries = []
        for job in reference_jobs(size, method):
            index = FlatSearch() if method == "flat" else create_index(method)
            start = perf_counter()
            index.build(data["base"], job["variants"][0], original_ids=data["base_ids"])
            build = perf_counter() - start
            for params, reference in zip(job["variants"], job["reference_trials"]):
                if method == "hnsw":
                    index.ef_search, index.rerank_candidates = params["ef_search"], params["rerank_candidates"]
                elif method == "ivf":
                    index.index.nprobe, index.rerank_candidates = params["nprobe"], params["rerank_candidates"]
                row = measure_variant(index, method, queries, expected, data, config["k"], config)
                row.update(parameters=params, build_seconds=build, reference_directory=job["directory"])
                if reference:
                    row["reference"] = {"recall_at_10": reference["recall_at_10"], "qps": reference["qps"],
                                        "single_p50_ms": reference["single_p50_ms"],
                                        "build_seconds": job["build_seconds_reference"]}
                    row["recall_matches_reference"] = row["recall_at_10"] == reference["recall_at_10"]
                entries.append(row)
                print(f"N={size} {method} {json.dumps({k: v for k, v in params.items() if k not in ('seed', 'num_threads', 'query_batch_size')})}"
                      f" recall={row['recall_at_10']:.5f} qps={row['batch_wrapper']['qps']:.1f}/{row['batch_clean']['qps']:.1f}"
                      f" p50={row['single_wrapper']['p50_ms']:.2f}/{row['single_clean']['p50_ms']:.2f} ms", flush=True)
            del index
            gc.collect()
        done["methods"][method] = entries
        write_json(path, done)
    return done


def flatten(results):
    rows = []
    for size_result in results:
        size = size_result["size"]
        exact = size_result["methods"]["exact"][0]
        flat = size_result["methods"].get("flat", [None])[0]
        for method in METHODS:
            for entry in size_result["methods"].get(method, []):
                row = {"N": size, "method": method, "recall_at_10": entry["recall_at_10"],
                       "qps_wrapper": entry["batch_wrapper"]["qps"], "qps_clean": entry["batch_clean"]["qps"],
                       "ms_per_query_clean": entry["batch_clean"]["ms_per_query"],
                       "cv_clean": entry["batch_clean"]["cv"],
                       "qps_faiss_core": entry.get("batch_faiss_core", {}).get("qps"),
                       "rerank_share": entry.get("rerank_share_of_clean_batch"),
                       "single_p50_wrapper_ms": entry["single_wrapper"]["p50_ms"],
                       "single_p95_wrapper_ms": entry["single_wrapper"]["p95_ms"],
                       "single_p50_clean_ms": entry["single_clean"]["p50_ms"],
                       "single_p95_clean_ms": entry["single_clean"]["p95_ms"],
                       "single_p50_faiss_core_ms": entry.get("single_faiss_core", {}).get("p50_ms"),
                       "speedup_vs_exact_numpy": entry["batch_clean"]["qps"] / exact["batch_clean"]["qps"],
                       "speedup_vs_faiss_flat": entry["batch_clean"]["qps"] / flat["batch_clean"]["qps"] if flat else None,
                       "build_seconds": entry["build_seconds"],
                       "reference_recall": entry.get("reference", {}).get("recall_at_10"),
                       "recall_matches_reference": entry.get("recall_matches_reference"),
                       "reference_qps_other_machine": entry.get("reference", {}).get("qps"),
                       "reference_single_p50_ms_other_machine": entry.get("reference", {}).get("single_p50_ms"),
                       "single_batch_ids_agree": entry["single_batch_ids_agree"],
                       "parameters": json.dumps(entry["parameters"], sort_keys=True)}
                rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-name", default="supp-01")
    parser.add_argument("--sizes", type=int, nargs="+", default=list(SIZES))
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=METHODS)
    args = parser.parse_args()
    if "exact" not in args.methods:
        raise SystemExit("exact is required as the speedup baseline")
    reference_manifest = json.loads((REFERENCE / "manifest.json").read_text(encoding="utf-8"))
    prepared = prepare(load_config(ROOT / "config/sift1m.json"))
    if not reference_manifest["prepared_fingerprint"].startswith(prepared.name):
        raise ValueError("Prepared dataset differs from the reference run")
    sample_job = json.loads(next(REFERENCE.glob("eval_n10000_exact_0")).joinpath("job.json").read_text(encoding="utf-8"))
    config = {key: sample_job[key] for key in ("k", "warmup_queries", "repeats", "single_latency_queries", "truth_settings")}
    config.update(positions=reference_manifest["samples"]["evaluation"]["positions"],
                  query_ids=reference_manifest["samples"]["evaluation"]["original_query_ids"])
    out = OUTPUT_ROOT / args.run_name
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "manifest.json", {
        "purpose": "Supplementary D1-D3 measurements; complements, does not replace, outputs/benchmark_m3/reference",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "reference_manifest_sha256": sha256(REFERENCE / "manifest.json"),
        "reference_selection_sha256": sha256(REFERENCE / "selection.json"),
        "prepared_fingerprint": reference_manifest["prepared_fingerprint"],
        "reused_from_reference": ["frozen parameters from eval_*/job.json", "256 evaluation query positions/IDs",
                                  "ground-truth settings", "warm-up/repeats/single-query counts"],
        "not_remeasured": ["peak RSS", "adapter bundle size"],
        "measurement": {"wrapper": "adapter.search as in M3 (per-call thread setup + threadpool_info)",
                        "clean": "same adapter.search; thread limits applied once outside the timer; per-call setup patched to no-ops",
                        "faiss_core": "Faiss index.search only (no Python rerank, no validation)",
                        "process": "one process per run; methods measured sequentially, index freed between methods"},
        "config": config | {"positions": "see reference manifest", "query_ids": "see reference manifest"},
        "flat_config": FLAT_CONFIG, "python": platform.python_version(), "numpy": np.__version__,
        "faiss": faiss.__version__, "psutil": psutil.__version__, "platform": platform.platform(),
        "processor": platform.processor(), "physical_memory_bytes": psutil.virtual_memory().total,
        "logical_cpus": psutil.cpu_count(), "source_sha256": {name: sha256(ROOT / name) for name in SOURCES}})
    results = [run_size(size, args.methods, config, prepared, out) for size in args.sizes]
    rows = flatten(results)
    with (out / "metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_json(OUTPUT_ROOT / "latest.json", {"run": out.relative_to(ROOT).as_posix()})
    print(f"Wrote {len(rows)} rows to {(out / 'metrics.csv').relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
