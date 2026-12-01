"""One isolated process for a tuning or evaluation job."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import pickle
import tempfile
import threading
from time import perf_counter

import faiss
import numpy as np
import psutil

from src.data.sift1m import ROOT, load_subset, write_json, sha256
from src.paths import resolve_path
from src.data.ground_truth import load_ground_truth
from src.metrics import recall_at_k
from src.search.registry import create_index
from src.search.common import validate_search_result


class MemorySampler:
    def __init__(self, interval=0.02):
        self.process = psutil.Process()
        self.interval = interval
        self.phase = "load"
        self.peaks = {}
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def sample(self):
        rss = self.process.memory_info().rss
        phase = self.phase
        self.peaks[phase] = max(self.peaks.get(phase, 0), rss)
        return rss

    def _run(self):
        while not self.stop_event.wait(self.interval):
            self.sample()

    def start(self):
        self.sample()
        self.thread.start()

    def set_phase(self, phase):
        self.phase = phase
        self.sample()

    def stop(self):
        self.stop_event.set()
        self.thread.join()
        self.sample()


def serialize_size(index, method):
    """Measure an actual uncompressed adapter-state bundle, then remove scratch files."""
    scratch = ROOT / "tmp/benchmark_serialization"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        directory = Path(directory)
        if method == "exact":
            np.savez(directory / "state.npz", base=index.base, origin=index.origin,
                     base_norms=index.base_norms, original_ids=index.original_ids)
        elif method == "lsh":
            with (directory / "state.pkl").open("wb") as stream:
                pickle.dump(index.__dict__, stream, protocol=5)
        else:
            faiss.write_index(index.index, str(directory / "index.faiss"))
            np.savez(directory / "rerank_state.npz", base=index.base, original_ids=index.original_ids)
        paths = sorted(directory.iterdir())
        return {"adapter_bundle_bytes": sum(path.stat().st_size for path in paths),
                "format": "uncompressed index plus rerank base/ID state; not RSS",
                "files": {path.name: {"bytes": path.stat().st_size, "sha256": sha256(path)} for path in paths},
                "retained": False}


def select_sample(data, truth, positions):
    positions = np.asarray(positions, dtype=np.int64)
    if positions.ndim != 1 or len(np.unique(positions)) != len(positions) or (positions < 0).any() or (positions >= len(data["queries"])).any():
        raise ValueError("Invalid query sample positions")
    np.testing.assert_array_equal(data["query_ids"], truth["query_ids"])
    return data["queries"][positions], truth["original_ids"][positions], data["query_ids"][positions]


def result_digest(result):
    digest = hashlib.sha256()
    for key in ("local_ids", "original_ids", "squared_distances"):
        digest.update(np.ascontiguousarray(result[key]).tobytes())
    return digest.hexdigest()


def run_job(job_path):
    job_path = Path(job_path)
    job = json.loads(job_path.read_text(encoding="utf-8"))
    for name, expected in job["source_sha256"].items():
        if sha256(ROOT / name) != expected:
            raise ValueError(f"Source changed after job freeze: {name}")
    if job["stage"] == "evaluation":
        if sha256(resolve_path(job["selection_path"])) != job["selection_sha256"]:
            raise ValueError("Frozen selection changed")
    output = job_path.parent
    sampler = MemorySampler()
    sampler.start()
    split = "tuning" if job["stage"] == "tuning" else "evaluation"
    prepared = resolve_path(job["prepared"])
    data = load_subset(prepared, job["size"], split)
    truth = load_ground_truth(prepared, job["size"], job["truth_settings"], split)
    queries, expected, query_ids = select_sample(data, truth, job["sample_positions"])
    report = {"status": "running", "stage": job["stage"], "method": job["method"], "size": job["size"],
              "split": split, "query_ids": query_ids.tolist(), "job_sha256": sha256(job_path), "trials": []}
    try:
        sampler.set_phase("build")
        baseline = sampler.sample()
        index = create_index(job["method"])
        start = perf_counter()
        index.build(data["base"], job["variants"][0], original_ids=data["base_ids"])
        build_seconds = perf_counter() - start
        after_build = sampler.sample()
        report.update(build_seconds=build_seconds, build_repetitions=1, baseline_rss_bytes=baseline,
                      after_build_rss_bytes=after_build, observed_build_rss_delta_bytes=after_build - baseline,
                      metadata=getattr(index, "metadata", {}))
        for variant_number, params in enumerate(job["variants"]):
            if job["method"] == "hnsw":
                index.ef_search = params["ef_search"]
                index.rerank_candidates = params["rerank_candidates"]
            elif job["method"] == "ivf":
                index.index.nprobe = params["nprobe"]
                index.rerank_candidates = params["rerank_candidates"]
            sampler.set_phase(f"warmup_{variant_number}")
            index.search(queries[:job["warmup_queries"]], job["k"])
            times = []
            reference_digest = None
            recalls = []
            for repeat in range(job["repeats"]):
                sampler.set_phase(f"search_{variant_number}")
                start = perf_counter()
                result = index.search(queries, job["k"])
                elapsed = perf_counter() - start
                times.append(elapsed)
                sampler.sample()
                sampler.set_phase(f"validation_{variant_number}")
                validation = validate_search_result(result, data["base"], queries, data["base_ids"], job["k"])
                score = recall_at_k(result["original_ids"], expected, job["k"])
                recalls.append(score)
                digest = result_digest(result)
                if reference_digest is not None and reference_digest != digest:
                    raise ValueError("Search results changed between repetitions")
                reference_digest = digest
                if job["method"] == "exact" and score != 1:
                    raise ValueError("Exact does not match cached canonical ground truth")
                print(f"{job['stage']} N={job['size']} {job['method']} v{variant_number} repeat={repeat + 1} recall={score:.5f} seconds={elapsed:.3f}", flush=True)
            latency_ms = []
            single_recalls = []
            single_batch_agreement = []
            if job["stage"] == "evaluation":
                sampler.set_phase(f"single_query_{variant_number}")
                for repeat in range(job["repeats"]):
                    for row in range(min(job["single_latency_queries"], len(queries))):
                        start = perf_counter()
                        single = index.search(queries[row:row + 1], job["k"])
                        latency_ms.append((perf_counter() - start) * 1000)
                        validate_search_result(single, data["base"], queries[row:row + 1], data["base_ids"], job["k"])
                        single_recalls.append(recall_at_k(single["original_ids"], expected[row:row + 1], job["k"]))
                        agreement = np.array_equal(single["original_ids"][0], result["original_ids"][row])
                        single_batch_agreement.append(bool(agreement))
                        if job["method"] == "exact" and not agreement:
                            raise ValueError("Exact single-query result differs from batch")
            artifact = output / f"result_{variant_number}.npz"
            np.savez(artifact, **result, query_ids=query_ids)
            trial = {"parameters": params, "recall_at_10": recalls[-1], "repeat_recalls": recalls,
                     "search_seconds": times, "median_seconds": float(np.median(times)),
                     "std_seconds": float(np.std(times)), "min_seconds": min(times), "max_seconds": max(times),
                     "qps": len(queries) / float(np.median(times)),
                     "amortized_batch_ms_per_query": 1000 * float(np.median(times)) / len(queries),
                     "single_latency_ms": latency_ms,
                     "single_p50_ms": float(np.median(latency_ms)) if latency_ms else None,
                     "single_p95_ms": float(np.percentile(latency_ms, 95)) if latency_ms else None,
                     "single_query_mean_recall": float(np.mean(single_recalls)) if single_recalls else None,
                     "single_query_batch_ids_agree": all(single_batch_agreement),
                     "validation": validation, "repeat_results_identical": True,
                     "artifact": artifact.name, "artifact_sha256": sha256(artifact),
                     "runtime": getattr(index, "last_search_metadata", {}), "threadpools": getattr(index, "threadpools", [])}
            if "candidate_counts" in result:
                trial["mean_candidates"] = float(result["candidate_counts"].mean())
                trial["candidate_fraction"] = trial["mean_candidates"] / job["size"]
            report["trials"].append(trial)
            write_json(output / "result.json", report)
        # Capture compute memory before serialization (serialization can inflate peak).
        sampler.stop()
        report["memory"] = {"sample_interval_seconds": sampler.interval, "phase_peak_rss_bytes": sampler.peaks,
                            "compute_peak_rss_bytes": max(sampler.peaks.values()),
                            "os_lifetime_peak_before_serialization_bytes": getattr(sampler.process.memory_info(), "peak_wset", None),
                            "note": "absolute process RSS includes Python, input vectors and index; sampled peaks may miss brief spikes"}
        if job["stage"] == "evaluation":
            report["serialized_index"] = serialize_size(index, job["method"])
        report["status"] = "passed"
        write_json(output / "result.json", report)
        return report
    except Exception as error:
        if sampler.thread.is_alive():
            sampler.stop()
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        write_json(output / "result.json", report)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    run_job(parser.parse_args().job)
