"""Small pilot on tuning split only; chooses LSH candidates for M3."""
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from src.data.sift1m import ROOT, load_config, prepare, load_subset, write_json, sha256
from src.data.ground_truth import load_ground_truth, read_settings
from src.search.lsh import LSHSearch
from src.search.common import validate_search_result
from src.metrics import recall_at_k


def main():
    config = json.loads((ROOT / "config/benchmark_m3.json").read_text())
    prepared = prepare(load_config(ROOT / "config/sift1m.json"))
    data = load_subset(prepared, 10000, "tuning")
    truth = load_ground_truth(prepared, 10000, read_settings(ROOT / "config/ground_truth.json"), "tuning")
    count = config["pilot_queries"]
    order = np.random.default_rng(config["sample_seed"]).permutation(len(data["queries"]))[:count]
    queries = data["queries"][order]
    output = ROOT / config["output_dir"] / "lsh_pilot.json"
    report = {"stage": "pilot", "split": "tuning", "subset_size": 10000,
              "query_ids": data["query_ids"][order].tolist(), "config": config, "trials": [],
              "source_sha256": {p.relative_to(ROOT).as_posix(): sha256(p) for p in (ROOT / "src/search").glob("*.py")}}
    if output.exists():
        previous = json.loads(output.read_text())
        if previous["source_sha256"] != report["source_sha256"] or previous["query_ids"] != report["query_ids"]:
            raise ValueError("Pilot resume requires same algorithm source and query IDs")
        report["trials"] = previous["trials"]
    for params in config["lsh_pilot_grid"]:
        if any(trial["parameters"] == params for trial in report["trials"]):
            continue
        index = LSHSearch()
        start = perf_counter()
        index.build(data["base"], {**params, "seed": config["seed"], "num_threads": 1}, original_ids=data["base_ids"])
        build = perf_counter() - start
        index.search(queries[:16], config["k"])
        start = perf_counter()
        result = index.search(queries, config["k"])
        elapsed = perf_counter() - start
        validation = validate_search_result(result, data["base"], queries, data["base_ids"], config["k"])
        trial = {"parameters": params, "recall": recall_at_k(result["original_ids"], truth["original_ids"][order], config["k"]),
                 "search_seconds": elapsed, "build_seconds": build, "candidate_mean": float(result["candidate_counts"].mean()), "validation": validation}
        report["trials"].append(trial)
        write_json(output, report)
        print(json.dumps(trial), flush=True)
    print(f"Pilot complete: {output}", flush=True)


if __name__ == "__main__":
    main()
