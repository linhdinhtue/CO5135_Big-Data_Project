import copy
import unittest

import faiss
import numpy as np

from src.metrics import recall_at_k
from src.search.common import SearchIndex, validate_search_result
from src.search.exact import ExactSearch
from src.search.faiss_adapters import HNSWSearch, IVFSearch
from src.search.lsh import LSHSearch
from src.search.registry import create_index


class ANNTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(7)
        self.base = rng.integers(0, 50, (160, 8)).astype(np.float32)
        self.queries = self.base[:7] + 1
        self.ids = rng.permutation(160) + 1000
        self.configs = {
            "exact": {"query_batch_size": 3, "base_chunk_size": 31},
            "lsh": {"num_tables": 5, "hashes_per_table": 2, "bucket_width": 50, "query_batch_size": 3},
            "hnsw": {"M": 8, "ef_construction": 100, "ef_search": 160, "rerank_candidates": 160, "query_batch_size": 3},
            "ivf": {"nlist": 4, "nprobe": 4, "train_size": 160, "train_iterations": 8, "rerank_candidates": 160, "query_batch_size": 3},
        }

    def test_all_adapters_share_contract_and_correct_distances(self):
        for method, config in self.configs.items():
            with self.subTest(method=method):
                index = create_index(method)
                self.assertIsInstance(index, SearchIndex)
                self.assertIs(index.build(self.base, config, original_ids=self.ids), index)
                progress = []
                result = index.search(self.queries, 10, progress=lambda done, total: progress.append((done, total)))
                report = validate_search_result(result, self.base, self.queries, self.ids, 10)
                self.assertEqual(report["status"], "passed")
                self.assertEqual(progress[-1], (len(self.queries), len(self.queries)))
                self.assertEqual(index.search(np.empty((0, 8)), 10)["local_ids"].shape, (0, 10))

    def test_full_candidate_hnsw_and_ivf_match_independent_oracle(self):
        distances = np.sum((self.queries[:, None].astype(np.float64) - self.base[None]) ** 2, axis=2)
        expected = np.array([np.lexsort((self.ids, row))[:10] for row in distances])
        for method in ("hnsw", "ivf"):
            index = create_index(method).build(self.base, self.configs[method], original_ids=self.ids)
            result = index.search(self.queries, 10)
            np.testing.assert_array_equal(result["original_ids"], self.ids[expected])
            np.testing.assert_array_equal(result["squared_distances"], np.take_along_axis(distances, expected, axis=1))
            self.assertEqual(recall_at_k(result["original_ids"], self.ids[expected], 10), 1)

    def test_lsh_bucket_ties_are_deduplicated_and_sorted_by_original_id(self):
        base = np.zeros((20, 3), dtype=np.float32)
        ids = np.arange(20)[::-1] + 100
        index = LSHSearch().build(base, {"num_tables": 4}, original_ids=ids)
        result = index.search([[0, 0, 0]], 3)
        np.testing.assert_array_equal(result["original_ids"], [[100, 101, 102]])
        np.testing.assert_array_equal(result["squared_distances"], [[0, 0, 0]])
        self.assertEqual(result["candidate_counts"][0], 20)  # Not 4 * 20.

    def test_lsh_empty_candidates_do_not_fall_back_to_exact(self):
        index = LSHSearch().build(np.zeros((20, 3)), {"num_tables": 1, "hashes_per_table": 3, "bucket_width": 0.01})
        queries = np.array([[1e6, 1e6, 1e6]], dtype=np.float32)
        result = index.search(queries, 10)
        np.testing.assert_array_equal(result["local_ids"], np.full((1, 10), -1))
        np.testing.assert_array_equal(result["original_ids"], np.full((1, 10), -1))
        self.assertTrue(np.isposinf(result["squared_distances"]).all())
        report = validate_search_result(result, index.base, queries, index.original_ids, 10)
        self.assertEqual(report["queries_with_zero_results"], 1)
        self.assertEqual(recall_at_k(result["original_ids"], np.arange(10)[None], 10), 0)

    def test_chunked_reranking_matches_full_candidate_oracle(self):
        index = LSHSearch().build(self.base, {"rerank_chunk_size": 7}, original_ids=self.ids)
        result = index._empty_result(len(self.queries), 10)
        for row, query in enumerate(self.queries):
            index._rerank(query, np.arange(len(self.base)), 10, result, row)
        reference = ExactSearch().build(self.base, original_ids=self.ids).search(self.queries, 10)
        np.testing.assert_array_equal(result["original_ids"], reference["original_ids"])
        np.testing.assert_array_equal(result["squared_distances"], reference["squared_distances"])

    def test_ivf_partial_list_results_use_padding(self):
        base = np.concatenate((np.zeros((40, 2)), np.full((40, 2), 100))).astype(np.float32)
        index = IVFSearch().build(base, {"nlist": 2, "nprobe": 1, "train_size": 80, "rerank_candidates": 80})
        result = index.search([[0, 0]], 80)
        report = validate_search_result(result, base, np.array([[0, 0]]), np.arange(80), 80)
        self.assertEqual(report["queries_with_fewer_than_k"], 1)
        self.assertEqual(result["candidate_counts"][0], 40)
        np.testing.assert_array_equal(result["local_ids"][0, 40:], -1)

    def test_seed_repeatability_and_base_ownership(self):
        for method in ("lsh", "hnsw", "ivf"):
            first = create_index(method).build(self.base, self.configs[method], original_ids=self.ids)
            mutable = self.base.copy()
            second = create_index(method).build(mutable, self.configs[method], original_ids=self.ids)
            mutable[:] = -10
            np.testing.assert_array_equal(first.search(self.queries, 10)["original_ids"], second.search(self.queries, 10)["original_ids"])
            if method == "ivf":
                np.testing.assert_array_equal(first.training_local_ids, second.training_local_ids)
                self.assertTrue(np.all(first.training_local_ids < len(self.base)))

    def test_native_thread_limit_and_restoration(self):
        previous = faiss.omp_get_max_threads()
        for method in ("hnsw", "ivf"):
            index = create_index(method).build(self.base, {**self.configs[method], "num_threads": 1})
            self.assertEqual(faiss.omp_get_max_threads(), previous)
            index.search(self.queries, 10)
            self.assertEqual(index.last_search_metadata["faiss_omp_threads"], 1)
            self.assertTrue(all(pool["num_threads"] == 1 for pool in index.threadpools))
            self.assertEqual(faiss.omp_get_max_threads(), previous)

    def test_ann_input_and_parameter_validation(self):
        for method in ("lsh", "hnsw", "ivf"):
            with self.assertRaises(ValueError):
                create_index(method).search([[1]], 1)
            for base in ([], [[np.nan]], [[np.inf]]):
                with self.assertRaises(ValueError):
                    create_index(method).build(base)
            with self.assertRaises(ValueError):
                create_index(method).build(self.base, self.configs[method], original_ids=np.zeros(160, dtype=int))
            index = create_index(method).build(self.base, self.configs[method])
            for queries, k in (([[0]], 1), (np.full((1, 8), np.nan), 1), (self.queries, 161), (self.queries, 0)):
                with self.assertRaises(ValueError):
                    index.search(queries, k)
        for cls, config in ((LSHSearch, {"bucket_width": 0}), (LSHSearch, {"num_tables": 0}),
                            (HNSWSearch, {"M": 1}), (IVFSearch, {"nlist": 4, "nprobe": 5}),
                            (IVFSearch, {"nlist": 4, "nprobe": 1, "train_size": 2})):
            with self.assertRaises(ValueError):
                cls().build(self.base, config)

    def test_validator_detects_mapping_distance_and_duplicates(self):
        result = ExactSearch().build(self.base, original_ids=self.ids).search(self.queries, 10)
        wrong = copy.deepcopy(result)
        wrong["original_ids"][0, 0] = 0
        with self.assertRaisesRegex(ValueError, "mapping"):
            validate_search_result(wrong, self.base, self.queries, self.ids, 10)
        wrong = copy.deepcopy(result)
        wrong["squared_distances"][0, 0] += 0.5
        with self.assertRaisesRegex(ValueError, "distance disagrees"):
            validate_search_result(wrong, self.base, self.queries, self.ids, 10)
        wrong = copy.deepcopy(result)
        for key in wrong:
            wrong[key][0, 1] = wrong[key][0, 0]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_search_result(wrong, self.base, self.queries, self.ids, 10)


if __name__ == "__main__":
    unittest.main()
