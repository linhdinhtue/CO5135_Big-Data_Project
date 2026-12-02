"""Audit the reference run, then generate reproducible PGFPlots and LaTeX tables."""
import csv
import json
from pathlib import Path

from experiments.benchmark_report import audit_and_report
from src.data.sift1m import ROOT, sha256, write_json

METHODS = ("exact", "lsh", "hnsw", "ivf")
COLORS = dict(exact="black", lsh="orange!85!black", hnsw="blue!75!black", ivf="teal!80!black")
MARKS = dict(exact="square*", lsh="triangle*", hnsw="*", ivf="diamond*")
SIZES = (10000, 100000, 500000, 1000000)


def chosen(rows, size, method):
    return next(r for r in rows if r["N"] == size and r["method"] == method
                and (method == "exact" or "0.95" in r["targets"].split("/")))


def series(method, points, connect=True):
    style = f"color={COLORS[method]},mark={MARKS[method]},thick,mark size=2pt"
    if not connect:
        style += ",only marks"
    return "\\addplot+[" + style + "] coordinates {" + " ".join(f"({x:.9g},{y:.9g})" for x, y in points) + "};\n"


def group(panels, rows=2):
    return (r"\begin{tikzpicture}" + "\n" + r"\begin{groupplot}[group style={group size=2 by " + str(rows)
            + r",horizontal sep=1.65cm,vertical sep=1.8cm},width=7.15cm,height=5.65cm,grid=major,"
            + r"tick label style={font=\footnotesize},label style={font=\small},title style={font=\small},"
            + r"legend style={font=\scriptsize,draw=none,fill=white},legend pos=north west]" + "\n"
            + "\n".join(panels) + "\n" + r"\end{groupplot}\end{tikzpicture}" + "\n"
            + r"\par\smallskip{\small\textcolor{black}{$\blacksquare$ EXACT}\quad\textcolor{orange!85!black}{$\blacktriangle$ LSH}\quad\textcolor{blue!75!black}{$\bullet$ HNSW}\quad\textcolor{teal!80!black}{$\blacklozenge$ IVF}}" + "\n")


def main():
    run = ROOT / "outputs/benchmark_m3/reference"
    rows, comparisons = audit_and_report(run)
    output = ROOT / "reports/mini-project/latex/generated"
    output.mkdir(parents=True, exist_ok=True)
    figures = {}
    panels = []
    for size in SIZES:
        panel = (r"\nextgroupplot[ymode=log,xmin=0.89,xmax=1.005,ymin=1,ymax=10000,xlabel={Recall@10},"
                 + "ylabel={QPS (query/s)},legend pos=south west,title={N = " + f"{size:,}" + "}]\n")
        for method in METHODS:
            subset = [r for r in rows if r["N"] == size and r["method"] == method]
            panel += series(method, [(r["recall_at_10"], r["qps"]) for r in subset], False)
        panel += r"\draw[dashed,gray] (axis cs:0.95,1)--(axis cs:0.95,10000);" + "\n"
        panels.append(panel)
    figures["recall_qps"] = group(panels)
    def scaling(key, title, ylabel, log=True):
        panel = (r"\nextgroupplot[xmode=log," + ("ymode=log," if log else "")
                 + "title={" + title + "},ylabel={" + ylabel + "},"
                 + r"xlabel={N (vectors)},xtick={10000,100000,500000,1000000},xticklabels={10K,100K,500K,1M},"
                 + r"x tick label style={rotate=25,anchor=east},log ticks with fixed point]" + "\n")
        for method in METHODS:
            panel += series(method, [(n, chosen(rows, n, method)[key]) for n in SIZES])
        return panel
    figures["query_scaling"] = group([
        scaling("qps", "Batch throughput", "QPS (query/s)"),
        scaling("batch_amortized_ms", "Batch amortized time", "ms/query"),
        scaling("single_p50_ms", "Single-query p50", "Latency (ms)"),
        scaling("single_p95_ms", "Single-query p95", "Latency (ms)")])
    for row in rows:
        exact = chosen(rows, row["N"], "exact")
        row["speedup"] = row["qps"] / exact["qps"]
    figures["resources"] = group([
        scaling("build_seconds", "Build (one observation)", "Time (s)"),
        scaling("peak_rss_mib", "Peak process RSS", "RSS (MiB)", False),
        scaling("adapter_disk_mib", "Serialized adapter bundle", "Size (MiB)", False),
        scaling("speedup", "Batch speedup vs Exact", "Speedup (times)")])
    for name, tex in figures.items():
        (output / f"{name}.tex").write_text(tex, encoding="utf-8")
    lines = [r"\begin{tabular}{rlrrrrr}\toprule", r"N & Method & Recall & QPS & Build (s) & RSS (MiB) & Disk (MiB)\\\midrule"]
    params = [r"\begin{tabular}{rlll}\toprule", r"N & LSH $(L,K,w)$ & HNSW $efSearch$ & IVF $(nlist,nprobe)$\\\midrule"]
    for size in SIZES:
        for method in METHODS:
            r = chosen(rows, size, method)
            assert method == "exact" or r["recall_at_10"] >= .95
            lines.append(f"{size:,} & {method.upper()} & {r['recall_at_10']:.5f} & {r['qps']:.2f} & {r['build_seconds']:.2f} & {r['peak_rss_mib']:.1f} & {r['adapter_disk_mib']:.1f}" + r"\\")
        lp, hp, ip = [json.loads(chosen(rows, size, m)["parameters"]) for m in METHODS[1:]]
        params.append(f"{size:,} & ({lp['num_tables']},{lp['hashes_per_table']},{lp['bucket_width']:g}) & {hp['ef_search']} & ({ip['nlist']},{ip['nprobe']})" + r"\\")
    for name, content in (("metrics_table", lines), ("parameters_table", params)):
        (output / f"{name}.tex").write_text("\n".join(content + [r"\bottomrule\end{tabular}"]) + "\n", encoding="utf-8")
    failed = [r for r in comparisons if not r["target_met"]]
    assert len(failed) == 1 and failed[0]["method"] == "hnsw" and failed[0]["N"] == 500000
    write_json(output / "provenance.json", {
        "run": "outputs/benchmark_m3/reference", "selection": "frozen 0.95 target for scaling; all selected configs for Recall-QPS",
        "source_sha256": sha256(Path(__file__)),
        "inputs": {name: sha256(run / name) for name in ("metrics.csv", "target_comparisons.csv", "audit.json", "manifest.json", "summary.json")},
        "outputs": {p.name: sha256(p) for p in sorted(output.glob("*.tex"))},
        "checks": {"audited_configurations": len(rows), "scaling_rows": 16, "all_scaling_rows_meet_095": True,
                   "failed_targets_preserved": failed, "no_new_benchmark_measurements": True}})
    print("Generated 3 PGFPlots panels (12 axes), 2 LaTeX tables and provenance")


if __name__ == "__main__":
    main()
