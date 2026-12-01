"""Exhaustive L2 search with bounded distance blocks and deterministic ties."""

import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits


def positive_int(value, name):
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _topk(distances, local_ids, original_ids, k):
    """Keep all candidates at the partition boundary before breaking ties by ID.

    Partition ordering alone is not stable and may discard a smaller tied ID.
    """
    k = min(k, distances.shape[1])
    thresholds = np.partition(distances, k - 1, axis=1)[:, k - 1]
    output_ids = np.empty((len(distances), k), dtype=np.int64)
    output_distances = np.empty((len(distances), k), dtype=np.float64)
    for row in range(len(distances)):
        candidates = np.flatnonzero(distances[row] <= thresholds[row])
        ids = local_ids[candidates] if local_ids.ndim == 1 else local_ids[row, candidates]
        order = np.lexsort((original_ids[ids], distances[row, candidates]))[:k]
        output_ids[row] = ids[order]
        output_distances[row] = distances[row, candidates[order]]
    return output_distances, output_ids


class ExactSearch:
    """Build owns a float64 copy; search returns local IDs, original IDs, squared L2.

    Exhaustive describes the search algorithm, not arbitrary-precision arithmetic.
    Centering reduces cancellation for translated data; the SIFT runner additionally
    verifies bounded integer coordinates, for which squared distances are exact in f64.
    """

    def build(self, base, config=None, *, original_ids=None):
        config = config or {}
        base = np.asarray(base)
        if base.ndim != 2 or not all(base.shape) or base.dtype.kind not in "iuf":
            raise ValueError("base must be a nonempty numeric matrix")
        self.query_batch_size = positive_int(config.get("query_batch_size", 128), "query_batch_size")
        self.base_chunk_size = positive_int(config.get("base_chunk_size", 32768), "base_chunk_size")
        self.num_threads = positive_int(config.get("num_threads", 1), "num_threads")
        if original_ids is None:
            original_ids = np.arange(len(base), dtype=np.int64)
        original_ids = np.asarray(original_ids)
        if (original_ids.shape != (len(base),) or original_ids.dtype.kind not in "iu"
                or (original_ids < 0).any() or (original_ids > np.iinfo(np.int64).max).any()
                or len(np.unique(original_ids)) != len(base)):
            raise ValueError("original_ids must be unique nonnegative int64-compatible IDs")
        self.original_ids = original_ids.astype(np.int64, copy=True)
        self.base = np.array(base, dtype=np.float64, order="C", copy=True)
        if not np.isfinite(self.base).all():
            raise ValueError("base contains nonfinite values")
        self.origin = self.base[0].copy()
        self.base -= self.origin
        with np.errstate(over="raise", invalid="raise"):
            self.base_norms = np.einsum("ij,ij->i", self.base, self.base)
        return self

    def search(self, queries, k, *, progress=None):
        if not hasattr(self, "base_norms"):
            raise ValueError("build must be called before search")
        positive_int(k, "k")
        if k > len(self.base):
            raise ValueError("k exceeds base size")
        queries = np.asarray(queries)
        if queries.ndim != 2 or queries.shape[1] != self.base.shape[1] or queries.dtype.kind not in "iuf":
            raise ValueError("queries must be a numeric matrix with matching dimension")
        if not np.isfinite(queries).all():
            raise ValueError("queries contain nonfinite values")
        neighbors = np.empty((len(queries), k), dtype=np.int64)
        distances = np.empty((len(queries), k), dtype=np.float64)
        with threadpool_limits(limits=self.num_threads, user_api="blas"):
            self.threadpools = threadpool_info()
            for start in range(0, len(queries), self.query_batch_size):
                q = np.asarray(queries[start:start + self.query_batch_size], dtype=np.float64) - self.origin
                qnorm = np.einsum("ij,ij->i", q, q)
                best_distances = np.empty((len(q), 0), dtype=np.float64)
                best_ids = np.empty((len(q), 0), dtype=np.int64)
                for offset in range(0, len(self.base), self.base_chunk_size):
                    stop = min(offset + self.base_chunk_size, len(self.base))
                    block = q @ self.base[offset:stop].T
                    block *= -2.0
                    block += self.base_norms[None, offset:stop]
                    block += qnorm[:, None]
                    if not np.isfinite(block).all():
                        raise ValueError("Distance overflow; rescale input vectors")
                    np.maximum(block, 0, out=block)
                    candidate_distances, candidate_ids = _topk(
                        block, np.arange(offset, stop), self.original_ids, k)
                    del block
                    best_distances, best_ids = _topk(
                        np.concatenate((best_distances, candidate_distances), axis=1),
                        np.concatenate((best_ids, candidate_ids), axis=1), self.original_ids, k)
                neighbors[start:start + len(q)] = best_ids
                distances[start:start + len(q)] = best_distances
                if progress:
                    progress(start + len(q), len(queries))
        return {"local_ids": neighbors, "original_ids": self.original_ids[neighbors],
                "squared_distances": distances}
