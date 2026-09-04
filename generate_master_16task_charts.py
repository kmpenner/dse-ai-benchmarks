"""
Generate publication-quality charts and dashboards for the 16-Task Multimodal Master Suite:
- 3 Visual Primary-Source Transcription tasks (Phase 1a)
- 3 Diplomatic/Normalized Textual Transcription tasks (Phase 1b)
- 3 Multi-Witness Collation tasks (Phase 2)
- 3 Translation & Lacuna Handling tasks (Phase 3)
- 4 Linguistic Annotation & TEI Encoding tasks (Phase 4)
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec

provider_colors = {
    'Anthropic': '#7c3aed',     # Purple
    'Google': '#2563eb',        # Blue
    'OpenAI': '#059669',        # Emerald Green
    'xAI': '#dc2626',           # Red
    'DeepSeek': '#0891b2',      # Cyan
    'Meta': '#ea580c',          # Orange
    'Qwen': '#d97706',          # Amber
    'Mistral': '#4f46e5',       # Indigo
    'Z.ai / GLM': '#0ea5e9',    # Sky Blue
    'MiniMax': '#9333ea',       # Violet
    'Other Open-Weights': '#64748b'
}

def assign_provider(model_name: str) -> str:
    m = model_name.lower()
    if 'anthropic' in m or 'claude' in m:
        return 'Anthropic'
    elif 'google' in m or 'gemini' in m or 'gemma' in m:
        return 'Google'
    elif 'openai' in m or 'gpt' in m:
        return 'OpenAI'
    elif 'x-ai' in m or 'grok' in m:
        return 'xAI'
    elif 'deepseek' in m:
        return 'DeepSeek'
    elif 'meta' in m or 'llama' in m:
        return 'Meta'
    elif 'qwen' in m:
        return 'Qwen'
    elif 'mistral' in m:
        return 'Mistral'
    elif 'z-ai' in m or 'glm' in m:
        return 'Z.ai / GLM'
    elif 'minimax' in m:
        return 'MiniMax'
    else:
        return 'Other Open-Weights'

def clean_model_label(model: str) -> str:
    m = model.split('/')[-1]
    m = m.replace('-preview', '').replace('-thinking', ' (th)')
    return m

def load_data():
    df = pd.read_csv("resac2026/dss_benchmark_35models_16tasks.csv")
    df['Provider'] = df['Model'].apply(assign_provider)
    df['Color'] = df['Provider'].map(lambda p: provider_colors.get(p, '#64748b'))
    df['Label'] = df['Model'].apply(clean_model_label)
    return df

def plot_leaderboard(df: pd.DataFrame, out_png: str):
    df_sorted = df.sort_values("End-to-End Consensus (16 Tasks)", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(df_sorted))
    
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(20, 17), dpi=300, sharey=True,
        gridspec_kw={"width_ratios": [5.2, 2.2, 2.4], "wspace": 0.08}
    )
    
    # 1. Quality Score
    bars1 = ax1.barh(
        y_pos, df_sorted["End-to-End Consensus (16 Tasks)"],
        color=df_sorted["Color"], height=0.72,
        edgecolor="white", linewidth=0.8, alpha=0.9, zorder=3
    )
    for idx, (bar, score) in enumerate(zip(bars1, df_sorted["End-to-End Consensus (16 Tasks)"])):
        ax1.text(
            bar.get_width() + 1.0, bar.get_y() + bar.get_height() / 2,
            f"{score:.1f}", va="center", ha="left", fontsize=9,
            fontweight="bold" if score >= 70 else "normal", color="#1e293b"
        )
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(df_sorted["Label"], fontsize=9.5)
    ax1.set_xlim(0, 105)
    ax1.set_xlabel("End-to-End Consensus Score (16 Tasks, 0–100)", fontsize=11, fontweight="bold", labelpad=8)
    ax1.set_title("A. Solution Quality (16-Task Multimodal Workflow)", fontsize=12, fontweight="bold", pad=10)
    ax1.axvline(70, color="#2563eb", linestyle="--", alpha=0.6, linewidth=1.2, label="Frontier (70+)")
    ax1.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    # 2. Latency
    bars2 = ax2.barh(
        y_pos, df_sorted["Avg Latency / Task (s)"],
        color="#f59e0b", height=0.72, alpha=0.85, zorder=3
    )
    for bar in bars2:
        val = bar.get_width()
        ax2.text(
            val + 0.8, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}s", va="center", ha="left", fontsize=8.5, color="#78350f"
        )
    ax2.set_xlim(0, max(df_sorted["Avg Latency / Task (s)"]) * 1.25)
    ax2.set_xlabel("Avg Latency / Task (s)", fontsize=11, fontweight="bold", labelpad=8)
    ax2.set_title("B. Inference Speed", fontsize=12, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    # 3. Cost
    bars3 = ax3.barh(
        y_pos, df_sorted["Avg Cost / Task ($)"],
        color="#8b5cf6", height=0.72, alpha=0.85, zorder=3
    )
    for bar in bars3:
        val = bar.get_width()
        ax3.text(
            val + 0.0003, bar.get_y() + bar.get_height() / 2,
            f"${val:.4f}", va="center", ha="left", fontsize=8.5, color="#4c1d95"
        )
    ax3.set_xlim(0, max(df_sorted["Avg Cost / Task ($)"]) * 1.28)
    ax3.set_xlabel("Avg Cost / Task ($ USD)", fontsize=11, fontweight="bold", labelpad=8)
    ax3.set_title("C. Operational Economics", fontsize=12, fontweight="bold", pad=10)
    ax3.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    # Provider legend
    handles = [plt.Rectangle((0,0),1,1, color=provider_colors[p]) for p in provider_colors if any(df['Provider'] == p)]
    labels = [p for p in provider_colors if any(df['Provider'] == p)]
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(0.5, 0.01),
               ncol=6, frameon=True, fontsize=10, title="Model Families / Providers", title_fontsize=11)
    
    fig.suptitle(
        "Penner SSHRC IDG Benchmark: End-to-End Scholarly Edition Workflow (43 Model Configurations × 16 Tasks)\n"
        "Phase 1a: Visual HTR (Photos) | Phase 1b: Transcription | Phase 2: Collation | Phase 3: Translation | Phase 4: TEI XML",
        fontsize=14, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0.05, 1, 0.96])
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

def plot_heatmap(df: pd.DataFrame, out_png: str):
    df_sorted = df.sort_values("End-to-End Consensus (16 Tasks)", ascending=False).reset_index(drop=True)
    
    task_cols = [
        'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    
    fig = plt.figure(figsize=(24, 15), dpi=300)
    gs = GridSpec(1, 4, width_ratios=[16, 1.5, 1.5, 2.0], wspace=0.04)
    
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    ax3 = fig.add_subplot(gs[2], sharey=ax1)
    ax4 = fig.add_subplot(gs[3], sharey=ax1)
    
    # 1. 16 Philological & Paleographical Tasks
    sns.heatmap(
        df_sorted.set_index("Label")[task_cols],
        annot=True, fmt=".0f", cmap="YlGnBu", vmin=0, vmax=100,
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax1, annot_kws={"size": 7.5}
    )
    ax1.set_title("16 Scholarly Tasks (Phase 1a: Visual HTR -> Phase 1b: Transcription -> Collation -> Translation -> TEI)",
                  fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("Individual Benchmark Tasks", fontsize=11, fontweight="bold", labelpad=10)
    ax1.set_ylabel("Model (Ranked Top to Bottom)", fontsize=11, fontweight="bold", labelpad=10)
    plt.setp(ax1.get_xticklabels(), rotation=45, ha="right", fontsize=8.5)
    plt.setp(ax1.get_yticklabels(), fontsize=9.0)
    
    # 2. Avg Consensus Score
    sns.heatmap(
        df_sorted.set_index("Label")[["End-to-End Consensus (16 Tasks)"]],
        annot=True, fmt=".1f", cmap="Blues", vmin=20, vmax=100,
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax2, annot_kws={"size": 8.5, "weight": "bold"}
    )
    ax2.set_title("End-to-End", fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("16-Task Avg", fontsize=10, fontweight="bold", labelpad=10)
    ax2.tick_params(left=False, labelleft=False)
    plt.setp(ax2.get_xticklabels(), rotation=0, ha="center", fontsize=9)
    
    # 3. Latency
    sns.heatmap(
        df_sorted.set_index("Label")[["Avg Latency / Task (s)"]],
        annot=True, fmt=".1f", cmap="YlOrBr", vmin=0, vmax=100,
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax3, annot_kws={"size": 8.0}
    )
    ax3.set_title("Speed", fontsize=11, fontweight="bold", pad=10)
    ax3.set_xlabel("Time (s)", fontsize=10, fontweight="bold", labelpad=10)
    ax3.tick_params(left=False, labelleft=False)
    plt.setp(ax3.get_xticklabels(), rotation=0, ha="center", fontsize=9)
    
    # 4. Cost
    cost_data = df_sorted.set_index("Label")[["Avg Cost / Task ($)"]]
    cost_labels = np.array([[f"${c:.4f}"] for c in cost_data["Avg Cost / Task ($)"]])
    sns.heatmap(
        np.log10(np.maximum(cost_data, 0.0001)),
        annot=cost_labels, fmt="", cmap="Purples",
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax4, annot_kws={"size": 7.5}
    )
    ax4.set_title("Economics", fontsize=11, fontweight="bold", pad=10)
    ax4.set_xlabel("Cost / Task", fontsize=10, fontweight="bold", labelpad=10)
    ax4.tick_params(left=False, labelleft=False)
    plt.setp(ax4.get_xticklabels(), rotation=0, ha="center", fontsize=9)
    
    fig.suptitle(
        "Multimodal Scholarly Edition Performance Matrix: 43 LLM/VLM Configurations across 16 Workflow Tasks\n"
        "Includes Visual Primary-Source Paleography (Greek Marchalianus, Latin Isidore, Aramaic 4Q530)",
        fontsize=13, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

def plot_pareto(df: pd.DataFrame, out_png: str):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=300)
    
    # 1. Quality vs Speed
    for p, c in provider_colors.items():
        sub = df[df["Provider"] == p]
        if not sub.empty:
            ax1.scatter(sub["Avg Latency / Task (s)"], sub["End-to-End Consensus (16 Tasks)"],
                        color=c, label=p, s=120, alpha=0.85, edgecolors='white', linewidth=1)
            
    for _, row in df.iterrows():
        if row["End-to-End Consensus (16 Tasks)"] >= 69.5 or row["Avg Latency / Task (s)"] < 10 or 'sol' in row['Label'].lower():
            ax1.annotate(row["Label"], (row["Avg Latency / Task (s)"], row["End-to-End Consensus (16 Tasks)"]),
                         xytext=(4, 4), textcoords='offset points', fontsize=8, alpha=0.85)
            
    import matplotlib.ticker as ticker
    ax1.set_xscale("log")
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f"{int(y) if y >= 1 else y:g}s"))
    ax1.set_xlabel("Avg Latency per Task (seconds, log scale) — Lower is Faster", fontweight="bold")
    ax1.set_ylabel("End-to-End Consensus Score (0–100)", fontweight="bold")
    ax1.set_title("A. Efficiency Frontier: Quality vs. Latency (Log Scale)", fontweight="bold", pad=10)
    ax1.grid(True, which="both", linestyle="--", alpha=0.5)
    
    # 2. Quality vs Cost
    for p, c in provider_colors.items():
        sub = df[df["Provider"] == p]
        if not sub.empty:
            ax2.scatter(sub["Avg Cost / Task ($)"], sub["End-to-End Consensus (16 Tasks)"],
                        color=c, label=p, s=120, alpha=0.85, edgecolors='white', linewidth=1)
            
    for _, row in df.iterrows():
        if row["End-to-End Consensus (16 Tasks)"] >= 69.5 or row["Avg Cost / Task ($)"] < 0.001 or 'sol' in row['Label'].lower():
            ax2.annotate(row["Label"], (row["Avg Cost / Task ($)"], row["End-to-End Consensus (16 Tasks)"]),
                         xytext=(4, 4), textcoords='offset points', fontsize=8, alpha=0.85)
            
    ax2.set_xlabel("Avg Cost per Task ($ USD, log scale)", fontweight="bold")
    ax2.set_xscale("log")
    ax2.set_ylabel("End-to-End Consensus Score (0–100)", fontweight="bold")
    ax2.set_title("B. Economic Frontier: Quality vs. Operating Cost", fontweight="bold", pad=10)
    ax2.grid(True, linestyle="--", alpha=0.5)
    ax2.legend(loc='lower right', fontsize=8.5)
    
    fig.suptitle("Pareto Frontiers: End-to-End Scholarly Editing Capability vs. Operational Constraints",
                 fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

if __name__ == "__main__":
    df = load_data()
    plot_leaderboard(df, "resac2026/chart_overall_leaderboard.png")
    plot_leaderboard(df, "resac2026/chart_overall_leaderboard_16tasks.png")
    plot_heatmap(df, "resac2026/chart_heatmap_31models_13tasks.png")
    plot_heatmap(df, "resac2026/chart_heatmap_35models_16tasks.png")
    plot_pareto(df, "resac2026/chart_pareto_frontier.png")
