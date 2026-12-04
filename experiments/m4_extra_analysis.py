"""Extra analyses derived only from the audited reference run (no new measurements).

Reads outputs/benchmark_m3/reference (metrics.csv, tune_*/result.json) and
outputs/benchmark_m3/lsh_pilot.json, then writes PGFPlots/LaTeX tables to
reports/mini-project/latex/generated/extra_*.tex and a Markdown summary.
"""
import csv
import json
import math

import numpy as np

from src.data.sift1m import ROOT, sha256, write_json

RUN = ROOT / "outputs/benchmark_m3/reference"
PILOT = ROOT / "outputs/benchmark_m3/lsh_pilot.json"
OUT = ROOT / "reports/mini-project/latex/generated"
SUMMARY_MD = ROOT / "reports/mini-project/EXTRA_ANALYSIS.md"
SIZES = (10000, 100000, 500000, 1000000)
METHODS = ("exact", "lsh", "hnsw", "ivf")
COLORS = dict(exact="black", lsh="orange!85!black", hnsw="blue!75!black", ivf="teal!80!black")
MARKS = dict(exact="square*", lsh="triangle*", hnsw="*", ivf="diamond*")
RAW_FLOAT32_BYTES = 128 * 4
MIB = 2 ** 20
GIB = 2 ** 30


def load_rows():
    with (RUN / "metrics.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row["N"] = int(row["N"])
        for key in ("recall_at_10", "qps", "median_seconds", "std_seconds", "batch_amortized_ms",
                    "single_p50_ms", "single_p95_ms", "build_seconds", "peak_rss_mib", "adapter_disk_mib"):
            row[key] = float(row[key])
    return rows


def chosen(rows, size, method):
    return next(r for r in rows if r["N"] == size and r["method"] == method
                and (method == "exact" or "0.95" in r["targets"].split("/")))


def tuning_curves():
    curves = {}
    for path in sorted(RUN.glob("tune_n*_*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        key = (result["size"], result["method"])
        for trial in result["trials"]:
            curves.setdefault(key, []).append({
                "parameters": trial["parameters"], "recall": trial["recall_at_10"], "qps": trial["qps"],
                "mean_candidates": trial.get("mean_candidates"), "source": str(path.relative_to(ROOT).as_posix())})
    return curves


def fit_power(sizes, values):
    x, y = np.log(np.asarray(sizes, float)), np.log(np.asarray(values, float))
    slope, intercept = np.polyfit(x, y, 1)
    residual = y - (slope * x + intercept)
    r2 = 1 - residual.var() / y.var() if y.var() > 0 else 1.0
    return float(slope), float(r2)


def num(value, digits=2):
    return f"{value:,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def coords(points):
    return " ".join(f"({x:.9g},{y:.9g})" for x, y in points)


def recall_qps_figure(rows, curves):
    panels = []
    for size in SIZES:
        panel = (r"\nextgroupplot[ymode=log,xmin=0.68,xmax=1.01,ymin=1,ymax=10000,xlabel={Recall@10},"
                 + "ylabel={QPS (query/s)},legend pos=south west,title={N = " + f"{size:,}" + "}]\n")
        for method in ("hnsw", "ivf", "lsh"):
            points = sorted((t["recall"], t["qps"]) for t in curves.get((size, method), []))
            if points:
                style = f"color={COLORS[method]},mark={MARKS[method]},mark size=1.4pt,thin,dashed"
                if method == "lsh":
                    style += ",only marks"
                panel += r"\addplot+[" + style + "] coordinates {" + coords(points) + "};\n"
        for method in METHODS:
            points = [(r["recall_at_10"], r["qps"]) for r in rows if r["N"] == size and r["method"] == method]
            panel += (r"\addplot+[color=" + COLORS[method] + ",mark=" + MARKS[method]
                      + ",only marks,mark size=3pt,mark options={draw=black}] coordinates {" + coords(points) + "};\n")
        panel += r"\draw[dotted,gray] (axis cs:0.95,1)--(axis cs:0.95,10000);" + "\n"
        panels.append(panel)
    return (r"\begin{tikzpicture}" + "\n" + r"\begin{groupplot}[group style={group size=2 by 2,horizontal sep=1.65cm,"
            r"vertical sep=1.8cm},width=7.15cm,height=5.65cm,grid=major,tick label style={font=\footnotesize},"
            r"label style={font=\small},title style={font=\small}]" + "\n" + "\n".join(panels)
            + r"\end{groupplot}\end{tikzpicture}" + "\n"
            + r"\par\smallskip{\small Nét đứt: toàn bộ grid tuning (256 tuning query, 1 lượt đo). "
            r"Điểm viền đen: cấu hình đã chốt, đo trên evaluation (3 lượt). "
            r"\textcolor{black}{$\blacksquare$ EXACT}\quad\textcolor{orange!85!black}{$\blacktriangle$ LSH}\quad"
            r"\textcolor{blue!75!black}{$\bullet$ HNSW}\quad\textcolor{teal!80!black}{$\blacklozenge$ IVF}}" + "\n")


def scaling_table(rows):
    metrics = (("batch_amortized_ms", "ms/query (batch)"), ("build_seconds", "Build"),
               ("peak_rss_mib", "Peak RSS"), ("adapter_disk_mib", "Bundle"))
    fits = {}
    for method in METHODS:
        selected = [chosen(rows, size, method) for size in SIZES]
        fits[method] = {key: fit_power(SIZES, [r[key] for r in selected]) for key, _ in metrics}
    lines = [r"\begin{tabular}{l" + "r" * len(metrics) + "}\\toprule",
             "Method & " + " & ".join(f"$b$ {label}" for _, label in metrics) + r"\\\midrule"]
    for method in METHODS:
        cells = [f"{num(fits[method][key][0])} ({num(fits[method][key][1])})" for key, _ in metrics]
        lines.append(method.upper() + " & " + " & ".join(cells) + r"\\")
    lines.append(r"\bottomrule\end{tabular}")
    return "\n".join(lines) + "\n", fits


def single_ratio_table(rows):
    ratios = {}
    lines = [r"\begin{tabular}{lrrrrrr}\toprule",
             r"Method & \multicolumn{2}{c}{10K} & \multicolumn{2}{c}{1M} & \multicolumn{2}{c}{p50/batch}\\",
             r" & batch ms & p50 ms & batch ms & p50 ms & 10K & 1M\\\midrule"]
    for method in METHODS:
        a, b = chosen(rows, 10000, method), chosen(rows, 1000000, method)
        ra, rb = a["single_p50_ms"] / a["batch_amortized_ms"], b["single_p50_ms"] / b["batch_amortized_ms"]
        ratios[method] = {"10K": ra, "1M": rb}
        lines.append(f"{method.upper()} & {num(a['batch_amortized_ms'], 3)} & {num(a['single_p50_ms'])} & "
                     f"{num(b['batch_amortized_ms'], 3)} & {num(b['single_p50_ms'])} & {num(ra, 1)}$\\times$ & {num(rb, 1)}$\\times$\\\\")
    lines.append(r"\bottomrule\end{tabular}")
    return "\n".join(lines) + "\n", ratios


def memory_table(rows):
    data = {}
    lines = [r"\begin{tabular}{lrrrrr}\toprule",
             r"Method & Bundle B/vector & RSS B/vector & 10M (GiB) & 100M (GiB) & 1B (GiB)\\\midrule"]
    for method in METHODS:
        r = chosen(rows, 1000000, method)
        bundle = r["adapter_disk_mib"] * MIB / 1e6
        rss = r["peak_rss_mib"] * MIB / 1e6
        extrap = {n: bundle * n / GIB for n in (10 ** 7, 10 ** 8, 10 ** 9)}
        data[method] = {"bundle_bytes_per_vector": bundle, "rss_bytes_per_vector": rss,
                        "extrapolated_bundle_gib": {str(k): v for k, v in extrap.items()}}
        lines.append(f"{method.upper()} & {num(bundle, 0)} & {num(rss, 0)} & "
                     + " & ".join(num(v, 1) for v in extrap.values()) + r"\\")
    lines.append(r"\midrule Raw float32 128-D & " + f"{RAW_FLOAT32_BYTES} & -- & "
                 + " & ".join(num(RAW_FLOAT32_BYTES * n / GIB, 1) for n in (10 ** 7, 10 ** 8, 10 ** 9)) + r"\\")
    lines.append(r"\bottomrule\end{tabular}")
    return "\n".join(lines) + "\n", data


def stability(rows, curves):
    cv = {}
    for method in METHODS:
        values = [r["std_seconds"] / r["median_seconds"] for r in rows if r["method"] == method]
        cv[method] = {"min": min(values), "median": float(np.median(values)), "max": max(values)}
    worst = max(rows, key=lambda r: r["std_seconds"] / r["median_seconds"])
    inversions = []
    for (size, method), trials in sorted(curves.items()):
        if method not in ("hnsw", "ivf"):
            continue
        key = "ef_search" if method == "hnsw" else "nprobe"
        ordered = sorted(trials, key=lambda t: t["parameters"][key])
        for low, high in zip(ordered, ordered[1:]):
            if high["qps"] > low["qps"] * 1.05:
                inversions.append({"N": size, "method": method, "low": low["parameters"][key],
                                   "high": high["parameters"][key], "qps_low": low["qps"], "qps_high": high["qps"]})
    lines = [r"\begin{tabular}{lrrr}\toprule", r"Method & CV min & CV median & CV max\\\midrule"]
    for method in METHODS:
        lines.append(f"{method.upper()} & " + " & ".join(f"{num(100 * cv[method][k], 1)}\\%" for k in ("min", "median", "max")) + r"\\")
    lines.append(r"\bottomrule\end{tabular}")
    return "\n".join(lines) + "\n", {"cv": cv, "worst": {"N": worst["N"], "method": worst["method"],
                                                           "cv": worst["std_seconds"] / worst["median_seconds"]},
                                     "tuning_qps_inversions": inversions}


def lsh_pilot_figure(pilot):
    size = pilot["subset_size"]
    points = []
    for trial in pilot["trials"]:
        p = trial["parameters"]
        points.append({"L": p["num_tables"], "K": p["hashes_per_table"], "w": p["bucket_width"],
                       "recall": trial["recall"], "candidate_fraction": trial["candidate_mean"] / size,
                       "qps": len(pilot["query_ids"]) / trial["search_seconds"]})
    body = " ".join(f"({100 * t['candidate_fraction']:.6g},{t['recall']:.6g})" for t in points)
    tex = (r"\begin{tikzpicture}\begin{axis}[width=10cm,height=6cm,grid=major,xmode=log,"
           r"xlabel={Candidate trung bình (\% base 10K, log)},ylabel={Recall@10},ymin=0,ymax=1.02,"
           r"tick label style={font=\footnotesize},label style={font=\small}]" + "\n"
           + r"\addplot+[only marks,color=orange!85!black,mark=triangle*,mark size=2.5pt] coordinates {" + body + "};\n"
           + r"\draw[dotted,gray] (axis cs:0.01,0.95)--(axis cs:100,0.95);" + "\n"
           + r"\end{axis}\end{tikzpicture}" + "\n")
    return tex, points


def supplementary_tables(rows):
    """Tables for D1-D3 from the latest supplementary run (separate machine/run from reference)."""
    latest = ROOT / "outputs/supplementary/latest.json"
    if not latest.exists():
        return {}, None
    run = ROOT / json.loads(latest.read_text(encoding="utf-8"))["run"]
    with (run / "metrics.csv").open(encoding="utf-8") as stream:
        supp = list(csv.DictReader(stream))
    targets = {(r["N"], r["method"], r["parameters"]): r["targets"] for r in rows}

    def pick(size, method):
        for r in supp:
            if int(r["N"]) == size and r["method"] == method:
                tag = targets.get((size, method, r["parameters"]))
                if method in ("exact", "flat") or (tag and "0.95" in tag.split("/")):
                    return r
        raise ValueError(f"Missing supplementary row N={size} {method}")

    f = lambda r, key, d=2: num(float(r[key]), d) if r[key] not in ("", None) else "--"
    speed = [r"\begin{tabular}{rlrrrr}\toprule",
             r"N & Method & Recall@10 & QPS & $\times$ Exact NumPy & $\times$ Faiss Flat\\\midrule"]
    lat = [r"\begin{tabular}{rlrrrr}\toprule",
           r"N & Method & p50 wrapper & p50 clean & p50 Faiss core & Rerank/batch\\\midrule"]
    data = {}
    for size in SIZES:
        for method in ("exact", "flat", "lsh", "hnsw", "ivf"):
            r = pick(size, method)
            name = "FAISS FLAT" if method == "flat" else method.upper()
            speed.append(f"{size:,} & {name} & {f(r, 'recall_at_10', 5)} & {f(r, 'qps_clean')} & "
                         f"{f(r, 'speedup_vs_exact_numpy')} & {f(r, 'speedup_vs_faiss_flat')}" + r"\\")
            share = "--" if not r["rerank_share"] else (r"$\approx$0\%" if float(r["rerank_share"]) < 0.02
                                                        else num(100 * float(r["rerank_share"]), 0) + r"\%")
            lat.append(f"{size:,} & {name} & {f(r, 'single_p50_wrapper_ms')} & {f(r, 'single_p50_clean_ms')} & "
                       f"{f(r, 'single_p50_faiss_core_ms')} & {share}" + r"\\")
            data[f"{size}_{method}"] = r
        if size != SIZES[-1]:
            speed.append(r"\midrule")
            lat.append(r"\midrule")
    speed.append(r"\bottomrule\end{tabular}")
    lat.append(r"\bottomrule\end{tabular}")
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    tables = {"extra_supp_speedup.tex": "\n".join(speed) + "\n", "extra_supp_latency.tex": "\n".join(lat) + "\n"}
    return tables, {"run": run.relative_to(ROOT).as_posix(), "metrics_sha256": sha256(run / "metrics.csv"),
                    "processor": manifest["processor"], "python": manifest["python"],
                    "physical_memory_gib": manifest["physical_memory_bytes"] / GIB, "selected_rows": data,
                    "all_recalls_match_reference": all(r["recall_matches_reference"] in ("True", "") for r in supp)}


def main():
    rows = load_rows()
    curves = tuning_curves()
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    scaling_tex, fits = scaling_table(rows)
    ratio_tex, ratios = single_ratio_table(rows)
    memory_tex, memory = memory_table(rows)
    stability_tex, stable = stability(rows, curves)
    pilot_tex, pilot_points = lsh_pilot_figure(pilot)
    outputs = {"extra_recall_qps_curves.tex": recall_qps_figure(rows, curves),
               "extra_scaling_fit.tex": scaling_tex, "extra_single_ratio.tex": ratio_tex,
               "extra_memory.tex": memory_tex, "extra_stability.tex": stability_tex,
               "extra_lsh_pilot.tex": pilot_tex}
    supp_tables, supp = supplementary_tables(rows)
    outputs.update(supp_tables)
    for name, tex in outputs.items():
        (OUT / name).write_text(tex, encoding="utf-8")
    results = {"scaling_fits": {m: {k: {"exponent_b": v[0], "r2": v[1]} for k, v in f.items()} for m, f in fits.items()},
               "single_over_batch": ratios, "memory": memory, "stability": stable, "lsh_pilot": pilot_points,
               "tuning_curves": {f"{s}_{m}": [{"parameters": t["parameters"], "recall": t["recall"], "qps": t["qps"]}
                                               for t in ts] for (s, m), ts in sorted(curves.items())}}
    write_json(OUT / "extra_provenance.json", {
        "description": "Derived only from audited reference artifacts; no new measurements",
        "source_sha256": sha256(ROOT / "experiments/m4_extra_analysis.py"),
        "inputs": {"metrics.csv": sha256(RUN / "metrics.csv"), "lsh_pilot.json": sha256(PILOT),
                   **{p.relative_to(ROOT).as_posix(): sha256(p) for p in sorted(RUN.glob("tune_n*_*/result.json"))}},
        "outputs": {name: sha256(OUT / name) for name in outputs}, "results": results,
        "supplementary": supp})
    write_markdown(fits, ratios, memory, stable, pilot_points, curves, supp)
    print(f"Wrote {len(outputs)} LaTeX files, extra_provenance.json and {SUMMARY_MD.relative_to(ROOT).as_posix()}")


def write_markdown(fits, ratios, memory, stable, pilot_points, curves, supp=None):
    md = ["# Phân tích bổ sung từ run reference (không đo mới)", "",
          "Sinh bởi `python -m experiments.m4_extra_analysis` từ `outputs/benchmark_m3/reference/` "
          "(đã audit) và `outputs/benchmark_m3/lsh_pilot.json`. Checksum input/output trong "
          "`reports/mini-project/latex/generated/extra_provenance.json`.", "",
          "## B2. Scaling theo N: hồi quy log–log `metric ∝ N^b` (cấu hình 0,95; R² trong ngoặc)", "",
          "| Method | b ms/query | b build | b peak RSS | b bundle |", "| --- | ---: | ---: | ---: | ---: |"]
    for m in METHODS:
        f = fits[m]
        md.append(f"| {m} | " + " | ".join(f"{f[k][0]:.2f} ({f[k][1]:.2f})" for k in
                                         ("batch_amortized_ms", "build_seconds", "peak_rss_mib", "adapter_disk_mib")) + " |")
    md += ["", "Chỉ 4 điểm N, cấu hình thay đổi theo N và có overhead cố định: đây là xu hướng thực nghiệm, "
           "không phải chứng minh độ phức tạp.", "",
           "## B3. Single-query p50 so với batch ms/query", "", "| Method | 10K | 1M |", "| --- | ---: | ---: |"]
    md += [f"| {m} | {ratios[m]['10K']:.1f}× | {ratios[m]['1M']:.1f}× |" for m in METHODS]
    md += ["", "## B4. Bộ nhớ theo vector ở 1M và ngoại suy tuyến tính bundle (ước tính, không đo)", "",
           "| Method | Bundle B/vector | RSS B/vector | 10M GiB | 100M GiB | 1B GiB |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for m in METHODS:
        d = memory[m]
        e = d["extrapolated_bundle_gib"]
        md.append(f"| {m} | {d['bundle_bytes_per_vector']:.0f} | {d['rss_bytes_per_vector']:.0f} | "
                  f"{e[str(10**7)]:.1f} | {e[str(10**8)]:.1f} | {e[str(10**9)]:.1f} |")
    md += ["", "## B5. Độ ổn định thời gian đo (CV = std/median của 3 lượt evaluation)", "",
           "| Method | CV min | CV median | CV max |", "| --- | ---: | ---: | ---: |"]
    md += [f"| {m} | {100*stable['cv'][m]['min']:.1f}% | {100*stable['cv'][m]['median']:.1f}% | {100*stable['cv'][m]['max']:.1f}% |" for m in METHODS]
    w = stable["worst"]
    md += ["", f"CV lớn nhất: {w['method']} N={w['N']:,} ({100*w['cv']:.1f}%).", "",
           "Nghịch lý trên grid tuning (tham số tìm rộng hơn nhưng QPS cao hơn > 5%, do đo 1 lượt):", ""]
    md += [f"- N={i['N']:,} {i['method']}: {i['low']} → {i['high']}: QPS {i['qps_low']:.0f} → {i['qps_high']:.0f}"
           for i in stable["tuning_qps_inversions"]] or ["- Không có"]
    md += ["", "## B6. LSH pilot 10K (1.000 tuning query)", "",
           "| L | K | w | Recall@10 | Candidate % base | QPS |", "| ---: | ---: | ---: | ---: | ---: | ---: |"]
    md += [f"| {p['L']} | {p['K']} | {p['w']:g} | {p['recall']:.4f} | {100*p['candidate_fraction']:.1f}% | {p['qps']:.0f} |"
           for p in sorted(pilot_points, key=lambda p: p["candidate_fraction"])]
    md += ["", "## B1. Đường Recall–QPS từ grid tuning (256 tuning query, 1 lượt đo)", ""]
    for (size, method), trials in sorted(curves.items()):
        if method in ("hnsw", "ivf"):
            key = "ef_search" if method == "hnsw" else "nprobe"
            pts = ", ".join(f"{t['parameters'][key]}: {t['recall']:.3f}/{t['qps']:.0f}" for t in
                            sorted(trials, key=lambda t: t["parameters"][key]))
            md.append(f"- N={size:,} {method} ({key}: recall/QPS): {pts}")
    if supp:
        md += ["", "## D1–D3. Thí nghiệm bổ sung (run riêng, máy khác reference)", "",
               f"Run `{supp['run']}`; CPU {supp['processor']}; Python {supp['python']}; "
               f"RAM {supp['physical_memory_gib']:.1f} GiB. Recall khớp reference ở mọi cấu hình: "
               f"**{'có' if supp['all_recalls_match_reference'] else 'KHÔNG'}**. Cấu hình 0,95; "
               "QPS và speedup dùng chế độ clean, chỉ so sánh trong cùng run.", "",
               "| N | Method | Recall | QPS clean | × Exact NumPy | × Faiss Flat | p50 wrapper ms | p50 clean ms | p50 Faiss core ms | Rerank share |",
               "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for key, r in supp["selected_rows"].items():
            g = lambda k, d=2: f"{float(r[k]):.{d}f}" if r[k] not in ("", None) else "-"
            share = "-" if not r["rerank_share"] else ("≈0% (nhiễu)" if float(r["rerank_share"]) < 0.02
                                                       else f"{100 * float(r['rerank_share']):.0f}%")
            md.append(f"| {int(r['N']):,} | {r['method']} | {g('recall_at_10', 5)} | {g('qps_clean', 1)} | "
                      f"{g('speedup_vs_exact_numpy')} | {g('speedup_vs_faiss_flat')} | {g('single_p50_wrapper_ms')} | "
                      f"{g('single_p50_clean_ms')} | {g('single_p50_faiss_core_ms')} | {share} |")
    SUMMARY_MD.write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
