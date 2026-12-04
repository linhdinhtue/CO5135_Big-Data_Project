import unittest

import numpy as np

from src.search.common import SearchIndex, validate_search_result
from src.search.exact import ExactSearch
from src.search.faiss_flat import FlatSearch


class FaissFlatTest(unittest.TestCase):
    def test_matches_exact_on_continuous_data(self):
        rng = np.random.default_rng(11)
        base = rng.normal(size=(500, 16)).astype(np.float32)
        queries = rng.normal(size=(20, 16)).astype(np.float32)
        ids = rng.permutation(500) + 7
        flat = FlatSearch().build(base, {"query_batch_size": 6}, original_ids=ids)
        self.assertIsInstance(flat, SearchIndex)
        exact = ExactSearch().build(base, {"query_batch_size": 6, "base_chunk_size": 97}, original_ids=ids)
        got, want = flat.search(queries, 10), exact.search(queries, 10)
        self.assertEqual(validate_search_result(got, base, queries, ids, 10)["status"], "passed")
        np.testing.assert_array_equal(got["original_ids"], want["original_ids"])
        np.testing.assert_allclose(got["squared_distances"], want["squared_distances"], rtol=1e-12)

    def test_canonical_ties_when_all_candidates_reranked(self):
        rng = np.random.default_rng(7)
        base = rng.integers(0, 50, (160, 8)).astype(np.float32)
        queries = base[:7] + 1
        ids = rng.permutation(160) + 1000
        flat = FlatSearch().build(base, {"rerank_candidates": 160}, original_ids=ids)
        exact = ExactSearch().build(base, {}, original_ids=ids)
        np.testing.assert_array_equal(flat.search(queries, 10)["original_ids"], exact.search(queries, 10)["original_ids"])

    def test_single_query_matches_batch(self):
        rng = np.random.default_rng(3)
        base = rng.normal(size=(200, 8)).astype(np.float32)
        flat = FlatSearch().build(base, {})
        batch = flat.search(base[:5] + 0.01, 10)
        for row in range(5):
            single = flat.search(base[row:row + 1] + 0.01, 10)
            np.testing.assert_array_equal(single["original_ids"][0], batch["original_ids"][row])


if __name__ == "__main__":
    unittest.main()
