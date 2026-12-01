import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import h5py
import numpy as np

from experiments.benchmark_m3 import choose_trials, distinct_parameters
from experiments.benchmark_worker import select_sample, serialize_size, run_job
from src.data.sift1m import ROOT, load_config, prepare, write_json
from src.data.ground_truth import read_settings, generate
from src.search.registry import create_index


class BenchmarkTest(unittest.TestCase):
    def test_checkpoint_retries_transient_windows_file_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "checkpoint.json"
            write_json(target, {"old": True})
            replace = Path.replace
            attempts = []
            def transient(source, destination):
                attempts.append(1)
                if len(attempts) < 3:
                    self.assertEqual(json.loads(target.read_text()), {"old": True})
                    raise PermissionError("temporary OneDrive lock")
                return replace(source, destination)
            with patch.object(Path, "replace", transient), patch("src.data.sift1m.time.sleep"):
                write_json(target, {"new": True})
            self.assertEqual(len(attempts), 3)
            self.assertEqual(json.loads(target.read_text()), {"new": True})

    def test_selection_uses_only_qualified_tuning_candidates(self):
        trials = [{"recall_at_10": .8, "median_seconds": .1, "parameters": {"id": 1}},
                  {"recall_at_10": .91, "median_seconds": 1., "parameters": {"id": 2}},
                  {"recall_at_10": .97, "median_seconds": 2., "parameters": {"id": 3}}]
        selected = choose_trials(trials, [.9, .95, .99])
        self.assertEqual(selected["0.9"]["parameters"]["id"], 2)
        self.assertEqual(selected["0.95"]["parameters"]["id"], 3)
        self.assertFalse(selected["0.99"]["target_met_on_tuning"])
        self.assertEqual(len(distinct_parameters(selected)), 2)

    def test_query_sampling_preserves_ids_and_rejects_leakage_misalignment(self):
        data = {"queries": np.arange(12).reshape(6, 2), "query_ids": np.arange(6) + 100}
        truth = {"original_ids": np.arange(12).reshape(6, 2), "query_ids": data["query_ids"].copy()}
        _, _, ids = select_sample(data, truth, [4, 1])
        np.testing.assert_array_equal(ids, [104, 101])
        for positions in ([1, 1], [-1], [6]):
            with self.assertRaises(ValueError):
                select_sample(data, truth, positions)
        truth["query_ids"] = truth["query_ids"][::-1]
        with self.assertRaises(AssertionError):
            select_sample(data, truth, [0])

    def test_actual_serialized_bundle_sizes(self):
        base = np.arange(160, dtype=np.float32).reshape(80, 2)
        configs = {"exact": {}, "lsh": {"num_tables": 2}, "hnsw": {"M": 4}, "ivf": {"nlist": 2, "nprobe": 1}}
        for method, config in configs.items():
            index = create_index(method).build(base, config)
            measured = serialize_size(index, method)
            self.assertGreater(measured["adapter_bundle_bytes"], 0)
            self.assertEqual(measured["adapter_bundle_bytes"], sum(info["bytes"] for info in measured["files"].values()))
            self.assertFalse(measured["retained"])

    def test_worker_repeats_validates_and_measures_memory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "test.hdf5"
            base = np.arange(40, dtype=np.float32).reshape(20, 2)
            queries = base[:6].copy()
            distance = np.linalg.norm(queries[:, None] - base[None], axis=2)
            neighbors = np.argsort(distance, axis=1)[:, :3]
            with h5py.File(raw, "w") as f:
                f.attrs["distance"] = "euclidean"
                f["train"], f["test"] = base, queries
                f["neighbors"] = neighbors
                f["distances"] = np.take_along_axis(distance, neighbors, axis=1)
            config = load_config(ROOT / "config/sift1m.json")
            config.update(raw_path=str(raw), processed_dir=str(root / "prepared"), base_count=20,
                          query_count=6, dimension=2, ground_truth_k=3, subset_sizes=[20], search_k=2, tuning_query_count=2)
            prepared = prepare(config)
            settings = read_settings(ROOT / "config/ground_truth.json")
            settings.update(k=2, output_dir=str(root / "truth"))
            generate(prepared, 20, settings)
            selected = root / "selection.json"
            write_json(selected, {})
            from src.data.sift1m import sha256
            job = {"stage": "evaluation", "method": "exact", "size": 20, "prepared": str(prepared),
                   "truth_settings": settings, "sample_positions": [0, 1, 2, 3], "variants": [{}],
                   "source_sha256": {}, "k": 2, "warmup_queries": 1, "repeats": 3, "single_latency_queries": 2,
                   "selection_path": str(selected), "selection_sha256": sha256(selected)}
            path = root / "job.json"
            write_json(path, job)
            result = run_job(path)
            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["trials"][0]["repeat_recalls"], [1, 1, 1])
            self.assertEqual(len(result["trials"][0]["single_latency_ms"]), 6)
            self.assertGreater(result["memory"]["compute_peak_rss_bytes"], 0)
            self.assertGreater(result["serialized_index"]["adapter_bundle_bytes"], 0)
            job["selection_sha256"] = "bad"
            write_json(path, job)
            with self.assertRaisesRegex(ValueError, "selection changed"):
                run_job(path)


if __name__ == "__main__":
    unittest.main()
