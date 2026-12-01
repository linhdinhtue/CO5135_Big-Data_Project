"""Tune, freeze, then evaluate in isolated sequential workers; resumable by run dir."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

import faiss
import numpy as np
import psutil

from src.data.sift1m import ROOT, load_config, prepare, resolve, sha256, write_json
from src.data.ground_truth import read_settings
from src.paths import portable, create_run_directory


def canonical(params):
    return json.dumps(params, sort_keys=True)


def choose_trials(trials, targets):
    """Fastest observed tuning trial satisfying each target; explicit failure otherwise."""
    chosen = {}
    for target in targets:
        qualified = [trial for trial in trials if trial["recall_at_10"] >= target]
        best = min(qualified, key=lambda t: t["median_seconds"]) if qualified else max(trials, key=lambda t: t["recall_at_10"])
        chosen[str(target)] = {"target_met_on_tuning": bool(qualified), "parameters": best["parameters"],
                               "tuning_recall": best["recall_at_10"], "tuning_seconds": best["median_seconds"]}
    return chosen


def distinct_parameters(selected):
    result = []
    for selection in selected.values():
        params = selection["parameters"]
        if params not in result:
            result.append(params)
    return result


def run_worker(directory, job):
    job = portable(job)
    directory.mkdir(parents=True, exist_ok=True)
    job_path = directory / "job.json"
    result_path = directory / "result.json"
    if job_path.exists():
        if json.loads(job_path.read_text()) != job:
            raise ValueError(f"Resume job changed: {directory}")
        if result_path.exists():
            result = json.loads(result_path.read_text())
            if result["status"] == "passed":
                if result["job_sha256"] != sha256(job_path):
                    raise ValueError("Job checksum mismatch")
                for trial in result["trials"]:
                    if sha256(directory / trial["artifact"]) != trial["artifact_sha256"]:
                        raise ValueError("Result artifact checksum mismatch")
                print(f"Cached {directory.name}", flush=True)
                return result
    write_json(job_path, job)
    print(f"Starting {directory.name}", flush=True)
    with (directory / "worker.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen([sys.executable, "-m", "experiments.benchmark_worker", str(job_path)], cwd=ROOT,
                                   stdout=log, stderr=subprocess.STDOUT)
        while True:
            try:
                code = process.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                print(f"Running {directory.name}; log={directory / 'worker.log'}", flush=True)
    if code != 0:
        raise RuntimeError(f"Worker failed {directory}; inspect worker.log")
    return json.loads(result_path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--resume", type=Path)
    mode.add_argument("--run-name", help="Readable name for a new run; default run-001, run-002, ...")
    args = parser.parse_args()
    config = json.loads((ROOT / "config/benchmark_m3.json").read_text())
    data_config = load_config(ROOT / "config/sift1m.json")
    prepared = prepare(data_config)
    source_paths = list((ROOT / "src/search").glob("*.py")) + [ROOT / "src/metrics.py", ROOT / "experiments/benchmark_worker.py", Path(__file__)]
    source_paths += [ROOT / "src/paths.py", ROOT / "src/data/sift1m.py"]
    sources = {p.relative_to(ROOT).as_posix(): sha256(p) for p in source_paths}
    if args.resume:
        folder = resolve(args.resume)
        manifest = json.loads((folder / "manifest.json").read_text())
        if manifest["config"] != config or manifest["source_sha256"] != sources:
            raise ValueError("Config/source changed: cannot mix results in an existing run")
    else:
        folder = create_run_directory(resolve(config["output_dir"]), args.run_name)
        samples = {}
        for offset, split in enumerate(("tuning", "evaluation")):
            ids = np.load(prepared / f"{split}_query_ids.npy")
            count = config[f"{split}_queries"]
            if not 0 < count <= len(ids):
                raise ValueError("Query sample exceeds split size")
            positions = np.random.default_rng(config["sample_seed"] + offset).permutation(len(ids))[:count]
            samples[split] = {"positions": positions.tolist(), "original_query_ids": ids[positions].tolist()}
        if set(samples["tuning"]["original_query_ids"]) & set(samples["evaluation"]["original_query_ids"]):
            raise ValueError("Query leakage")
        manifest = {"config": config, "source_sha256": sources, "samples": samples,
                    "created_at_utc": datetime.now(timezone.utc).isoformat(),
                    "prepared_fingerprint": json.loads((prepared / "manifest.json").read_text())["fingerprint"],
                    "python": platform.python_version(), "numpy": np.__version__, "faiss": faiss.__version__, "psutil": psutil.__version__,
                    "platform": platform.platform(), "processor": platform.processor(), "physical_memory_bytes": psutil.virtual_memory().total,
                    "selection_policy": "pilot on 1000 tuning queries; per-N tuning 256 queries; freeze all N/method selections before evaluation",
                    "timing_scope": "in-memory search including candidate generation/rerank; excludes data loading, index build, validation and serialization"}
        write_json(folder / "manifest.json", manifest)
    write_json(resolve(config["output_dir"]) / "latest.json", {"run_dir": str(folder.relative_to(ROOT))})
    print(f"RUN {folder}", flush=True)
    common = {"seed": config["seed"], "num_threads": config["num_threads"], "query_batch_size": config["query_batch_size"]}
    pilot_path = resolve(config["output_dir"]) / "lsh_pilot.json"
    pilot = json.loads(pilot_path.read_text())
    if any(pilot["source_sha256"].get(name) != digest for name, digest in sources.items() if name.startswith("src") and "search" in name):
        raise ValueError("Pilot source does not match current adapters")
    pilot_trials = [{"recall_at_10": t["recall"], "median_seconds": t["search_seconds"], "parameters": t["parameters"]} for t in pilot["trials"]]
    lsh_candidates = distinct_parameters(choose_trials(pilot_trials, config["targets"]))
    # Include a lower-work alternative if pilot found one >= 0.85; only tuning evidence.
    near = [t for t in pilot_trials if t["recall_at_10"] >= 0.85]
    if near:
        economical = min(near, key=lambda t: t["median_seconds"])["parameters"]
        if economical not in lsh_candidates:
            lsh_candidates.append(economical)
    selection_path = folder / "selection.json"
    if selection_path.exists():
        selection = json.loads(selection_path.read_text())
        if selection["pilot_sha256"] != sha256(pilot_path):
            raise ValueError("Pilot changed since selection freeze")
    else:
        selection = {"pilot_sha256": sha256(pilot_path), "by_size": {}}
        for size in config["subset_sizes"]:
            by_method = {}
            for method in ("lsh", "hnsw", "ivf"):
                if method == "lsh":
                    groups = [[{**common, **p}] for p in lsh_candidates]
                elif method == "hnsw":
                    groups = [[{**common, "M": 16, "ef_construction": 100, "ef_search": ef, "rerank_candidates": 10} for ef in config["hnsw_ef_search_grid"]]]
                else:
                    nlist = min(size, max(100, int(np.sqrt(size))))
                    groups = [[{**common, "nlist": nlist, "nprobe": probe, "train_size": min(size, 100000),
                                "train_iterations": 20, "rerank_candidates": 32}
                               for probe in sorted({min(nlist, value) for value in config["ivf_nprobe_grid"]})]]
                trials = []
                for number, variants in enumerate(groups):
                    job = {"stage": "tuning", "method": method, "size": size, "variants": variants,
                           "prepared": str(prepared), "truth_settings": read_settings(ROOT / "config/ground_truth.json"),
                           "source_sha256": sources, "sample_positions": manifest["samples"]["tuning"]["positions"],
                           "k": config["k"], "warmup_queries": config["warmup_queries"], "repeats": 1, "single_latency_queries": 0}
                    result = run_worker(folder / f"tune_n{size}_{method}_{number}", job)
                    trials.extend(result["trials"])
                by_method[method] = choose_trials(trials, config["targets"])
                write_json(folder / "tuning_progress.json", {**selection, "current_size": size, "current_methods": by_method})
            by_method["exact"] = {"baseline": {"parameters": {**common, "base_chunk_size": 32768}, "target_met_on_tuning": True}}
            selection["by_size"][str(size)] = by_method
        selection["frozen_at_utc"] = datetime.now(timezone.utc).isoformat()
        write_json(selection_path, selection)
    print("All selections frozen; starting held-out evaluation", flush=True)
    results = []
    for size in config["subset_sizes"]:
        for method in ("exact", "lsh", "hnsw", "ivf"):
            variants = distinct_parameters(selection["by_size"][str(size)][method])
            # Separate LSH builds because its selected parameters define different tables.
            groups = [[p] for p in variants] if method == "lsh" else [variants]
            for number, group in enumerate(groups):
                job = {"stage": "evaluation", "method": method, "size": size, "variants": group,
                       "prepared": str(prepared), "truth_settings": read_settings(ROOT / "config/ground_truth.json"),
                       "source_sha256": sources, "sample_positions": manifest["samples"]["evaluation"]["positions"],
                       "k": config["k"], "warmup_queries": config["warmup_queries"], "repeats": config["repeats"],
                       "single_latency_queries": config["single_latency_queries"], "selection_path": str(selection_path), "selection_sha256": sha256(selection_path)}
                directory = folder / f"eval_n{size}_{method}_{number}"
                result = run_worker(directory, job)
                results.append({"directory": str(directory.relative_to(ROOT)), "result": result})
                write_json(folder / "evaluation_progress.json", {"completed_jobs": results})
    write_json(folder / "summary.json", {"status": "completed", "manifest_sha256": sha256(folder / "manifest.json"),
                                         "selection_sha256": sha256(selection_path), "results": results})
    print(f"M3 complete: {folder}", flush=True)


if __name__ == "__main__":
    main()
