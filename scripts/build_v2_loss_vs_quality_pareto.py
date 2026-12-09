"""Build publication-grade Pareto chart: Unified Efficiency Loss (x-axis, log scale) vs Editorial Quality (y-axis)."""
import csv, glob, os, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from adjustText import adjust_text

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "sans-serif"
csv.field_size_limit(10**9)

KNOWLEDGE_TASKS = ["v2-q175-catalogue-k", "v2-q175-apparatus-k", "v2-q175-reception-k"]
REASONING_TASKS = [
    "v2-q175-layout-r", "v2-q175-transcribe-r", "v2-q175-reconcile-r", "v2-q175-normalize-r",
    "v2-q175-parse-r", "v2-q175-ner-r", "v2-q175-collate-r", "v2-q175-translate-r",
    "v2-q175-commentary-1_16-20-r", "v2-q175-commentary-1_21-24-r",
]
STRUCTURE_TASKS = [
    "v2-q175-catalogue-s", "v2-q175-layout-s", "v2-q175-transcribe-s", "v2-q175-reconcile-s",
    "v2-q175-normalize-s", "v2-q175-parse-s", "v2-q175-ner-s", "v2-q175-collate-s",
    "v2-q175-apparatus-s", "v2-q175-translate-s", "v2-q175-reception-s", "v2-q175-commentary-s",
]
MEMO_TASKS = ["v2-q175-memo-text", "v2-q175-memo-translation"]
TASKS_ORDER = KNOWLEDGE_TASKS + REASONING_TASKS + STRUCTURE_TASKS + MEMO_TASKS

def canon_task_id(tid: str) -> str:
    tid = re.sub(r"^v2[._]1-q175-", "v2-q175-", tid)
    r_cand = re.sub(r"-k$", "-r", tid)
    return r_cand if r_cand in REASONING_TASKS else tid

def tq(e: float) -> float:
    """1/(1 - score/100). Monotonic in score; stretches top end (88.8->8.9, 80->5)."""
    pts = e / 100.0
    return 1.0 / (1.0 - pts) if pts < 1.0 else float("inf")

import argparse
from v2_suite_files import suite_files, suite_rescores, run_tag, out_name, coverage_filter

ap = argparse.ArgumentParser()
ap.add_argument("--suite", choices=["v2", "v2.1"], default="v2.1",
                help="v2 and v2.1 have different task IDs and judge panels; never pool them")
ap.add_argument("--highlight", default="", help="run tag to mark with an arrowed callout, e.g. meta/muse-ember-1.1_free_minimal")
_args = ap.parse_args()
SUITE = _args.suite
HIGHLIGHT = _args.highlight

R = os.path.join(os.path.dirname(__file__), "..", "editio-bench", "results")
files = suite_files(R, SUITE)
resc = suite_rescores(R, SUITE, canon_task_id)
files = coverage_filter(files, resc, canon_task_id, n_tasks=27)

rows, costs = {}, {}
for f in files:
    rs = list(csv.DictReader(open(f)))
    tag = run_tag(f)
    sc, ct = {}, {}
    for r in rs:
        cid = canon_task_id(r["benchmark"])
        try: ct[cid] = (float(r["answer_cost_usd"] or 0), float(r["answer_latency_s"] or 0))
        except ValueError: ct[cid] = (np.nan, np.nan)
        k = (r["model"], cid)
        v = resc.get(k, r["score_consensus"])
        sc[cid] = float(v) if v not in ("", None, "N/A") else np.nan
    rows[tag] = sc
    costs[tag] = ct

PAID = {
    "minimax/minimax-m3.1-flash:free_none": 0.1163,
    "particle-ai/particle-1:free_none": 0.0292,
}

data = []
zero_cost = []  # free runs with $0 answer cost: L = 0 is an artefact, so they are not plotted (named in the note box)
for n in rows:
    # Editorial tasks (first 25 tasks: 3 K + 10 R + 12 S)
    ed_scores = [rows[n].get(t, np.nan) for t in TASKS_ORDER[:25]]
    valid_scores = [s for s in ed_scores if not np.isnan(s)]
    # Gate at models that completed the suite (>= 22/25 tasks)
    if len(valid_scores) < 20:
        continue
    e = float(np.mean(valid_scores))
    c = PAID.get(n) or sum(v[0] for v in costs[n].values() if not np.isnan(v[0]))
    l = sum(v[1] for v in costs[n].values() if not np.isnan(v[1]))
    if c <= 0 and l > 0 and e > 0:
        zero_cost.append(n)
    if c <= 0 or l <= 0 or e <= 0:
        continue
    pts = e / 100.0
    loss = ((1.0 - pts) / pts) * (c * l)
    data.append({
        "name": n,
        "quality": e,
        "quality_t": tq(e),
        "cost": c,
        "latency": l,
        "loss": loss
    })

# Deduplicate duplicates like gemini-3.7-flash_low vs none
seen = set()
clean_data = []
for d in data:
    if d["name"] == "gemini-3.7-flash_low":
        continue
    clean_data.append(d)

data = clean_data

# Compute 2D Pareto frontier: minimize loss (x), maximize quality (y)
# A point p is on the Pareto frontier if no point q has (q.loss <= p.loss and q.quality >= p.quality) with at least one strict inequality.
pareto_points = []
for p in data:
    dominated = False
    for q in data:
        if q["name"] == p["name"]:
            continue
        if q["loss"] <= p["loss"] and q["quality"] >= p["quality"]:
            if q["loss"] < p["loss"] or q["quality"] > p["quality"]:
                dominated = True
                break
    if not dominated:
        pareto_points.append(p)

pareto_points.sort(key=lambda d: d["loss"])

print("PARETO FRONTIER POINTS:")
for p in pareto_points:
    print(f"  {p['name']:40s} | Loss: {p['loss']:8.3f} | Quality: {p['quality']:5.2f} | T={p['quality_t']:5.2f} | Cost: ${p['cost']:6.4f} | Lat: {p['latency']:6.1f}s")

# Provider classification & colors
def provider(n):
    for k, p in [("claude", "Anthropic"), ("gpt", "OpenAI"), ("gemini", "Google"), ("gemma", "Google"),
                 ("flash-lite", "Google"), ("meta", "Meta"), ("kimi", "Moonshot"), ("deepseek", "DeepSeek"),
                 ("minimax", "MiniMax"), ("nex-agi", "Nex-AGI"), ("sakana", "Sakana"), ("nvidia", "NVIDIA")]:
        if k in n.lower(): return p
    return "Other"

PCOL = {
    "Anthropic": "#d97706",    # Amber/orange
    "OpenAI": "#059669",       # Emerald green
    "Google": "#2563eb",       # Blue
    "Meta": "#7c3aed",         # Purple
    "Nex-AGI": "#e11d48",      # Crimson / Rose
    "Moonshot": "#db2777",     # Pink
    "DeepSeek": "#0891b2",     # Cyan
    "MiniMax": "#65a30d",      # Lime
    "NVIDIA": "#16a34a",       # Forest green
    "Other": "#64748b"         # Slate
}

# Clean display label
def format_label(name):
    # Strip paths, extensions, suffixes
    n = name.split("/")[-1].replace("_none", "").replace(".csv", "").replace("_", " ")
    return n

fig, ax = plt.subplots(figsize=(14, 9), dpi=140)

# 1. Plot Pareto Frontier Step / Hull Line
px = [p["loss"] for p in pareto_points]
py = [p["quality_t"] for p in pareto_points]

# Staircase/monotone line connecting frontier points
ax.plot(px, py, color="#dc2626", linestyle="--", linewidth=2.0, zorder=2, label="Pareto Frontier (Optimal Tradeoff)")
ax.scatter(px, py, color="#dc2626", s=140, edgecolors="#7f1d1d", linewidths=2.0, zorder=5)

# 2. Scatter plot for all models grouped by provider
providers_in_data = set(provider(d["name"]) for d in data)
for prov, col in PCOL.items():
    if prov not in providers_in_data:
        continue
    pts = [d for d in data if provider(d["name"]) == prov]
    xs = [d["loss"] for d in pts]
    ys = [d["quality_t"] for d in pts]
    sizes = [np.clip(d["cost"] * 60 + 40, 40, 350) for d in pts]
    ax.scatter(xs, ys, color=col, s=sizes, alpha=0.75, edgecolors="#1e293b", linewidths=1.0, zorder=3, label=prov)

# 3. Text annotations with adjustText
texts = []
pareto_names = set(p["name"] for p in pareto_points)

# Models of special interest or on Pareto frontier
frontier_or_highlight = {
    "anthropic/claude-fable-5.2_none", "google/gemini-4-carbon_none", "meta/muse-ember_none",
    "meta/muse-spark-1.3-contributor_none", "nex-agi/nex-n2.5-mini_none", "openai/gpt-6.1-terra_none",
    "claude-fable-5.1_none", "claude-opus-5.5_none", "gemini-4-argon_none", "gpt-6-astra_none",
    "gemini-3.8-flash_none", "deepseek/deepseek-v4.1-flash-1017_none", "claude-haiku-5.5_none",
    "nvidia/nemotron-3.5-super-vl_none", "nex-agi/nex-n2.6_none", "fireworks/ember-1_none"
}

for d in data:
    is_pareto = d["name"] in pareto_names
    is_highlight = d["name"] in frontier_or_highlight
    
    # We label Pareto models + key frontier models, plus subtle labels for others
    lbl = format_label(d["name"])
    if HIGHLIGHT and d["name"] == HIGHLIGHT:
        continue  # the NEW callout labels this point
    if is_pareto:
        txt = ax.text(
            d["loss"], d["quality_t"],
            f"★ {lbl} (T={d['quality_t']:.1f}, {d['quality']:.1f} pts, L={d['loss']:.2f})",
            fontsize=8.5, weight="bold", color="#991b1b" if is_pareto else "#0f172a",
            zorder=6
        )
        texts.append(txt)
    elif is_highlight:
        txt = ax.text(
            d["loss"], d["quality_t"],
            f"{lbl} (T={d['quality_t']:.1f})",
            fontsize=7.5, weight="semibold", color="#1e293b",
            zorder=4
        )
        texts.append(txt)


# Scales and limits
ax.set_xscale("log")
ax.set_ylim(1.0, 11.0)
ax.set_xlim(min(1.0, min(d["loss"] for d in data if d["loss"] > 0) / 2.5), max(d["loss"] for d in data) * 2.2)
# Place labels only after the limits are final, or points outside the default range get no leader line
adjust_text(
    texts,
    ax=ax,
    expand=(1.35, 1.45),
    x=[d["loss"] for d in data], y=[d["quality_t"] for d in data],
    force_static=(0.4, 0.6),
    arrowprops=dict(arrowstyle="->", color="#94a3b8", lw=0.7, alpha=0.8)
)

# Grid and styling
ax.grid(True, which="major", color="#cbd5e1", linestyle="--", linewidth=0.8, alpha=0.8)
ax.grid(True, which="minor", color="#f1f5f9", linestyle=":", linewidth=0.5, alpha=0.6)
ax.set_axisbelow(True)

# Annotations explaining axes
ax.set_xlabel(r"$\longleftarrow$ Better Efficiency   |   Unified Efficiency Loss $\mathcal{L}_{\mathrm{unified}} = \left(\frac{1 - \mathrm{pts}}{\mathrm{pts}}\right) \times (\mathrm{Cost} \times \mathrm{Latency})$   (Log Scale)", fontsize=11, weight="bold", labelpad=10)
ax.set_ylabel(r"Higher Quality $\longrightarrow$   |   T = 1/(1 − score/100)", fontsize=11, weight="bold", labelpad=10)
# right-hand axis: the editorial score (0-100) that each T value corresponds to
sec = ax.secondary_yaxis("right", functions=(lambda T: 100 * (1 - 1 / np.maximum(T, 1e-9)), lambda s: 1 / np.maximum(1 - s / 100, 1e-9)))
sec.set_yticks([50, 70, 80, 85, 88, 90])
sec.set_ylabel("Editorial score (25 tasks)", fontsize=11, weight="bold", labelpad=10)

ax.set_title(
    f"editio-bench {SUITE}: quality vs. unified loss (Codex Marchalianus p. 175, 25 editorial tasks)\n"
    "Best trade-offs are top-left. Scores are provisional pending the ground-truth audit.",
    fontsize=12, weight="bold", pad=15
)

# Subtitle / note box
props = dict(boxstyle='round,pad=0.5', facecolor='#f8fafc', edgecolor='#cbd5e1', alpha=0.95)
ax.text(
    0.98, 0.04,
    "Pareto Frontier Models (answer cost):\n" + "\n".join(
        f" • {format_label(p['name'])}: T={p['quality_t']:.1f} ({p['quality']:.1f} pts) | "
        f"${p['cost']:.3f} | {p['latency']:.0f}s | L = {p['loss']:.2f}"
        for p in pareto_points) + (
        "\nNot plotted (answer cost $0, so L undefined): " + ", ".join(format_label(n) for n in zero_cost)
        if zero_cost else ""),
    transform=ax.transAxes, fontsize=8.5, verticalalignment='bottom', horizontalalignment='right', bbox=props, zorder=10
)

# Legend formatting
handles, labels = ax.get_legend_handles_labels()
# Place legend outside or upper right
ax.legend(handles, labels, loc="upper left", frameon=True, facecolor="#ffffff", framealpha=0.9, edgecolor="#cbd5e1", fontsize=8.5, borderpad=0.8)

plt.tight_layout()

out_png = os.path.join(os.path.dirname(__file__), "..", "resac2026", out_name("v2_pareto_quality_vs_loss.png", SUITE))
out_svg = out_png.replace(".png", ".svg")
for d in data:
    if HIGHLIGHT and d["name"] == HIGHLIGHT:
        ax.annotate(f"NEW: {d['name'].split('/')[-1]}\n{d['quality']:.1f} pts, L = {d['loss']:.2f}",
                    xy=(d["loss"], d["quality_t"]), xytext=(d["loss"] * 0.5, d["quality_t"] - 0.9), va="top",
                    fontsize=10, weight="bold", color="#b91c1c", ha="left",
                    arrowprops=dict(arrowstyle="-|>", color="#b91c1c", lw=1.8),
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="#fff7ed", edgecolor="#b91c1c"))
fig.savefig(out_png, dpi=160)
fig.savefig(out_svg)
print(f"Wrote {out_png}")
print(f"Wrote {out_svg}")

# Frontier as data: the source of the chart's note box
out_csv = out_png.replace(".png", "_frontier.csv")
with open(out_csv, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["suite", "model", "score", "T", "cost_usd", "latency_s", "loss"])
    for p in pareto_points:
        w.writerow([SUITE, p["name"], f"{p['quality']:.2f}", f"{p['quality_t']:.2f}",
                    f"{p['cost']:.4f}", f"{p['latency']:.1f}", f"{p['loss']:.3f}"])
print(f"Wrote {out_csv}")
