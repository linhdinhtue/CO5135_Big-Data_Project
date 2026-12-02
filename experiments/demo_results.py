"""Replay audited cached predictions; no live search or new performance measurement."""
import argparse
import json
import numpy as np

from src.data.sift1m import ROOT, sha256
from src.metrics import recall_at_k


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, choices=[10000, 100000, 500000, 1000000], default=10000)
    parser.add_argument("--query-row", type=int, default=0)
    args = parser.parse_args()
    run = ROOT / "outputs/benchmark_m3/reference"
    selection = json.loads((run / "selection.json").read_text())
    summary = json.loads((run / "summary.json").read_text())
    assert summary["manifest_sha256"] == sha256(run / "manifest.json")
    assert summary["selection_sha256"] == sha256(run / "selection.json")
    results = {}
    for record in summary["results"]:
        r = record["result"]
        if r["size"] != args.size:
            continue
        method = r["method"]
        target = "baseline" if method == "exact" else "0.95"
        params = selection["by_size"][str(args.size)][method][target]["parameters"]
        for trial in r["trials"]:
            if trial["parameters"] == params:
                path = ROOT / record["directory"] / trial["artifact"]
                assert sha256(path) == trial["artifact_sha256"]
                with np.load(path, allow_pickle=False) as arrays:
                    results[method] = (trial, arrays["query_ids"].copy(), arrays["original_ids"].copy())
    assert set(results) == {"exact", "lsh", "hnsw", "ivf"}
    exact = results["exact"]
    if not 0 <= args.query_row < len(exact[1]):
        raise ValueError("query-row outside cached evaluation sample")
    print(f"CACHED DEMO: N={args.size:,}; no live timing; frozen target=0.95")
    print(f"Original query ID: {exact[1][args.query_row]}; sample queries={len(exact[1])}")
    for method in ("exact", "lsh", "hnsw", "ivf"):
        trial, ids, neighbors = results[method]
        np.testing.assert_array_equal(ids, exact[1])
        recall = recall_at_k(neighbors, exact[2], 10)
        assert recall == trial["recall_at_10"]
        print(f"{method.upper():5} recall={recall:.5f}; recorded QPS={trial['qps']:.2f}; top10={neighbors[args.query_row].tolist()}")
    print("Checksums, query alignment and recall against cached Exact: passed")


if __name__ == "__main__":
    main()
