import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from io import BytesIO

import h5py
import numpy as np

from src.data.sift1m import download, load_config, load_subset, prepare, validate


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / "fixture.hdf5"
        self.config = load_config(Path(__file__).resolve().parents[1] / "config/sift1m.json")
        self.config.update(raw_path=str(self.raw), processed_dir=str(self.root / "processed"),
                           base_count=20, query_count=6, dimension=4, ground_truth_k=3,
                           subset_sizes=[5, 10, 20], search_k=3, tuning_query_count=2, chunk_rows=3)
        self.base = np.arange(80, dtype=np.float32).reshape(20, 4)
        with h5py.File(self.raw, "w") as f:
            f.attrs["distance"] = "euclidean"
            f["train"] = self.base
            f["test"] = self.base[:6] + 0.25
            distances = np.linalg.norm(self.base[None] - f["test"][:][:, None], axis=2)
            ids = np.argsort(distances, axis=1)[:, :3]
            f["neighbors"] = ids
            f["distances"] = np.take_along_axis(distances, ids, axis=1)

    def test_nested_subsets_disjoint_queries_and_mapping(self):
        folder = prepare(self.config)
        small = load_subset(folder, 5, "tuning")
        large = load_subset(folder, 20)
        self.assertTrue(set(small["base_ids"]) <= set(large["base_ids"]))
        self.assertFalse(set(small["query_ids"]) & set(large["query_ids"]))
        self.assertEqual(set(small["query_ids"]) | set(large["query_ids"]), set(range(6)))
        np.testing.assert_array_equal(small["base"], self.base[small["base_ids"]])
        self.assertNotIn("neighbors", small)
        self.assertEqual(small["base"].dtype, np.float32)
        self.assertEqual(prepare(self.config), folder)
        other = copy.deepcopy(self.config)
        other["processed_dir"] = str(self.root / "other")
        repeat = prepare(other)
        np.testing.assert_array_equal(np.load(folder / "base_ids_5.npy"), np.load(repeat / "base_ids_5.npy"))

    def test_reject_invalid_source_and_checksum(self):
        bad = {**self.config, "expected_sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            validate(self.raw, bad)
        with h5py.File(self.raw, "r+") as f:
            f["train"][1, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "Nonfinite"):
            validate(self.raw, self.config)

    def test_reject_out_of_range_ground_truth(self):
        with h5py.File(self.raw, "r+") as f:
            f["neighbors"][0, 0] = 20
        with self.assertRaisesRegex(ValueError, "outside"):
            validate(self.raw, self.config)

    def test_cache_detects_corruption(self):
        folder = prepare(self.config)
        (folder / "base_ids_5.npy").write_bytes(b"corrupted")
        with self.assertRaisesRegex(ValueError, "modified"):
            prepare(self.config)

    def test_download_is_atomic_and_reusable(self):
        target = self.root / "download.hdf5"
        config = {**self.config, "raw_path": str(target)}
        payload = self.raw.read_bytes()
        response = BytesIO(payload)
        response.headers = {"Content-Length": str(len(payload))}
        with patch("src.data.sift1m.urlopen", return_value=response) as network:
            download(config)
            download(config)
            self.assertEqual(network.call_count, 1)
        self.assertEqual(target.read_bytes(), payload)
        self.assertFalse(target.with_suffix(".hdf5.part").exists())
        metadata = json.loads(target.with_suffix(".manifest.json").read_text())
        self.assertEqual(metadata["origin"], "download")
        self.assertIsNotNone(metadata["acquired_at_utc"])

    def test_interrupted_download_never_publishes_raw_file(self):
        target = self.root / "incomplete.hdf5"
        config = {**self.config, "raw_path": str(target)}
        response = BytesIO(b"short")
        response.headers = {"Content-Length": "1000"}
        with patch("src.data.sift1m.urlopen", return_value=response):
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                download(config)
        self.assertFalse(target.exists())
        self.assertFalse(target.with_suffix(".hdf5.part").exists())


if __name__ == "__main__":
    unittest.main()
