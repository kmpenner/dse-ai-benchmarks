#!/usr/bin/env python3
"""Build 2-D bubble chart for editio-bench v2: Cost vs Latency (log scale) with circle size = Quality."""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Provider colour palette
PROVIDER_COLORS = {
    "Google": "#2563eb",     # Blue
    "OpenAI": "#10b981",     # Emerald green
    "Anthropic": "#d97706",  # Amber/Orange
}

DATA = [
    {
        "name": "Gemini 3.5 Flash-Lite",
        "effort": "none",
        "provider": "Google",
        "quality": 57.2,
        "ans_cost": 0.1209,
        "tot_cost": 0.6140,
        "latency": 142.8,
        "answered": "27/27",
    },
    {
        "name": "Gemma 4 31B",
        "effort": "none",
        "provider": "Google",
        "quality": 57.2,
        "ans_cost": 0.0584,
        "tot_cost": 0.4680,
        "latency": 126.6,
        "answered": "27/27",
    },
    {
        "name": "Gemma 4 31B",
        "effort": "high",
        "provider": "Google",
        "quality": 59.4,
        "ans_cost": 0.1954,
        "tot_cost": 0.4678,
        "latency": 2315.8,
        "answered": "20/27",
    },
    {
        "name": "Gemini 2.5 Flash",
        "effort": "none",
        "provider": "Google",
        "quality": 58.5,
        "ans_cost": 0.4379,
        "tot_cost": 0.8222,
        "latency": 829.6,
        "answered": "27/27",
    },
    {
        "name": "GPT-6 Luna",
        "effort": "none",
        "provider": "OpenAI",
        "quality": 63.2,
        "ans_cost": 0.0323,
        "tot_cost": 0.4086,
        "latency": 294.3,
        "answered": "27/27",
    },
    {
        "name": "Gemini 3.7 Flash",
        "effort": "low",
        "provider": "Google",
        "quality": 73.3,
        "ans_cost": 0.2265,
        "tot_cost": 0.7034,
        "latency": 382.9,
        "answered": "27/27",
    },
    {
        "name": "Gemini 3.8 Flash",
        "effort": "low",
        "provider": "Google",
        "quality": 73.3,
        "ans_cost": 0.2045,
        "tot_cost": 1.0599,
        "latency": 367.8,
        "answered": "27/27",
    },
    {
        "name": "GPT-6 Astra",
        "effort": "low",
        "provider": "OpenAI",
        "quality": 74.1,
        "ans_cost": 3.5776,
        "tot_cost": 3.8172,
        "latency": 854.8,
        "answered": "27/27",
    },
    {
        "name": "Claude Fable 5.1",
        "effort": "low",
        "provider": "Anthropic",
        "quality": 79.6,
        "ans_cost": 3.8852,
        "tot_cost": 4.0558,
        "latency": 872.1,
        "answered": "23/27",
    },
]

def make_plot(cost_key: str, title: str, xlabel: str, out_path: Path):
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    
    # Circle size scaling: area proportional to (quality / 100)^3.8
    # Min quality ~57, max ~80. Scale to clearly differentiate size.
    def get_size(q):
        return ((q / 100.0) ** 3.8) * 1600 + 40

    # Group by provider for legend
    providers = sorted(list(set(d["provider"] for d in DATA)))
    for prov in providers:
        sub = [d for d in DATA if d["provider"] == prov]
        x = [d[cost_key] for d in sub]
        y = [d["latency"] for d in sub]
        sizes = [get_size(d["quality"]) for d in sub]
        ax.scatter(x, y, s=sizes, label=prov,
                   color=PROVIDER_COLORS.get(prov, "#64748b"),
                   alpha=0.75, edgecolors="#1e293b", linewidths=1.2, zorder=3)

    # Offset annotations to avoid collision
    offsets = {
        "Gemini 3.5 Flash-Lite": (8, 6),
        "Gemma 4 31B (none)": (-14, -18),
        "Gemma 4 31B (high)": (-10, 10),
        "Gemini 2.5 Flash": (10, -10),
        "GPT-6 Luna": (10, -10),
        "Gemini 3.7 Flash": (-120, 10),
        "Gemini 3.8 Flash": (10, 10),
        "GPT-6 Astra": (-110, -14),
        "Claude Fable 5.1": (10, -8),
    }

    for d in DATA:
        key_label = d["name"] if "Gemma" not in d["name"] else f"{d['name']} ({d['effort']})"
        dx, dy = offsets.get(key_label, (8, 8))
        label_text = f"{d['name']} ({d['effort']})\nQ: {d['quality']:.1f}"
        if d["answered"] != "27/27":
            label_text += f" [{d['answered']}]"
        
        ax.annotate(
            label_text,
            (d[cost_key], d["latency"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold",
            color="#0f172a",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8, edgecolor="#cbd5e1", lw=0.6),
            zorder=4
        )

    # Sweet spot callout
    min_x = min(d[cost_key] for d in DATA)
    min_y = min(d["latency"] for d in DATA)
    ax.annotate(
        "Pareto Sweet Spot\n(Fastest & Lowest Cost)",
        xy=(min_x * 1.05, min_y * 1.05),
        xytext=(min_x * 1.05, min_y * 2.8),
        arrowprops=dict(arrowstyle="->", color="#16a34a", lw=1.8),
        fontsize=9,
        fontweight="bold",
        color="#15803d",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#f0fdf4", edgecolor="#86efac", lw=1),
        zorder=5
    )

    # Size legend references
    for q_ref in [55, 65, 75]:
        ax.scatter([], [], s=get_size(q_ref), c="#94a3b8", alpha=0.6,
                   edgecolors="#1e293b", linewidths=1.0, label=f"Quality Score {q_ref}")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(xlabel, fontsize=11, fontweight="bold", labelpad=8)
    ax.set_ylabel("Inference Latency (Seconds, log scale) — Faster ↓", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)

    ax.grid(True, which="both", linestyle="--", linewidth=0.6, alpha=0.5, color="#cbd5e1")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8.5, frameon=True, borderpad=0.8)
    
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Wrote {out_path}")

def main():
    root = Path(__file__).resolve().parent.parent
    results_dir = root / "editio-bench" / "results"
    
    # 1. Total Benchmark Run Cost (including judge tokens)
    make_plot(
        "tot_cost",
        "editio-bench v2 (Codex Marchalianus p. 175): Latency vs. Total Benchmark Cost\nBubble Size = Judge Consensus Quality Score",
        "Total Benchmark Cost (USD, log scale) — Cheaper ←",
        results_dir / "v2_chart_cost_vs_latency_bubble.png"
    )
    
    # 2. Target Model Answer Generation Cost only
    make_plot(
        "ans_cost",
        "editio-bench v2 (Codex Marchalianus p. 175): Latency vs. Model Answer Cost\nBubble Size = Judge Consensus Quality Score",
        "Model Generation Cost (USD, log scale) — Cheaper ←",
        results_dir / "v2_chart_answercost_vs_latency_bubble.png"
    )

if __name__ == "__main__":
    main()
