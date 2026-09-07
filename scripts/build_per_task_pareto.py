"""Per-task Pareto charts: quality vs cost and quality vs latency, one panel
per task, for the clean re-run (editio-bench/resac2026_clean_sweep.json +
editio-bench/results/phase_*_sweep.csv).

The master-level Pareto charts (clean_chart_pareto_cost.png /
_latency.png) look at *total* cost/latency across all 13 tasks. This script
answers a different question: for a single task (e.g. "V: Aramaic"), which
model+effort configs are Pareto-optimal on that task alone? A model can be
on the frontier overall while being dominated on a specific task, or vice
versa.

Cost per task = that task's answer_cost_usd + its judge scoring costs
(score_cost_usd::*, including the tiebreak scorer when triggered).
Latency per task = that task's answer_latency_s (judge latency isn't
captured upstream).

Usage: python3 scripts/build_per_task_pareto.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
EB = ROOT / "editio-bench"
SWEEP_JSON = EB / "resac2026_clean_sweep.json"
OUT_DIR = ROOT / "resac2026"

TASK_ORDER = [
    "trans-greek-marchalianus-p11", "trans-latin-vatlat629-f3v", "trans-aramaic-4q530-f2ii",
    "coll-greek-marchalianus-vitae", "coll-latin-vatlat629-isidore", "coll-aramaic-4q530-giants-parallels",
    "translat-greek-marchalianus-siloam", "translat-latin-vatlat629-seraphim", "translat-aramaic-4q530-tree-vision",
    "annot-greek-marchalianus-tei-msd", "annot-latin-vatlat629-abbreviations", "annot-aramaic-4q530-morphology",
    "encode-greek-marchalianus-teiheader",
]
TASK_LABEL = {
    "trans-greek-marchalianus-p11": "V: Greek", "trans-latin-vatlat629-f3v": "V: Latin",
    "trans-aramaic-4q530-f2ii": "V: Aramaic", "coll-greek-marchalianus-vitae": "C: Greek",
    "coll-latin-vatlat629-isidore": "C: Latin", "coll-aramaic-4q530-giants-parallels": "C: Aramaic",
    "translat-greek-marchalianus-siloam": "Tr: Greek", "translat-latin-vatlat629-seraphim": "Tr: Latin",
    "translat-aramaic-4q530-tree-vision": "Lac: Aramaic", "annot-greek-marchalianus-tei-msd": "A: Greek",
    "annot-latin-vatlat629-abbreviations": "A: Latin", "annot-aramaic-4q530-morphology": "A: Aramaic",
    "encode-greek-marchalianus-teiheader": "Enc: Greek",
}

PROVIDER_COLORS = {
    'Anthropic': '#7c3aed', 'Google': '#2563eb', 'OpenAI': '#059669', 'xAI': '#dc2626',
    'DeepSeek': '#0891b2', 'Meta': '#ea580c', 'Qwen': '#d97706', 'Mistral': '#4f46e5',
    'Z.ai / GLM': '#0ea5e9', 'MiniMax': '#9333ea', 'Other': '#64748b',
}


def provider_of(model: str) -> str:
    m = model.lower()
    for needle, prov in [('anthropic', 'Anthropic'), ('claude', 'Anthropic'), ('google', 'Google'),
                          ('gemini', 'Google'), ('gemma', 'Google'), ('openai', 'OpenAI'), ('gpt', 'OpenAI'),
                          ('x-ai', 'xAI'), ('grok', 'xAI'), ('deepseek', 'DeepSeek'), ('meta', 'Meta'),
                          ('llama', 'Meta'), ('qwen', 'Qwen'), ('mistral', 'Mistral'), ('z-ai', 'Z.ai / GLM'),
                          ('glm', 'Z.ai / GLM'), ('minimax', 'MiniMax')]:
        if needle in m:
            return prov
    return 'Other'


def pareto_mask(q: np.ndarray, r: np.ndarray) -> np.ndarray:
    n = len(q)
    dominated = np.zeros(n, dtype=bool)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if q[j] >= q[i] and r[j] <= r[i] and (q[j] > q[i] or r[j] < r[i]):
                dominated[i] = True
                break
    return ~dominated


def load_per_task_rows() -> pd.DataFrame:
    """One row per (model, effort, task): score_consensus, task cost, task latency."""
    sweep = json.loads(SWEEP_JSON.read_text())
    records = []
    for key, v in sweep.items():
        if "quality" not in v or v["quality"] is None:
            continue
        try:
            tdf = pd.read_csv(v["csv"]).set_index("benchmark")
        except FileNotFoundError:
            continue
        for tid in TASK_ORDER:
            if tid not in tdf.index:
                continue
            row = tdf.loc[tid]
            score = row.get("score_consensus")
            if pd.isna(score):
                continue
            cost = row.get("answer_cost_usd", 0.0) or 0.0
            for col in tdf.columns:
                if col.startswith("score_cost_usd::") and pd.notna(row.get(col)):
                    cost += row[col]
            latency = row.get("answer_latency_s", 0.0) or 0.0
            records.append({
                "Model": v["model"], "Effort": v["effort"], "Provider": provider_of(v["model"]),
                "task": tid, "task_label": TASK_LABEL[tid],
                "quality": score, "cost_usd": cost, "latency_s": latency,
            })
    return pd.DataFrame(records)


def plot_grid(df: pd.DataFrame, resource_col: str, xlabel: str, title: str, out_png: Path):
    fig, axes = plt.subplots(4, 4, figsize=(20, 18), dpi=170)
    axes = axes.flatten()
    for ax, tid in zip(axes, TASK_ORDER):
        label = TASK_LABEL[tid]
        sub = df[df["task"] == tid].copy()
        if sub.empty:
            ax.set_visible(False)
            continue
        sub = sub[sub[resource_col] > 0]  # log scale can't plot zero-cost rows
        if sub.empty:
            ax.set_visible(False)
            continue
        mask = pareto_mask(sub["quality"].to_numpy(), sub[resource_col].to_numpy())
        sub["on_front"] = mask
        for prov, psub in sub.groupby("Provider"):
            ax.scatter(psub[resource_col], psub["quality"], label=prov,
                       color=PROVIDER_COLORS.get(prov, '#64748b'), s=22, alpha=0.8, linewidths=0)
        front = sub[sub["on_front"]].sort_values(resource_col)
        ax.plot(front[resource_col], front["quality"], color='black', linewidth=1.0, linestyle='--', zorder=1)
        for r in front.itertuples():
            short = f"{r.Model.split('/')[-1]} ({r.Effort})"
            ax.annotate(short, (getattr(r, resource_col), r.quality), fontsize=5.5,
                        xytext=(3, 3), textcoords='offset points')
        ax.set_xscale('log')
        ax.set_title(label, fontsize=10, fontweight='bold')
        ax.set_ylim(-5, 105)
        ax.tick_params(labelsize=7)
    # hide unused axes (13 tasks in a 4x4 grid leaves 3 empty)
    for ax in axes[len(TASK_ORDER):]:
        ax.set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower right', bbox_to_anchor=(0.98, 0.06), fontsize=9)
    fig.supxlabel(xlabel, fontsize=11)
    fig.supylabel("Quality (score_consensus, 0-100)", fontsize=11)
    fig.suptitle(title, fontsize=14, fontweight='bold')
    plt.tight_layout(rect=(0, 0, 1, 0.97))
    plt.savefig(out_png)
    plt.close()


def main():
    df = load_per_task_rows()
    print(f"Loaded {len(df)} (model, effort, task) scored rows across {df['Model'].nunique()} models.")
    plot_grid(df, "cost_usd", "Task cost ($, log scale)",
              "Per-task Pareto frontiers: quality vs cost", OUT_DIR / "clean_chart_pareto_cost_by_task.png")
    plot_grid(df, "latency_s", "Task latency (s, log scale)",
              "Per-task Pareto frontiers: quality vs latency", OUT_DIR / "clean_chart_pareto_latency_by_task.png")
    print("Wrote resac2026/clean_chart_pareto_cost_by_task.png")
    print("Wrote resac2026/clean_chart_pareto_latency_by_task.png")


if __name__ == "__main__":
    main()
