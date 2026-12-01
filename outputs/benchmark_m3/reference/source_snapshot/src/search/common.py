"""Shared structural contract and validation for Exact/ANN adapters."""

from typing import Protocol, runtime_checkable

import numpy as np

from src.search.exact import positive_int, _topk


@runtime_checkable
class SearchIndex(Protocol):
    def build(self, base, config=None, *, original_ids=None): ...

    def search(self, queries, k, *, progress=None): ...


def seed_value(value):
    if type(value) is not int or not 0 <= value < 2**31:
        raise ValueError("seed must be an integer in [0, 2**31)")
    return value


class ANNBase:
    """Shared float32 storage, exact candidate reranking, and -1/+inf padding."""

    def _build_inputs(self, base, config, original_ids):
        self._ready = False
        base = np.asarray(base)
        if base.ndim != 2 or not all(base.shape) or base.dtype.kind not in "iuf":
            raise ValueError("base must be a nonempty real numeric matrix")
        if not np.isfinite(base).all():
            raise ValueError("base contains nonfinite values")
        with np.errstate(over="raise", invalid="raise"):
            self.base = np.array(base, dtype=np.float32, order="C", copy=True)
        if not np.isfinite(self.base).all():
            raise ValueError("base cannot be represented by float32")
        ids = np.arange(len(base)) if original_ids is None else np.asarray(original_ids)
        if (ids.shape != (len(base),) or ids.dtype.kind not in "iu" or (ids < 0).any()
                or (ids > np.iinfo(np.int64).max).any() or len(np.unique(ids)) != len(base)):
            raise ValueError("original_ids must be unique nonnegative int64-compatible IDs")
        self.original_ids = ids.astype(np.int64, copy=True)
        self.query_batch_size = positive_int(config.get("query_batch_size", 128), "query_batch_size")
        self.num_threads = positive_int(config.get("num_threads", 1), "num_threads")
        self.rerank_chunk_size = positive_int(config.get("rerank_chunk_size", 8192), "rerank_chunk_size")
        self.seed = seed_value(config.get("seed", 42))
        self.metadata = {"storage_dtype": "float32", "rerank_dtype": "float64", "seed": self.seed,
                         "num_threads": self.num_threads, "query_batch_size": self.query_batch_size,
                         "rerank_chunk_size": self.rerank_chunk_size,
                         "missing_policy": "local/original ID=-1, squared_distance=+inf; no exact fallback",
                         "tie_policy": "squared L2, then original ID, within retrieved candidates"}

    def _query_inputs(self, queries, k):
        if not getattr(self, "_ready", False):
            raise ValueError("build must finish before search")
        positive_int(k, "k")
        if k > len(self.base):
            raise ValueError("k exceeds base size")
        queries = np.asarray(queries)
        if queries.ndim != 2 or queries.shape[1] != self.base.shape[1] or queries.dtype.kind not in "iuf":
            raise ValueError("queries must be a real matrix with matching dimension")
        if not np.isfinite(queries).all():
            raise ValueError("queries contain nonfinite values")
        with np.errstate(over="raise", invalid="raise"):
            return np.ascontiguousarray(queries, dtype=np.float32)

    @staticmethod
    def _empty_result(count, k):
        return {"local_ids": np.full((count, k), -1, dtype=np.int64),
                "original_ids": np.full((count, k), -1, dtype=np.int64),
                "squared_distances": np.full((count, k), np.inf, dtype=np.float64),
                "candidate_counts": np.zeros(count, dtype=np.int64)}

    def _rerank(self, query, candidates, k, result, row):
        candidates = np.asarray(candidates, dtype=np.int64)
        if (candidates < -1).any() or (candidates >= len(self.base)).any():
            raise ValueError("Backend returned invalid candidate IDs")
        candidates = np.unique(candidates[candidates >= 0])
        result["candidate_counts"][row] = len(candidates)
        if not len(candidates):
            return
        best_d = np.empty((1, 0), dtype=np.float64)
        best_ids = np.empty((1, 0), dtype=np.int64)
        for start in range(0, len(candidates), self.rerank_chunk_size):
            chunk = candidates[start:start + self.rerank_chunk_size]
            delta = self.base[chunk].astype(np.float64) - query.astype(np.float64)
            distances = np.einsum("ij,ij->i", delta, delta)
            d, ids = _topk(distances[None], chunk, self.original_ids, k)
            best_d, best_ids = _topk(np.concatenate((best_d, d), axis=1),
                                    np.concatenate((best_ids, ids), axis=1), self.original_ids, k)
        chosen = best_ids[0]
        count = len(chosen)
        result["local_ids"][row, :count] = chosen
        result["original_ids"][row, :count] = self.original_ids[chosen]
        result["squared_distances"][row, :count] = best_d[0]


def validate_search_result(result, base, queries, base_ids, k):
    """Check contract and independently recalculate every returned distance.

    Ground truth / recall is checked separately: this validates output correctness,
    not ANN optimality. ANN vectors are float32; pass the same stored vectors here.
    """
    base, queries, base_ids = np.asarray(base), np.asarray(queries), np.asarray(base_ids)
    local, ids, distances = (np.asarray(result[key]) for key in ("local_ids", "original_ids", "squared_distances"))
    if any(array.shape != (len(queries), k) for array in (local, ids, distances)):
        raise ValueError("Wrong result shape")
    if local.dtype.kind not in "iu" or ids.dtype.kind not in "iu":
        raise ValueError("IDs must be integers")
    if (local < -1).any() or (local >= len(base)).any():
        raise ValueError("Local ID outside allowed range")
    valid = local >= 0
    if not np.array_equal(valid, ids >= 0) or (ids[~valid] != -1).any():
        raise ValueError("Invalid original ID padding")
    if not np.isposinf(distances[~valid]).all() or not np.isfinite(distances[valid]).all() or (distances[valid] < 0).any():
        raise ValueError("Invalid distance or padding")
    if not np.array_equal(base_ids[local[valid]], ids[valid]):
        raise ValueError("Incorrect ID mapping")
    if (distances[:, 1:] < distances[:, :-1]).any():
        raise ValueError("Distances not sorted")
    if ((~valid[:, :-1]) & valid[:, 1:]).any():
        raise ValueError("Missing results must be padded at the end")
    ties = valid[:, 1:] & valid[:, :-1] & (distances[:, 1:] == distances[:, :-1])
    if (ties & (ids[:, 1:] < ids[:, :-1])).any():
        raise ValueError("Noncanonical candidate ties")
    for row, mask in zip(ids, valid):
        if len(np.unique(row[mask])) != mask.sum():
            raise ValueError("Duplicate returned IDs")
    for start in range(0, len(queries), 128):
        mask = valid[start:start + 128]
        safe_ids = np.maximum(local[start:start + 128], 0)
        delta = base[safe_ids].astype(np.float64) - queries[start:start + len(mask), None].astype(np.float64)
        direct = np.sum(delta * delta, axis=2)
        if not np.allclose(direct[mask], distances[start:start + len(mask)][mask], rtol=1e-12, atol=1e-10):
            raise ValueError("Returned squared distance disagrees with vectors")
    counts = valid.sum(axis=1)
    return {"status": "passed", "queries_checked": len(queries),
            "returned_neighbors": int(counts.sum()), "queries_with_fewer_than_k": int(np.sum(counts < k)),
            "queries_with_zero_results": int(np.sum(counts == 0)), "all_returned_distances_checked": True}
