"""Two charts for the project blog post that the clean-suite report doesn't draw.

- blog_chart_cer_by_manuscript.png: visual-transcription CER of every gated
  config, by manuscript (the damage gradient; paper Table 1).
- blog_chart_reasoning_effort.png: quality at each reasoning-effort setting for
  the three leading models (paper Table 5).

Reads resac2026/clean_suite_master.csv and clean_suite_visual_cer.csv (rebuild
those first with scripts/build_clean_suite_report.py and
scripts/score_visual_cer.py). Only configs with included=True are drawn.

Usage: python3 scripts/build_blog_charts.py
"""
import csv
import random
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resac2026"
INK, MUTED, RED, GRID = "#1B1F2A", "#5E6470", "#9E2B25", "#E4E4E0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def load():
    master = list(csv.DictReader(open(OUT / "clean_suite_master.csv", encoding="utf-8")))
    included = {r["config"] for r in master if r["included"] == "True"}
    cer = [r for r in csv.DictReader(open(OUT / "clean_suite_visual_cer.csv", encoding="utf-8"))
           if r["config"] in included and r["cer"] != ""]
    return master, included, cer


def cer_by_manuscript(cer):
    labels = [("Latin", "Latin · Vat.lat.629\nCaroline minuscule"),
              ("Greek", "Greek · Vat. gr. 2125\nuncial, scriptio continua"),
              ("Aramaic", "Aramaic · 4Q530\ncarbon ink on damaged leather")]
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    rng = random.Random(0)
    for i, (script, _) in enumerate(labels):
        vals = [float(r["cer"]) for r in cer if r["script"] == script]
        shown = [min(v, 1.0) for v in vals]
        ys = [i + rng.uniform(-0.18, 0.18) for _ in shown]
        ax.scatter(shown, ys, s=26, color=MUTED, alpha=0.55, edgecolor="none", zorder=2)
        med = statistics.median(vals)
        ax.plot([med, med], [i - 0.3, i + 0.3], color=RED, lw=3, zorder=3)
        ax.text(med, i - 0.36, f"median {med:.2f}", color=RED, ha="center", va="bottom",
                fontsize=11, fontweight="bold")
        ax.text(1.02, i, f"n = {len(vals)}\n≤ 0.05: {sum(v <= 0.05 for v in vals)}",
                va="center", fontsize=10, color=MUTED, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(3), [l for _, l in labels])
    ax.set_ylim(2.55, -0.55)
    ax.set_xlim(-0.02, 1.02)
    ax.set_xlabel("Character error rate on four cropped lines (values above 1.0 drawn at 1.0)")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("The draft is only as good as the page", loc="left", fontsize=15,
                 fontweight="bold", color=INK, pad=14)
    fig.tight_layout()
    fig.savefig(OUT / "blog_chart_cer_by_manuscript.png")
    plt.close(fig)


def reasoning_effort(master):
    models = [("anthropic/claude-fable-5.1", "Claude Fable 5.1"),
              ("openai/gpt-6-astra", "GPT-6 Astra"),
              ("google/gemini-3.7-flash", "Gemini 3.7 Flash")]
    efforts = [("none", "#8C929C"), ("low", "#C9A39F"), ("high", RED)]
    q = {(r["Model"], r["Effort"]): float(r["quality"]) for r in master if r["included"] == "True"}
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    w = 0.25
    for j, (eff, col) in enumerate(efforts):
        for i, (m, _) in enumerate(models):
            if (m, eff) not in q:
                continue
            x = i + (j - 1) * w
            ax.bar(x, q[(m, eff)], w * 0.92, color=col, label=eff if i == 0 or (m, eff) == ("google/gemini-3.7-flash", "low") else None)
            ax.text(x, q[(m, eff)] + 0.4, f"{q[(m, eff)]:.1f}", ha="center", fontsize=10, color=INK)
    ax.set_xticks(range(3), [n for _, n in models])
    ax.set_ylim(0, 100)
    ax.set_ylabel("Quality (mean of 13 tasks, 0–100)")
    handles, lbls = ax.get_legend_handles_labels()
    seen = dict(zip(lbls, handles))
    ax.legend([seen[e] for e, _ in efforts if e in seen], [f"reasoning {e}" for e, _ in efforts if e in seen],
              frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("For the leading models, more reasoning scored lower", loc="left", fontsize=15,
                 fontweight="bold", color=INK, pad=34)
    fig.text(0.01, 0.01, "Missing bars: the low setting of Fable 5.1 and GPT-6 Astra replayed the none run and is excluded.",
             fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "blog_chart_reasoning_effort.png")
    plt.close(fig)


if __name__ == "__main__":
    master, _, cer = load()
    cer_by_manuscript(cer)
    reasoning_effort(master)
    print("Wrote resac2026/blog_chart_cer_by_manuscript.png, blog_chart_reasoning_effort.png")
