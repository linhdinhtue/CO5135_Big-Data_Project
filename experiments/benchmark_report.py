"""Independently audit raw M3 artifacts and export tables and a readable report."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from src.data.sift1m import ROOT, load_config, prepare, load_subset, sha256, write_json
from src.data.ground_truth import load_ground_truth, read_settings
from src.metrics import recall_at_k
from src.search.common import validate_search_result
from src.paths import resolve_path


def audit_and_report(folder):
    folder = resolve_path(folder).resolve()
    manifest = json.loads((folder / "manifest.json").read_text())
    selection = json.loads((folder / "selection.json").read_text())
    summary = json.loads((folder / "summary.json").read_text())
    if summary["status"] != "completed":
        raise ValueError("Incomplete run")
    assert summary["manifest_sha256"] == sha256(folder / "manifest.json")
    assert summary["selection_sha256"] == sha256(folder / "selection.json")
    source_root = folder / "source_snapshot" if manifest.get("source_snapshot") == "source_snapshot" else ROOT
    for name, digest in manifest["source_sha256"].items():
        assert sha256(source_root / name) == digest, name
    tuning_ids = set(manifest["samples"]["tuning"]["original_query_ids"])
    evaluation_ids = set(manifest["samples"]["evaluation"]["original_query_ids"])
    assert not tuning_ids & evaluation_ids
    prepared = prepare(load_config(ROOT / "config/sift1m.json"))
    positions = manifest["samples"]["evaluation"]["positions"]
    truth_settings = read_settings(ROOT / "config/ground_truth.json")
    rows, audit = [], []
    loaded_size = None
    for record in summary["results"]:
        directory, result = ROOT / record["directory"], record["result"]
        assert json.loads((directory / "result.json").read_text()) == result
        job = json.loads((directory / "job.json").read_text())
        assert result["job_sha256"] == sha256(directory / "job.json")
        assert job["selection_sha256"] == sha256(folder / "selection.json")
        assert result["query_ids"] == manifest["samples"]["evaluation"]["original_query_ids"]
        assert result["split"] == "evaluation" and job["stage"] == "evaluation"
        size, method = result["size"], result["method"]
        if loaded_size != size:
            data = load_subset(prepared, size, "evaluation")
            truth = load_ground_truth(prepared, size, truth_settings, "evaluation")
            queries = data["queries"][positions]
            expected = truth["original_ids"][positions]
            loaded_size = size
        for trial in result["trials"]:
            artifact = directory / trial["artifact"]
            assert sha256(artifact) == trial["artifact_sha256"]
            with np.load(artifact, allow_pickle=False) as arrays:
                prediction = {key: arrays[key] for key in arrays.files}
            np.testing.assert_array_equal(prediction["query_ids"], data["query_ids"][positions])
            validation = validate_search_result(prediction, data["base"], queries, data["base_ids"], manifest["config"]["k"])
            recall = recall_at_k(prediction["original_ids"], expected, manifest["config"]["k"])
            assert recall == trial["recall_at_10"]
            assert len(trial["search_seconds"]) >= 3 and all(value > 0 for value in trial["search_seconds"])
            median = float(np.median(trial["search_seconds"]))
            assert np.isclose(median, trial["median_seconds"])
            assert np.isclose(len(queries) / median, trial["qps"])
            assert trial["repeat_results_identical"]
            assert all(value == recall for value in trial["repeat_recalls"])
            assert len(trial["single_latency_ms"]) == manifest["config"]["single_latency_queries"] * manifest["config"]["repeats"]
            if method == "exact":
                assert recall == 1
            selected_targets = [target for target, chosen in selection["by_size"][str(size)][method].items() if chosen["parameters"] == trial["parameters"]]
            assert selected_targets, "Evaluated unselected configuration"
            memory = result["memory"]
            disk = result["serialized_index"]
            assert disk["adapter_bundle_bytes"] == sum(info["bytes"] for info in disk["files"].values())
            assert memory["compute_peak_rss_bytes"] >= result["baseline_rss_bytes"] > 0
            row = {"N": size, "method": method, "targets": "/".join(selected_targets), "recall_at_10": recall,
                   "qps": trial["qps"], "median_seconds": median, "std_seconds": trial["std_seconds"],
                   "min_seconds": trial["min_seconds"], "max_seconds": trial["max_seconds"],
                   "batch_amortized_ms": trial["amortized_batch_ms_per_query"],
                   "single_p50_ms": trial["single_p50_ms"], "single_p95_ms": trial["single_p95_ms"],
                   "build_seconds": result["build_seconds"], "build_repetitions": result["build_repetitions"],
                   "baseline_rss_mib": result["baseline_rss_bytes"] / 2**20,
                   "peak_rss_mib": memory["compute_peak_rss_bytes"] / 2**20,
                   "adapter_disk_mib": disk["adapter_bundle_bytes"] / 2**20,
                   "mean_candidates": trial.get("mean_candidates"), "candidate_fraction": trial.get("candidate_fraction"),
                   "missing_queries": validation["queries_with_fewer_than_k"],
                   "parameters": json.dumps(trial["parameters"], sort_keys=True), "directory": record["directory"]}
            rows.append(row)
            audit.append({"directory": record["directory"], "artifact": trial["artifact"], "status": "passed",
                          "recomputed_recall": recall, "validated_queries": len(queries)})
    assert {row["N"] for row in rows} == set(manifest["config"]["subset_sizes"])
    for size in manifest["config"]["subset_sizes"]:
        assert {row["method"] for row in rows if row["N"] == size} == {"exact", "lsh", "hnsw", "ivf"}
    comparisons = []
    for size in manifest["config"]["subset_sizes"]:
        baseline = next(row for row in rows if row["N"] == size and row["method"] == "exact")
        for method in ("lsh", "hnsw", "ivf"):
            for target, chosen in selection["by_size"][str(size)][method].items():
                row = next(row for row in rows if row["N"] == size and row["method"] == method and json.loads(row["parameters"]) == chosen["parameters"])
                met = chosen["target_met_on_tuning"] and row["recall_at_10"] >= float(target)
                comparisons.append({"N": size, "method": method, "target": float(target), "tuning_recall": chosen["tuning_recall"],
                                    "evaluation_recall": row["recall_at_10"], "target_met": met,
                                    "qps_if_target_met": row["qps"] if met else None,
                                    "speedup_vs_exact_if_target_met": baseline["median_seconds"] / row["median_seconds"] if met else None})
    for filename, table in (("metrics.csv", rows), ("target_comparisons.csv", comparisons)):
        with (folder / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    write_json(folder / "audit.json", {"status": "passed", "query_splits_disjoint": True,
                                        "source_hashes_match": True, "source_verification": "archived snapshot" if source_root != ROOT else "current checkout", "checks": audit, "target_comparisons": comparisons})
    lines = ["# M3: Tuning và benchmark SIFT1M", "", "Ngày cập nhật: 02/12/2026.", "",
             f"Run: `{folder.name}`. Audit raw results/checksum/recall: **đạt**.", "",
             f"Máy đo: {manifest['platform']}; CPU {manifest['processor']}; RAM vật lý {manifest['physical_memory_bytes'] / 2**30:.2f} GiB.",
             f"Runtime: Python {manifest['python']}; NumPy {manifest['numpy']}; Faiss {manifest['faiss']}; psutil {manifest['psutil']}.", "",
             "## Thiết kế", "",
             "- Pilot LSH trên đủ 1.000 tuning query; tuning mỗi N trên 256 query từ tuning split.",
             "- Evaluation trên 256 query lấy cố định từ evaluation split 9.000 query, cùng IDs cho mọi N/phương pháp. Đây là benchmark lấy mẫu, không phải toàn bộ evaluation split.",
             "- Chốt tất cả lựa chọn 0,90/0,95 trước evaluation; không đổi tham số dựa trên evaluation. 10K evaluation đã được dùng kiểm tra smoke trong M2, không được coi là tập hoàn toàn chưa từng quan sát.",
             "- Warm-up 16 query; đo batch 3 lần, báo median/std/min/max; batch size 128. Single-query đo riêng 16 query × 3 lần, p50/p95 từ 48 mẫu (không phải p99 hay SLA).",
             "- Một build cho mỗi worker; HNSW/IVF tái sử dụng cùng index cho các query parameters đã chọn. Build time không phải trung bình nhiều lần.",
             "- Một luồng BLAS; Faiss một luồng OpenMP. Worker tuần tự, tiến trình riêng giữa các method/N; không loại bỏ hoàn toàn nhiễu ứng dụng nền.",
             "- Search timing gồm candidate generation/rerank/API overhead; không gồm load, build, validation, I/O artifact hoặc ground-truth generation.",
             "- RSS được sample mỗi 20 ms, bao gồm Python/input/index. Peak sampling có thể bỏ lỡ đỉnh rất ngắn; OS lifetime peak trước serialization lưu riêng. Index disk là bundle không nén gồm index + rerank state; không đồng nhất với RSS.",
             "", "## Kết quả evaluation", "",
             "| N | Method | Ngưỡng đã chọn | Recall@10 | QPS median | Single p50/p95 ms | Build s | RSS peak MiB | Bundle MiB |",
             "| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |"]
    for row in rows:
        lines.append(f"| {row['N']:,} | {row['method']} | {row['targets']} | {row['recall_at_10']:.5f} | {row['qps']:.2f} | {row['single_p50_ms']:.2f}/{row['single_p95_ms']:.2f} | {row['build_seconds']:.2f} | {row['peak_rss_mib']:.1f} | {row['adapter_disk_mib']:.1f} |")
    lines += ["", "## So sánh tại ngưỡng recall tối thiểu", "",
              "Chỉ ghi speedup khi cấu hình đã chọn đạt ngưỡng trên cả tuning và evaluation. Các recall thực tế có thể khác nhau dù cùng vượt một ngưỡng.", "",
              "| N | Method | Ngưỡng | Recall eval | Đạt? | Speedup/Exact |", "| --- | --- | ---: | ---: | --- | ---: |"]
    for comparison in comparisons:
        speed = comparison["speedup_vs_exact_if_target_met"]
        lines.append(f"| {comparison['N']:,} | {comparison['method']} | {comparison['target']:.2f} | {comparison['evaluation_recall']:.5f} | {'Có' if comparison['target_met'] else 'Không đạt'} | {f'{speed:.2f}x' if speed is not None else '-'} |")
    lines += ["", "## LSH và giới hạn diễn giải", "",
              "LSH được cải thiện bằng tuning hash width/K/L và rerank chia chunk. Không thêm exact fallback. Recall cao có thể phải xét nhiều candidate; xem tỷ lệ dưới đây và không coi đạt recall là đạt mục tiêu tốc độ.", "",
              "| N | Cấu hình | Mean candidates | Tỷ lệ base |", "| --- | --- | ---: | ---: |"]
    for row in rows:
        if row["method"] == "lsh":
            params = json.loads(row["parameters"])
            lines.append(f"| {row['N']:,} | L={params['num_tables']}, K={params['hashes_per_table']}, w={params['bucket_width']} | {row['mean_candidates']:.1f} | {100 * row['candidate_fraction']:.1f}% |")
    relative = "../../" + str(folder.relative_to(ROOT)).replace("\\", "/") if folder.name == "reference" else "."
    lines += ["", "## Bằng chứng và hạn chế", "",
              f"- [Metrics CSV]({relative}/metrics.csv), [so sánh ngưỡng]({relative}/target_comparisons.csv), [audit]({relative}/audit.json).",
              f"- [Manifest]({relative}/manifest.json), [cấu hình chốt]({relative}/selection.json), [raw summary]({relative}/summary.json).",
              "- Raw NPZ theo từng job còn trên đĩa và có checksum; timings từng repeat, RSS phase, query IDs, versions/source hashes nằm trong JSON.",
              "- 256 evaluation queries là mẫu có seed từ split gốc; không đủ để khẳng định SLA hoặc tổng quát cho dataset khác. Chưa có khoảng tin cậy giữa nhiều seed/dataset.",
              "- Tuning chọn tốc độ từ một lượt query cho mỗi candidate, nên có nhiễu; evaluation đo lặp 3 lần. Grid là phạm vi nhỏ có chủ đích, không phải tối ưu toàn cục.",
              "- LSH Python dict/set và exact float64 so với Faiss native float32 + rerank có chi phí implementation khác nhau; kết luận chỉ áp dụng các adapter/config/máy đo này.",
              "- Strict ID recall dùng ground truth canonical; lựa chọn đồng hạng khác vẫn có thể bị tính miss. Không sửa ground truth hoặc chọn tham số từ evaluation để tăng điểm.",
              "- Bundle index được serialize để đo bytes rồi xóa scratch; bao gồm state cần rerank, không phải compressed native index thuần. Chưa benchmark load-time index.",
              "", "M3 đã có số liệu cho cả bốn mức N. Biểu đồ và final report M4: xem [source LaTeX](latex/main.tex), [PDF](final_report.pdf) và `docs/M4_REPORT_DEMO.md`.", ""]
    report_path = ROOT / "reports/mini-project/M3_BENCHMARK.md" if folder.name == "reference" else folder / "report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Audit passed: {len(rows)} evaluation configurations; report {report_path}", flush=True)
    return rows, comparisons


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path, nargs="?", default=Path("outputs/benchmark_m3/reference"))
    audit_and_report(parser.parse_args().run_directory)
