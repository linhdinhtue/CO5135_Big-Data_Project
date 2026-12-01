"""Faiss HNSW-Flat / IVF-Flat; local IDs and float64 candidate reranking."""

from contextlib import contextmanager
import hashlib
from time import perf_counter

import faiss
import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits

from src.search.common import ANNBase
from src.search.exact import positive_int


@contextmanager
def faiss_threads(count):
    # Sequential adapters only: this temporarily changes native thread limits.
    previous = faiss.omp_get_max_threads()
    try:
        with threadpool_limits(limits=count):
            faiss.omp_set_num_threads(count)
            yield
    finally:
        faiss.omp_set_num_threads(previous)


class FaissANN(ANNBase):
    def search(self, queries, k, *, progress=None):
        queries = self._query_inputs(queries, k)
        result = self._empty_result(len(queries), k)
        count = min(len(self.base), max(k, self.rerank_candidates))
        if hasattr(self.index, "hnsw"):
            self.index.hnsw.efSearch = max(self.ef_search, count)
        with faiss_threads(self.num_threads):
            self.threadpools = threadpool_info()
            self.last_search_metadata = {"faiss_omp_threads": faiss.omp_get_max_threads(),
                                         "requested_candidates": count}
            if hasattr(self.index, "hnsw"):
                self.last_search_metadata["effective_ef_search"] = self.index.hnsw.efSearch
            for start in range(0, len(queries), self.query_batch_size):
                batch = queries[start:start + self.query_batch_size]
                _, candidates = self.index.search(batch, count)
                for row, candidate_ids in enumerate(candidates):
                    self._rerank(batch[row], candidate_ids, k, result, start + row)
                if progress:
                    progress(start + len(batch), len(queries))
        return result


class HNSWSearch(FaissANN):
    def build(self, base, config=None, *, original_ids=None):
        config = config or {}
        self._build_inputs(base, config, original_ids)
        m = positive_int(config.get("M", 16), "M")
        if m < 2:
            raise ValueError("HNSW M must be >= 2")
        ef_construction = positive_int(config.get("ef_construction", 100), "ef_construction")
        self.ef_search = positive_int(config.get("ef_search", 64), "ef_search")
        self.rerank_candidates = positive_int(config.get("rerank_candidates", 64), "rerank_candidates")
        start = perf_counter()
        with faiss_threads(self.num_threads):
            self.index = faiss.IndexHNSWFlat(self.base.shape[1], m, faiss.METRIC_L2)
            self.index.hnsw.rng = faiss.RandomGenerator(self.seed)
            self.index.hnsw.efConstruction = ef_construction
            self.index.hnsw.efSearch = self.ef_search
            self.index.add(self.base)
            self.threadpools = threadpool_info()
        self.metadata.update({"method": "Faiss IndexHNSWFlat L2", "faiss_version": faiss.__version__,
                              "M": m, "ef_construction": ef_construction, "ef_search": self.ef_search,
                              "rerank_candidates": self.rerank_candidates, "index_build_seconds": perf_counter() - start,
                              "insertion_order": "input base row order", "rerank": "retrieved candidates, float64 squared L2",
                              "candidate_count_meaning": "returned candidates reranked; not graph nodes visited"})
        self._ready = True
        return self


class IVFSearch(FaissANN):
    def build(self, base, config=None, *, original_ids=None):
        config = config or {}
        self._build_inputs(base, config, original_ids)
        nlist = positive_int(config.get("nlist", 100), "nlist")
        nprobe = positive_int(config.get("nprobe", 10), "nprobe")
        if not nprobe <= nlist <= len(self.base):
            raise ValueError("Require nprobe <= nlist <= base size")
        train_size = min(len(self.base), positive_int(config.get("train_size", 100000), "train_size"))
        if train_size < nlist:
            raise ValueError("train_size must be >= nlist")
        iterations = positive_int(config.get("train_iterations", 20), "train_iterations")
        self.rerank_candidates = positive_int(config.get("rerank_candidates", 64), "rerank_candidates")
        rng = np.random.default_rng(self.seed)
        self.training_local_ids = np.sort(rng.choice(len(self.base), train_size, replace=False))
        training = self.base[self.training_local_ids]
        with faiss_threads(self.num_threads):
            self.index = faiss.IndexIVFFlat(faiss.IndexFlatL2(self.base.shape[1]), self.base.shape[1], nlist, faiss.METRIC_L2)
            self.index.cp.seed = self.seed
            self.index.cp.niter = iterations
            # Disable Faiss's implicit second subsampling of the explicit training set.
            self.index.cp.max_points_per_centroid = max(self.index.cp.max_points_per_centroid, (train_size + nlist - 1) // nlist)
            start = perf_counter()
            self.index.train(training)
            train_seconds = perf_counter() - start
            start = perf_counter()
            self.index.add(self.base)
            add_seconds = perf_counter() - start
            self.index.nprobe = nprobe
            self.threadpools = threadpool_info()
        self.metadata.update({"method": "Faiss IndexIVFFlat L2 (no PQ)", "faiss_version": faiss.__version__,
                              "nlist": nlist, "nprobe": nprobe, "train_size": train_size, "train_iterations": iterations,
                              "training_source": "sample of base subset only; no queries", "training_local_ids_sha256": hashlib.sha256(self.training_local_ids.tobytes()).hexdigest(),
                              "training_original_ids_sha256": hashlib.sha256(self.original_ids[self.training_local_ids].tobytes()).hexdigest(),
                              "train_seconds": train_seconds, "add_seconds": add_seconds,
                              "index_build_seconds": train_seconds + add_seconds,
                              "rerank_candidates": self.rerank_candidates, "rerank": "retrieved candidates, float64 squared L2",
                              "candidate_count_meaning": "returned candidates reranked; not all vectors scanned in probed lists"})
        self._ready = True
        return self
