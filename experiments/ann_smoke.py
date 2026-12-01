"""Run a fixed-config correctness/recall smoke test, not the final speed benchmark."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
from time import perf_counter

import faiss
import numpy as np

from src.data.sift1m import ROOT, load_config, load_subset, prepare, resolve, sha256, write_json
from src.data.ground_truth import read_settings, load_ground_truth
from src.metrics import recall_at_k
from src.search.common import SearchIndex, validate_search_result
from src.search.registry import create_index
from src.paths import create_run_directory


def run(config_path, data_config_path, truth_config_path, run_name=None):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    if config["subset_size"] != 10000:
        raise ValueError("This smoke runner is intentionally limited to subset 10K")
    if config["splits"] != ["tuning", "evaluation"] or set(config["methods"]) != {"exact", "lsh", "hnsw", "ivf"}:
        raise ValueError("Smoke test must cover both splits and all four methods")
    settings = read_settings(truth_config_path)
    if settings["k"] != config["k"]:
        raise ValueError("Smoke k must match cached ground truth k")
    prepared = prepare(load_config(data_config_path))
    prepared_manifest = json.loads((prepared / "manifest.json").read_text(encoding="utf-8"))
    datasets = {split: load_subset(prepared, 10000, split) for split in config["splits"]}
    truths = {split: load_ground_truth(prepared, 10000, settings, split) for split in config["splits"]}
    for split in config["splits"]:
        np.testing.assert_array_equal(datasets[split]["query_ids"], truths[split]["query_ids"])
    data = datasets["tuning"]
    folder = create_run_directory(resolve(config["output_dir"]), run_name)
    run_id = folder.name
    summary = {"run_id": run_id, "created_at_utc": datetime.now(timezone.utc).isoformat(), "status": "running", "config": config,
               "prepared_fingerprint": prepared_manifest["fingerprint"], "ground_truth_config": settings,
               "numpy": np.__version__, "faiss": faiss.__version__, "python": platform.python_version(),
               "platform": platform.platform(), "processor": platform.processor(),
               "parameter_policy": "fixed presets selected before evaluation; no tuning in this run",
               "timing_note": "single smoke pass without warm-up/repeats; includes candidate reranking; not final benchmark",
               "source_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in sorted((ROOT / "src/search").glob("*.py"))},
               "methods": {}, "artifacts": {}}
    summary["source_sha256"]["experiments/ann_smoke.py"] = sha256(Path(__file__))
    summary["source_sha256"]["src/metrics.py"] = sha256(ROOT / "src/metrics.py")
    write_json(folder / "summary.json", summary)
    try:
        for method, parameters in config["methods"].items():
            params = {key: config[key] for key in ("seed", "num_threads", "query_batch_size")}
            params.update(parameters)
            print(f"Building {method} N=10000", flush=True)
            index = create_index(method)
            if not isinstance(index, SearchIndex):
                raise TypeError("Adapter does not implement SearchIndex")
            start = perf_counter()
            index.build(data["base"], params, original_ids=data["base_ids"])
            build_seconds = perf_counter() - start
            entry = {"parameters": params, "build_seconds": build_seconds,
                     "index_metadata": getattr(index, "metadata", {"method": "Exact float64 exhaustive L2"}), "splits": {}}
            summary["methods"][method] = entry
            if hasattr(index, "training_local_ids"):
                train_path = folder / f"{method}_training_ids.npz"
                np.savez(train_path, local_ids=index.training_local_ids, original_ids=data["base_ids"][index.training_local_ids])
                summary["artifacts"][train_path.name] = sha256(train_path)
            for split in config["splits"]:
                selected = datasets[split]
                start = perf_counter()
                result = index.search(selected["queries"], config["k"])
                seconds = perf_counter() - start
                validation = validate_search_result(result, selected["base"], selected["queries"], selected["base_ids"], config["k"])
                score = recall_at_k(result["original_ids"], truths[split]["original_ids"], config["k"])
                if method == "exact":
                    np.testing.assert_array_equal(result["original_ids"], truths[split]["original_ids"])
                    np.testing.assert_array_equal(result["squared_distances"], truths[split]["squared_distances"])
                result_path = folder / f"{method}_{split}.npz"
                np.savez(result_path, **result, query_ids=selected["query_ids"])
                summary["artifacts"][result_path.name] = sha256(result_path)
                metrics = {"query_count": len(selected["queries"]), "recall_at_10": score,
                           "search_seconds": seconds, "single_pass_qps": len(selected["queries"]) / seconds,
                           "validation": validation, "runtime": getattr(index, "last_search_metadata", {}),
                           "threadpools": getattr(index, "threadpools", [])}
                if "candidate_counts" in result:
                    counts = result["candidate_counts"]
                    metrics["candidates"] = {"min": int(counts.min()), "median": float(np.median(counts)),
                                             "mean": float(counts.mean()), "max": int(counts.max())}
                entry["splits"][split] = metrics
                print(f"{method}/{split}: recall={score:.6f}, missing={validation['queries_with_fewer_than_k']}, search={seconds:.3f}s", flush=True)
                write_json(folder / "summary.json", summary)
            del index
        summary["status"] = "passed"
        write_json(folder / "summary.json", summary)
        write_json(resolve(config["output_dir"]) / "latest.json", {"run_id": run_id, "summary": str((folder / "summary.json").relative_to(ROOT))})
        print(f"Smoke test passed: {folder}", flush=True)
        return summary
    except Exception as error:
        summary["status"] = "failed"
        summary["error"] = f"{type(error).__name__}: {error}"
        write_json(folder / "summary.json", summary)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config/ann_smoke_10k.json")
    parser.add_argument("--data-config", type=Path, default=ROOT / "config/sift1m.json")
    parser.add_argument("--truth-config", type=Path, default=ROOT / "config/ground_truth.json")
    parser.add_argument("--run-name", help="Readable name; default run-001, run-002, ...")
    args = parser.parse_args()
    run(args.config, args.data_config, args.truth_config, args.run_name)


if __name__ == "__main__":
    main()
