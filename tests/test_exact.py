import unittest

import numpy as np

from src.metrics import recall_at_k
from src.search.exact import ExactSearch


class ExactSearchTest(unittest.TestCase):
    def test_matches_independent_oracle_and_chunk_invariance(self):
        rng = np.random.default_rng(12)
        base = rng.normal(size=(31, 7))
        queries = rng.normal(size=(9, 7))
        ids = rng.permutation(31) + 100
        distances = np.sum((queries[:, None] - base[None]) ** 2, axis=2)
        for k in (1, 10, 31):
            expected = np.array([np.lexsort((ids, row))[:k] for row in distances])
            for batch, chunk in ((1, 1), (4, 6), (20, 100)):
                result = ExactSearch().build(base, {"query_batch_size": batch, "base_chunk_size": chunk}, original_ids=ids).search(queries, k)
                np.testing.assert_array_equal(result["local_ids"], expected)
                np.testing.assert_array_equal(result["original_ids"], ids[expected])
                np.testing.assert_allclose(result["squared_distances"], np.take_along_axis(distances, expected, axis=1), atol=1e-12)

    def test_boundary_ties_duplicates_and_original_id_order(self):
        base = np.array([[1, 0], [-1, 0], [0, 1], [0, -1], [1, 0], [2, 0]])
        ids = np.array([90, 70, 30, 10, 50, 20])
        for chunk in (1, 2, 4, 100):
            result = ExactSearch().build(base, {"base_chunk_size": chunk}, original_ids=ids).search([[0, 0]], 3)
            np.testing.assert_array_equal(result["original_ids"], [[10, 30, 50]])
            np.testing.assert_array_equal(result["squared_distances"], [[1, 1, 1]])

    def test_translated_data_and_owned_base(self):
        base = np.array([[1e10, 1e10], [1e10 + 1, 1e10], [1e10 + 2, 1e10]])
        index = ExactSearch().build(base)
        base[:] = 0
        result = index.search([[1e10 + 0.25, 1e10]], 3)
        np.testing.assert_array_equal(result["local_ids"], [[0, 1, 2]])
        np.testing.assert_array_equal(result["squared_distances"], [[0.0625, 0.5625, 3.0625]])

    def test_input_validation_empty_queries_and_thread_limit(self):
        with self.assertRaises(ValueError):
            ExactSearch().search([[0]], 1)
        for base in ([], [[np.nan]], [[np.inf]]):
            with self.assertRaises(ValueError):
                ExactSearch().build(base)
        with self.assertRaises(ValueError):
            ExactSearch().build([[0], [1]], original_ids=[1, 1])
        with self.assertRaises(ValueError):
            ExactSearch().build([[0]], {"base_chunk_size": 0})
        index = ExactSearch().build([[0], [1]])
        for queries, k in (([[0]], 3), ([[0]], 0), ([[np.nan]], 1), ([[0, 1]], 1)):
            with self.assertRaises(ValueError):
                index.search(queries, k)
        self.assertEqual(index.search(np.empty((0, 1)), 1)["local_ids"].shape, (0, 1))
        index.search([[0]], 1)
        self.assertTrue(all(pool["num_threads"] == 1 for pool in index.threadpools if pool["user_api"] == "blas"))

    def test_recall_missing_duplicates_and_perfect_match(self):
        truth = np.array([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(recall_at_k(truth, truth, 3), 1.0)
        self.assertEqual(recall_at_k(np.array([[1, 1, -1], [4, 9, 9]]), truth, 3), 1 / 3)
        self.assertEqual(recall_at_k(np.array([[1], [4]]), truth, 3), 1 / 3)
        with self.assertRaises(ValueError):
            recall_at_k(truth, np.array([[1, 1, 3], [4, 5, 6]]), 3)


if __name__ == "__main__":
    unittest.main()
