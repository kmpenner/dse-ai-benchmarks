"""Blog chart: mean v2.1 score per task across gated runs, coloured by task group (-k / -r / -s / memo)."""
import csv, math, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from v2_suite_files import suite_files, suite_rescores, coverage_filter
csv.field_size_limit(10**9)
R = os.path.join(os.path.dirname(__file__), "..", "editio-bench", "results")
files = suite_files(R, "v2.1", verbose=False)
resc = suite_rescores(R, "v2.1")
files = coverage_filter(files, resc, n_tasks=27, verbose=False)
order, vals = [], {}
for f in files:
    for r in csv.DictReader(open(f, encoding="utf-8")):
        b = r["benchmark"].replace("v2_1-q175-", "v2-q175-").replace("v2-q175-", "")
        if b not in order: order.append(b)
        v = resc.get((r["model"], r["benchmark"]), r["score_consensus"])
        try:
            x = float(v)
            if not math.isnan(x): vals.setdefault(b, []).append(x)
        except (TypeError, ValueError): pass
grp = lambda b: "memo" if b.startswith("memo") else b.rsplit("-", 1)[-1]
col = {"k": "#d97706", "r": "#2563eb", "s": "#059669", "memo": "#9ca3af"}
name = {"k": "Knowledge (-k): no sources given", "r": "Reasoning (-r): image or witnesses given",
        "s": "TEI structure (-s): skeleton and data given", "memo": "Memorisation probes (not in editorial score)"}
order.sort(key=lambda b: ["k", "r", "s", "memo"].index(grp(b)))
means = [sum(vals[b]) / len(vals[b]) for b in order]
fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150)
ax.bar(range(len(order)), means, color=[col[grp(b)] for b in order])
ax.set_xticks(range(len(order)))
ax.set_xticklabels([b.replace("commentary-", "comm. ").replace("_", ":") for b in order], rotation=60, ha="right", fontsize=8.5)
ax.set_ylim(0, 122); ax.set_yticks(range(0, 101, 20)); ax.set_ylabel("Mean score across runs (0–100)")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=col[g], label=name[g]) for g in ["k", "r", "s", "memo"]], loc="upper left", ncol=2, fontsize=8.5, frameon=True)
ax.grid(axis="y", alpha=0.3); ax.set_axisbelow(True)
ax.set_title(f"editio-bench v2.1: mean score per task across {len(files)} runs (≥ 25/27 tasks scored)\n"
             "Codex Marchalianus p. 175. Scores are provisional pending the ground-truth audit.", fontsize=11)
fig.tight_layout()
out = os.path.join(os.path.dirname(__file__), "..", "resac2026", "blog_chart_v2_1_task_groups.png")
fig.savefig(out); print("Wrote", out, len(files), "runs")
