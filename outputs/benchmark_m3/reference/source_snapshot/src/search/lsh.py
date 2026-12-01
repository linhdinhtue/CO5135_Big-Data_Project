"""Euclidean p-stable LSH: Gaussian projections, random shifts, exact L2 rerank."""

from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits

from src.search.common import ANNBase
from src.search.exact import positive_int


class LSHSearch(ANNBase):
    def _hash(self, vectors):
        values = (vectors.astype(np.float64) @ self.projections.T + self.offsets) / self.width
        if not np.isfinite(values).all() or (np.abs(values) >= 2**62).any():
            raise ValueError("LSH hash overflow: increase bucket_width or rescale input")
        return np.floor(values).astype(np.int64).reshape(len(vectors), self.num_tables, self.num_hashes)

    def build(self, base, config=None, *, original_ids=None):
        config = config or {}
        self._build_inputs(base, config, original_ids)
        self.num_tables = positive_int(config.get("num_tables", 24), "num_tables")
        self.num_hashes = positive_int(config.get("hashes_per_table", 4), "hashes_per_table")
        self.width = float(config.get("bucket_width", 250.0))
        if not np.isfinite(self.width) or self.width <= 0:
            raise ValueError("bucket_width must be finite and positive")
        start = perf_counter()
        rng = np.random.default_rng(self.seed)
        self.projections = rng.normal(size=(self.num_tables * self.num_hashes, self.base.shape[1]))
        self.offsets = rng.uniform(0, self.width, size=self.num_tables * self.num_hashes)
        self.tables = [{} for _ in range(self.num_tables)]
        with threadpool_limits(limits=self.num_threads, user_api="blas"):
            self.threadpools = threadpool_info()
            for start_row in range(0, len(self.base), 8192):
                hashes = self._hash(self.base[start_row:start_row + 8192])
                for row, signatures in enumerate(hashes, start_row):
                    for table, signature in zip(self.tables, signatures):
                        table.setdefault(tuple(signature), []).append(row)
        self.metadata.update({"method": "p-stable L2 LSH", "num_tables": self.num_tables,
                              "hashes_per_table": self.num_hashes, "bucket_width": self.width,
                              "hash_formula": "floor((a dot x + b)/w); a~N(0,I), b~Uniform(0,w)",
                              "probe_policy": "one matching bucket per table; union, deduplicate, no candidate cap",
                              "rerank": "all bucket-union candidates by exact float64 squared L2",
                              "index_build_seconds": perf_counter() - start,
                              "buckets_per_table": [len(table) for table in self.tables],
                              "candidate_count_meaning": "distinct bucket-union vectors reranked"})
        self._ready = True
        return self

    def search(self, queries, k, *, progress=None):
        queries = self._query_inputs(queries, k)
        result = self._empty_result(len(queries), k)
        with threadpool_limits(limits=self.num_threads, user_api="blas"):
            self.threadpools = threadpool_info()
            for start in range(0, len(queries), self.query_batch_size):
                batch = queries[start:start + self.query_batch_size]
                for offset, signatures in enumerate(self._hash(batch)):
                    candidates = set()
                    for table, signature in zip(self.tables, signatures):
                        candidates.update(table.get(tuple(signature), ()))
                    self._rerank(batch[offset], list(candidates), k, result, start + offset)
                if progress:
                    progress(start + len(batch), len(queries))
        return result
