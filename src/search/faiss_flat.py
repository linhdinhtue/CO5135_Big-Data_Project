"""Faiss IndexFlatL2: exhaustive float32 search, float64 rerank (supplementary baseline)."""

from time import perf_counter

import faiss

from src.search.exact import positive_int
from src.search.faiss_adapters import FaissANN, faiss_threads


class FlatSearch(FaissANN):
    def build(self, base, config=None, *, original_ids=None):
        config = config or {}
        self._build_inputs(base, config, original_ids)
        self.rerank_candidates = positive_int(config.get("rerank_candidates", 32), "rerank_candidates")
        start = perf_counter()
        with faiss_threads(self.num_threads):
            self.index = faiss.IndexFlatL2(self.base.shape[1])
            self.index.add(self.base)
        self.metadata.update({"method": "Faiss IndexFlatL2 (exhaustive, float32)", "faiss_version": faiss.__version__,
                              "rerank_candidates": self.rerank_candidates,
                              "index_build_seconds": perf_counter() - start,
                              "rerank": "float32 top candidates re-scored in float64 for canonical ties",
                              "candidate_count_meaning": "returned candidates reranked; all vectors scanned"})
        self._ready = True
        return self
