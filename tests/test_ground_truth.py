from pathlib import Path
import tempfile
import unittest

import h5py
import numpy as np

from src.data.ground_truth import _assert_sift_integer_vectors, generate, load_ground_truth, read_settings, verify
from src.data.sift1m import ROOT, load_config, load_subset, prepare


class GroundTruthTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        raw = self.root / "fixture.hdf5"
        # Many exact boundary ties; publisher deliberately chooses larger IDs.
        base = np.repeat(np.arange(6, dtype=np.float32), 3)[:, None]
        queries = np.array([[0], [1], [2], [3], [4], [5]], dtype=np.float32)
        distance = np.abs(queries - base.T)
        published = np.array([np.lexsort((-np.arange(len(base)), row))[:5] for row in distance])
        with h5py.File(raw, "w") as f:
            f.attrs["distance"] = "euclidean"
            f["train"], f["test"] = base, queries
            f["neighbors"] = published
            f["distances"] = np.take_along_axis(distance, published, axis=1)
        config = load_config(ROOT / "config/sift1m.json")
        config.update(raw_path=str(raw), processed_dir=str(self.root / "prepared"),
                      base_count=18, query_count=6, dimension=1, ground_truth_k=5,
                      subset_sizes=[8, 18], search_k=2, tuning_query_count=2)
        self.prepared = prepare(config)
        self.settings = read_settings(ROOT / "config/ground_truth.json")
        self.settings.update(k=2, query_batch_size=2, base_chunk_size=3, output_dir=str(self.root / "truth"))

    def test_subset_oracle_cache_and_query_alignment(self):
        folder = generate(self.prepared, 8, self.settings)
        self.assertEqual(generate(self.prepared, 8, self.settings), folder)
        report = verify(self.prepared, 8, self.settings)
        self.assertEqual(report["status"], "passed")
        self.assertIsNone(report["fullset_reference"])
        for split in ("tuning", "evaluation"):
            data = load_subset(self.prepared, 8, split)
            truth = load_ground_truth(self.prepared, 8, self.settings, split)
            np.testing.assert_array_equal(truth["query_ids"], data["query_ids"])
            distances = np.sum((data["queries"][:, None] - data["base"][None]) ** 2, axis=2)
            expected = np.array([np.lexsort((data["base_ids"], row))[:2] for row in distances])
            np.testing.assert_array_equal(truth["original_ids"], data["base_ids"][expected])

    def test_fullset_accepts_only_boundary_tie_differences(self):
        generate(self.prepared, 18, self.settings)
        report = verify(self.prepared, 18, self.settings)
        comparison = report["fullset_reference"]
        self.assertEqual(comparison["boundary_tie_differing_rows"], 6)
        self.assertLess(comparison["strict_id_recall_at_k"], 1)
        self.assertTrue(comparison["all_exact_ranked_distances_match"])

    def test_cache_invalidation_and_corruption(self):
        folder = generate(self.prepared, 8, self.settings)
        different = generate(self.prepared, 8, {**self.settings, "k": 3})
        self.assertNotEqual(folder, different)
        (folder / "topk.npz").write_bytes(b"broken")
        with self.assertRaisesRegex(ValueError, "checksum"):
            generate(self.prepared, 8, self.settings)

    def test_sift_integer_distance_precondition(self):
        _assert_sift_integer_vectors(np.array([[0, 255], [128, 1]], dtype=np.float32))
        for value in (0.5, -1, 256, np.nan, np.inf):
            with self.assertRaises(ValueError):
                _assert_sift_integer_vectors(np.array([[value]], dtype=np.float64))

    def test_reject_unknown_subset_and_incorrect_reference(self):
        with self.assertRaises(ValueError):
            generate(self.prepared, 7, self.settings)
        generate(self.prepared, 18, self.settings)
        reference = self.prepared / "fullset_distances.npy"
        distances = np.load(reference)
        distances[0, 0] = 20
        np.save(reference, distances)
        with self.assertRaisesRegex(ValueError, "distance mismatch"):
            verify(self.prepared, 18, self.settings)


if __name__ == "__main__":
    unittest.main()
