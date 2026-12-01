"""Retrieval metrics on original dataset IDs."""

import numpy as np


def recall_at_k(predicted, truth, k):
    """Mean set overlap / k; missing predictions count as misses, duplicates once.

    Negative prediction IDs are treated as missing. Truth must contain k distinct
    nonnegative IDs per row. Tied ground truth is canonicalized by original ID.
    """
    predicted, truth = np.asarray(predicted), np.asarray(truth)
    if type(k) is not int or k <= 0:
        raise ValueError("k must be positive")
    if (predicted.ndim != 2 or truth.ndim != 2 or len(truth) == 0
            or len(predicted) != len(truth) or truth.shape[1] < k
            or predicted.dtype.kind not in "iu" or truth.dtype.kind not in "iu"):
        raise ValueError("Expected integer matrices with matching nonzero query count")
    total = 0
    for result, expected in zip(predicted[:, :k], truth[:, :k]):
        if (expected < 0).any() or len(np.unique(expected)) != k:
            raise ValueError("Truth must have k distinct nonnegative IDs")
        total += len(np.intersect1d(result[result >= 0], expected))
    return total / (len(truth) * k)
