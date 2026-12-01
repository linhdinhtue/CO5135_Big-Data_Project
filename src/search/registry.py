"""Factory preserving Exact's original implementation and ground-truth fingerprints."""

from src.search.exact import ExactSearch
from src.search.lsh import LSHSearch
from src.search.faiss_adapters import HNSWSearch, IVFSearch


def create_index(method):
    classes = {"exact": ExactSearch, "lsh": LSHSearch, "hnsw": HNSWSearch, "ivf": IVFSearch}
    if method not in classes:
        raise ValueError(f"Unknown method {method!r}; expected {list(classes)}")
    return classes[method]()
