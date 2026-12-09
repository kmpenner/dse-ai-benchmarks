"""v2 per-task heatmap with appended cost/latency resource columns (log-normalised)."""
import csv, glob, os, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams["svg.fonttype"] = "none"
csv.field_size_limit(10**9)

import argparse
from v2_suite_files import suite_files, suite_rescores, run_tag, out_name, coverage_filter

ap = argparse.ArgumentParser()
ap.add_argument("--suite", choices=["v2", "v2.1"], default="v2.1",
                help="v2 and v2.1 have different task IDs and judge panels; never pool them")
SUITE = ap.parse_args().suite

R = os.path.join(os.path.dirname(__file__), "..", "editio-bench", "results")
files = suite_files(R, SUITE)
# rescore overrides (single-task corrections), from this suite's rescore files only
resc = suite_rescores(R, SUITE)
files = coverage_filter(files, resc, n_tasks=27)
# drop runs with no scored rows (failed/empty)
filtered = []
for f in files:
    try:
        rs = list(csv.DictReader(open(f)))
    except Exception:
        continue
    if any((r.get("score_consensus") or "").strip() not in ("", "N/A") for r in rs):
        filtered.append(f)
files = filtered

rows, costs, tasks = {}, {}, None
task_costs = {}
for f in files:
    rs = list(csv.DictReader(open(f)))
    tasks = tasks or [r["benchmark"] for r in rs]
    tag = run_tag(f)
    sc = {}; ct_cost = 0.0; ct_lat = 0.0; ct_judge = 0.0
    costs_per_task = {}
    for r in rs:
        k = (r["model"], r["benchmark"])
        v = resc.get(k, r["score_consensus"])
        if v not in ("", None, "N/A"):
            try: sc[r["benchmark"]] = float(v)
            except ValueError: sc[r["benchmark"]] = np.nan
        else:
            sc[r["benchmark"]] = np.nan
        try:
            ac = float(r["answer_cost_usd"] or 0)
            al = float(r["answer_latency_s"] or 0)
            jc = sum(float(r[k] or 0) for k in r if k.startswith("score_cost_usd::"))
            ct_cost += ac + jc
            ct_lat += al
            costs_per_task[r["benchmark"]] = (ac + jc, al)
        except ValueError:
            pass
    rows[tag] = sc
    costs[tag] = (ct_cost, ct_lat)
    task_costs[tag] = costs_per_task

M = np.array([[rows[m].get(t, np.nan) for t in tasks] for m in rows])
ed = np.nanmean(M[:, :25], axis=1)
order = np.argsort(-ed)
M = M[order]
names = [list(rows)[i] for i in order]
ed = ed[order]
cost_arr = np.array([costs[n][0] for n in names])
lat_arr = np.array([costs[n][1] for n in names])

def log_norm(v):
    v = np.asarray(v, dtype=float)
    v = np.where(v <= 0, np.nan, v)
    # floor zeros to smallest positive value
    pos = v[np.isfinite(v) & (v > 0)]
    floor = pos.min() if pos.size else 1e-6
    v = np.where(np.isnan(v), floor, v)
    v = np.where(v <= 0, floor, v)
    lo, hi = np.log10(v.min()), np.log10(v.max())
    if hi == lo:
        return np.zeros_like(v)
    return (np.log10(v) - lo) / (hi - lo)

cost_n, lat_n = log_norm(cost_arr), log_norm(lat_arr)
n_res = 2; spacer = 1
total_cols = M.shape[1] + spacer + n_res
data = np.full((len(names), total_cols), np.nan)
data[:, :M.shape[1]] = M
data[:, -n_res:] = np.column_stack([cost_n, lat_n]) * 100.0

fig, ax = plt.subplots(figsize=(30, 0.85 * len(names) + 3), dpi=150)
im = ax.imshow(np.where(np.isnan(data), np.nan, data), cmap="YlGnBu",
               vmin=0, vmax=100, aspect="auto")
ax.set_yticks(range(len(names)))
ax.set_yticklabels([f"{n}  ({e:.1f})" for n, e in zip(names, ed)], fontsize=8)
col_labels = [t.replace("v2-q175-", "") for t in tasks] + ["", "Cost $", "Latency s"]
ax.set_xticks(range(total_cols))
ax.set_xticklabels(col_labels, rotation=60, ha="right", fontsize=8)
ax.axvline(M.shape[1] - 0.5 + spacer, color="black", linewidth=1.2)
for i in range(len(names)):
    for j in range(total_cols):
        if np.isnan(data[i, j]):
            continue
        if j < M.shape[1]:
            txt, fs = f"{M[i, j]:.0f}", 9
        elif j == total_cols - 2:
            txt, fs = f"${cost_arr[i]:.3g}", 5.5
        else:
            txt, fs = f"{lat_arr[i]:.3g}s", 5.5
        dark = data[i, j] > 55
        ax.text(j, i, txt, ha="center", va="center", fontsize=fs,
                color="white" if dark else "black")
fig.colorbar(im, ax=ax, shrink=0.6,
             label="score (0-100) | cost & latency: log-normalised, darker = cheaper/faster")
ax.set_title(f"editio-bench {SUITE} — per-task consensus scores + run cost/latency (pipeline cost: answer + judge)\n"
             "(resource columns on their own log colour scale; Gate 1 pending, not citable)", fontsize=10)
fig.tight_layout()
out = os.path.join(os.path.dirname(__file__), "..", "resac2026", out_name("v2_heatmap_cost_latency.png", SUITE))
fig.savefig(out, dpi=130)
fig.savefig(out.replace(".png", ".svg"))
print(out)
