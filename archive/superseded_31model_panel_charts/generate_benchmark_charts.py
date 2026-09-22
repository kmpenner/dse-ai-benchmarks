"""
Generate comprehensive 2D static publication charts, heatmaps, leaderboards,
and 3D interactive Plotly charts for the Digital Scholarly Editing Benchmark.
"""
import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Set aesthetic styling
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica', 'sans-serif']
plt.rcParams['font.size'] = 11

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
    'Other Open-Weights': '#64748b' # Slate
}

def clean_model_label(model: str) -> str:
    m = model.split('/')[-1]
    m = m.replace('-preview', '').replace('-thinking', ' (th)')
    return m

def load_data():
    csv_path = "resac2026/dss_benchmark_31models_13tasks.csv"
    df = pd.read_csv(csv_path)
    df['Provider'] = df['Model'].apply(assign_provider)
    df['Color'] = df['Provider'].map(lambda p: provider_colors.get(p, '#64748b'))
    df['Label'] = df['Model'].apply(clean_model_label)
    return df

# -----------------------------------------------------------------------------
# 1. Overall Leaderboard Bar Chart (Quality, Speed, Cost)
# -----------------------------------------------------------------------------
def plot_leaderboard(df: pd.DataFrame, out_png: str):
    df_sorted = df.sort_values("Consensus Avg Score", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(df_sorted))
    
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(18, 14), dpi=300, sharey=True,
        gridspec_kw={"width_ratios": [5.2, 2.2, 2.4], "wspace": 0.08}
    )
    
    # 1. Quality Score
    bars1 = ax1.barh(
        y_pos, df_sorted["Consensus Avg Score"],
        color=df_sorted["Color"], height=0.72,
        edgecolor="white", linewidth=0.8, alpha=0.9, zorder=3
    )
    for idx, (bar, score) in enumerate(zip(bars1, df_sorted["Consensus Avg Score"])):
        ax1.text(
            bar.get_width() + 1.0, bar.get_y() + bar.get_height() / 2,
            f"{score:.1f}", va="center", ha="left", fontsize=9,
            fontweight="bold" if score >= 80 else "normal", color="#1e293b"
        )
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(df_sorted["Label"], fontsize=9.5)
    ax1.set_xlim(0, 105)
    ax1.set_xlabel("Consensus Score (0–100 Scale)", fontsize=11, fontweight="bold", labelpad=8)
    ax1.set_title("A. Solution Quality (Consensus)", fontsize=12, fontweight="bold", pad=10)
    ax1.axvline(80, color="#2563eb", linestyle="--", alpha=0.6, linewidth=1.2, label="Frontier (80+)")
    ax1.axvline(70, color="#059669", linestyle=":", alpha=0.6, linewidth=1.2, label="High Capability (70+)")
    ax1.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    # Legend for Providers
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=color, label=provider)
        for provider, color in provider_colors.items()
        if provider in df_sorted["Provider"].values
    ]
    ax1.legend(handles=handles, title="Model Provider", loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.5)
    
    # 2. Latency / Task
    valid_lat = df_sorted["Avg Latency / Task (s)"].fillna(0)
    bars2 = ax2.barh(y_pos, valid_lat, color="#0284c7", height=0.72, alpha=0.85, zorder=3)
    for idx, (bar, lat) in enumerate(zip(bars2, df_sorted["Avg Latency / Task (s)"])):
        if pd.isna(lat) or lat <= 0:
            ax2.text(
                0.5, bar.get_y() + bar.get_height() / 2,
                "N/A (Failed)", va="center", ha="left", fontsize=8.0, color="#94a3b8", fontstyle="italic"
            )
        else:
            ax2.text(
                bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                f"{lat:.1f}s", va="center", ha="left", fontsize=8.5, color="#0369a1"
            )
    max_lat = valid_lat.max() if valid_lat.max() > 0 else 100
    ax2.set_xlim(0, max_lat * 1.25)
    ax2.set_xlabel("Latency / Task (seconds)", fontsize=11, fontweight="bold", labelpad=8)
    ax2.set_title("B. Speed (Avg Latency)", fontsize=12, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    # 3. Cost / Task
    bars3 = ax3.barh(y_pos, df_sorted["Avg Cost / Task ($)"], color="#059669", height=0.72, alpha=0.85, zorder=3)
    for idx, (bar, cst) in enumerate(zip(bars3, df_sorted["Avg Cost / Task ($)"])):
        ax3.text(
            bar.get_width() + 0.001, bar.get_y() + bar.get_height() / 2,
            f"${cst:.4f}", va="center", ha="left", fontsize=8.2, color="#047857"
        )
    ax3.set_xlim(0, max(df_sorted["Avg Cost / Task ($)"]) * 1.35)
    ax3.set_xlabel("Cost / Task (USD)", fontsize=11, fontweight="bold", labelpad=8)
    ax3.set_title("C. Economics (Cost / Task)", fontsize=12, fontweight="bold", pad=10)
    ax3.grid(True, axis="x", linestyle="--", alpha=0.5, zorder=1)
    
    fig.suptitle(
        f"Master Benchmark Leaderboard: Quality, Latency, and Cost Across {len(df)} Models",
        fontsize=14, fontweight="bold", y=0.98
    )
    plt.subplots_adjust(top=0.93, bottom=0.06, left=0.12, right=0.97)
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

# -----------------------------------------------------------------------------
# 2. Comprehensive Heatmap (13 Tasks + Quality, Latency & Cost)
# -----------------------------------------------------------------------------
def plot_heatmap(df: pd.DataFrame, out_png: str):
    from matplotlib.gridspec import GridSpec
    df_sorted = df.sort_values("Consensus Avg Score", ascending=False).reset_index(drop=True)
    
    task_cols = [
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    available_cols = [c for c in task_cols if c in df_sorted.columns]
    
    fig = plt.figure(figsize=(22, 14), dpi=300)
    gs = GridSpec(1, 4, width_ratios=[13, 1.4, 1.6, 2.1], wspace=0.04)
    
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)
    ax3 = fig.add_subplot(gs[2], sharey=ax1)
    ax4 = fig.add_subplot(gs[3], sharey=ax1)
    
    # 1. 13 Philological Tasks
    sns.heatmap(
        df_sorted.set_index("Label")[available_cols],
        annot=True, fmt=".0f", cmap="YlGnBu", vmin=0, vmax=100,
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax1, annot_kws={"size": 8.0}
    )
    ax1.set_title("Philological Tasks (Grouped by Phase)", fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("Individual Tasks", fontsize=11, fontweight="bold", labelpad=10)
    ax1.set_ylabel("Model (Ranked Top to Bottom)", fontsize=11, fontweight="bold", labelpad=10)
    plt.setp(ax1.get_xticklabels(), rotation=45, ha="right", fontsize=9)
    plt.setp(ax1.get_yticklabels(), fontsize=9.5)
    
    # 2. Avg Consensus Score
    sns.heatmap(
        df_sorted.set_index("Label")[["Consensus Avg Score"]],
        annot=True, fmt=".1f", cmap="Blues", vmin=20, vmax=100,
        cbar=False, linewidths=0.5, linecolor="#cbd5e1",
        ax=ax2, annot_kws={"size": 8.5, "weight": "bold"}
    )
    ax2.set_title("Quality", fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("Avg Score", fontsize=10, fontweight="bold", labelpad=10)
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
        ax=ax4, annot_kws={"size": 7.8}
    )
    ax4.set_title("Economics", fontsize=11, fontweight="bold", pad=10)
    ax4.set_xlabel("Cost / Task", fontsize=10, fontweight="bold", labelpad=10)
    ax4.tick_params(left=False, labelleft=False)
    plt.setp(ax4.get_xticklabels(), rotation=0, ha="center", fontsize=9)
    
    fig.suptitle(
        f"Comprehensive Benchmark Heatmap: 13 Philological Tasks, Quality, Latency & Cost ({len(df)} Models)",
        fontsize=14, fontweight="bold", y=0.98
    )
    plt.subplots_adjust(top=0.93, bottom=0.10, left=0.14, right=0.97)
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

# -----------------------------------------------------------------------------
# 3. Quality vs. Time (Latency)
# -----------------------------------------------------------------------------
def plot_quality_vs_time(df: pd.DataFrame, out_png: str):
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)
    
    # Filter out models with invalid/missing latency or failed runs (e.g. rate-limited 429 aborts)
    df_valid = df.dropna(subset=['Avg Latency / Task (s)']).copy()
    df_valid = df_valid[df_valid['Avg Latency / Task (s)'] > 0]
    
    for provider, group in df_valid.groupby('Provider'):
        ax.scatter(
            group['Avg Latency / Task (s)'],
            group['Consensus Avg Score'],
            c=group['Color'],
            label=provider,
            s=120,
            alpha=0.85,
            edgecolors='white',
            linewidths=1.5,
            zorder=4
        )
    
    key_models = [
        'anthropic/claude-opus-4.7', 'google/gemini-3.7-flash', 'openai/gpt-5.6-terra',
        'x-ai/grok-4.5', 'anthropic/claude-sonnet-4.5', 'deepseek/deepseek-v4-flash',
        'google/gemini-2.5-flash', 'openai/gpt-5.6-luna', 'deepseek/deepseek-r1',
        'openai/gpt-4o', 'z-ai/glm-5.3-flash', 'anthropic/claude-fable-5.1'
    ]
    
    for _, row in df_valid.iterrows():
        if row['Model'] in key_models or row['Consensus Avg Score'] > 79:
            offset_x = 3
            offset_y = 0.5
            if 'r1' in row['Label']:
                offset_x = -35
                offset_y = -2.0
            elif 'flash' in row['Label'] and '3.7' in row['Label']:
                offset_x = 2
                offset_y = 1.0
            elif '4.7' in row['Label']:
                offset_x = -10
                offset_y = 1.2
            elif 'terra' in row['Label']:
                offset_x = 3
                offset_y = -1.5
            ax.annotate(
                row['Label'],
                (row['Avg Latency / Task (s)'], row['Consensus Avg Score']),
                xytext=(row['Avg Latency / Task (s)'] + offset_x, row['Consensus Avg Score'] + offset_y),
                fontsize=8.5,
                fontweight='bold' if row['Consensus Avg Score'] > 78 or 'flash' in row['Label'] else 'normal',
                color='#1e293b',
                alpha=0.9,
                zorder=5
            )
            
    ax.annotate(
        "Pareto Efficiency Leader\n(Gemini 3.7 Flash: 2.8s, 78.7 pts)",
        xy=(2.8, 78.7), xytext=(15, 87),
        arrowprops=dict(facecolor='#2563eb', shrink=0.08, width=1.5, headwidth=6),
        fontsize=9.5, fontweight='bold', color='#1e40af',
        bbox=dict(boxstyle="round,pad=0.3", fc="#eff6ff", ec="#bfdbfe", lw=1)
    )

    ax.set_title(f"Quality vs. Execution Latency across {len(df)} LLMs\nDigital Scholarly Editing Benchmark (13 Tasks, 0–100 Scale)", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Average Latency per Task (Seconds) — Lower is Faster", fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylabel("Consensus Score (0–100) — Higher is Better", fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylim(20, 95)
    ax.set_xlim(-5, 225)
    ax.grid(True, linestyle='--', alpha=0.5, zorder=1)
    ax.legend(title="Model Provider", frameon=True, facecolor='white', framealpha=0.9, loc='lower right', fontsize=9.5)
    
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

# -----------------------------------------------------------------------------
# 4. Quality vs. Cost
# -----------------------------------------------------------------------------
def plot_quality_vs_cost(df: pd.DataFrame, out_png: str):
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)
    
    for provider, group in df.groupby('Provider'):
        ax.scatter(
            group['Avg Cost / Task ($)'],
            group['Consensus Avg Score'],
            c=group['Color'],
            label=provider,
            s=120,
            alpha=0.85,
            edgecolors='white',
            linewidths=1.5,
            zorder=4
        )
    
    key_models = [
        'anthropic/claude-opus-4.7', 'google/gemini-3.7-flash', 'openai/gpt-5.6-terra',
        'x-ai/grok-4.5', 'anthropic/claude-sonnet-4.5', 'deepseek/deepseek-v4-flash',
        'google/gemini-2.5-flash', 'openai/gpt-5.6-luna', 'openai/gpt-5',
        'anthropic/claude-opus-5', 'deepseek/deepseek-v3.2', 'z-ai/glm-5.3-flash',
        'anthropic/claude-fable-5.1'
    ]
    
    for _, row in df.iterrows():
        if row['Model'] in key_models or row['Consensus Avg Score'] > 79 or row['Avg Cost / Task ($)'] < 0.0002:
            offset_y = 0.6
            if '3.7-flash' in row['Label']:
                offset_y = 1.2
            elif 'opus-5' in row['Label']:
                offset_y = -2.0
            elif 'terra' in row['Label']:
                offset_y = -1.5
            ax.annotate(
                row['Label'],
                (row['Avg Cost / Task ($)'], row['Consensus Avg Score']),
                xytext=(row['Avg Cost / Task ($)'] * 1.12, row['Consensus Avg Score'] + offset_y),
                fontsize=8.5,
                fontweight='bold' if row['Consensus Avg Score'] > 78 or 'v4-flash' in row['Label'] else 'normal',
                color='#1e293b',
                alpha=0.9,
                zorder=5
            )

    ax.set_xscale('log')
    ax.xaxis.set_major_formatter(ticker.FormatStrFormatter('$%.4f'))
    
    ax.annotate(
        "Ultra-Low-Cost Frontier\n(DeepSeek v4 Flash: $0.0001/task, 70.2 pts\nGemini 3.7 Flash: $0.0054/task, 78.7 pts)",
        xy=(0.0054, 78.7), xytext=(0.00003, 86.5),
        arrowprops=dict(facecolor='#059669', shrink=0.08, width=1.5, headwidth=6),
        fontsize=9.5, fontweight='bold', color='#065f46',
        bbox=dict(boxstyle="round,pad=0.3", fc="#ecfdf5", ec="#a7f3d0", lw=1)
    )

    ax.set_title(f"Quality vs. Financial Cost across {len(df)} LLMs\nDigital Scholarly Editing Benchmark (Log Scale Cost / Task)", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Average Cost per Task (USD, Log Scale) — Lower is Cheaper", fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylabel("Consensus Score (0–100) — Higher is Better", fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylim(20, 95)
    ax.set_xlim(0.00001, 0.20)
    ax.grid(True, which='both', linestyle='--', alpha=0.5, zorder=1)
    ax.legend(title="Model Provider", frameon=True, facecolor='white', framealpha=0.9, loc='lower right', fontsize=9.5)
    
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

# -----------------------------------------------------------------------------
# 5. Workflow Phases Comparison (Grouped Bar Chart)
# -----------------------------------------------------------------------------
def plot_workflow_phases(df: pd.DataFrame, out_png: str):
    top_models = [
        'anthropic/claude-opus-4.7', 'google/gemini-3.7-flash', 'openai/gpt-5.6-terra',
        'x-ai/grok-4.5', 'qwen/qwen3.8-max', 'z-ai/glm-5.3-flash', 'deepseek/deepseek-v4-flash'
    ]
    sub = df[df['Model'].isin(top_models)].copy()
    if sub.empty:
        sub = df.head(7).copy()
        
    sub['Transcription'] = sub[['T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)']].mean(axis=1)
    sub['Collation'] = sub[['C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels']].mean(axis=1)
    sub['Translation'] = sub[['Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)']].mean(axis=1)
    sub['Lacunae'] = sub['Lac: Aramaic Vision']
    sub['Annotation'] = sub[['A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems']].mean(axis=1)
    sub['Encoding'] = sub['Enc: Greek <teiHeader>']
    
    phases = ['Transcription', 'Collation', 'Translation', 'Lacunae', 'Annotation', 'Encoding']
    
    fig, ax = plt.subplots(figsize=(14, 7), dpi=300)
    bar_width = 0.11
    x = np.arange(len(phases))
    
    for i, (_, row) in enumerate(sub.iterrows()):
        values = [row[p] for p in phases]
        ax.bar(
            x + i * bar_width,
            values,
            width=bar_width,
            label=row['Label'],
            color=row['Color'],
            alpha=0.88,
            edgecolor="white",
            linewidth=0.8
        )
        
    ax.set_xticks(x + bar_width * (len(sub) - 1) / 2)
    ax.set_xticklabels(phases, fontsize=11, fontweight='bold')
    ax.set_ylabel("Consensus Score (0–100)", fontsize=11, fontweight='bold')
    ax.set_title("Workflow Phase Breakdown across Leading Frontier Models", fontsize=14, fontweight='bold', pad=15)
    ax.set_ylim(0, 105)
    ax.grid(True, axis='y', linestyle='--', alpha=0.5)
    ax.legend(title="Model", bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True, facecolor='white')
    
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

# -----------------------------------------------------------------------------
# 6. Interactive 3D Plotly Visualizer
# -----------------------------------------------------------------------------
def build_interactive_plotly(df: pd.DataFrame, out_3d_html: str, out_embed_snippet: str):
    fig3d = go.Figure()
    
    # Exclude models that did not complete or have invalid latency
    df_valid = df.dropna(subset=['Avg Latency / Task (s)', 'Avg Cost / Task ($)']).copy()
    df_valid = df_valid[(df_valid['Avg Latency / Task (s)'] > 0) & (df_valid['Avg Cost / Task ($)'] >= 0)]
    
    for provider in df_valid['Provider'].unique():
        sub = df_valid[df_valid['Provider'] == provider]
        custom_data = np.stack((
            sub['Model'],
            sub['Consensus Avg Score'],
            sub['Avg Latency / Task (s)'],
            sub['Avg Cost / Task ($)'],
            sub['Total Latency (s)'],
            sub['Total Cost ($)']
        ), axis=-1)
        
        fig3d.add_trace(go.Scatter3d(
            x=sub['Avg Latency / Task (s)'],
            y=sub['Avg Cost / Task ($)'],
            z=sub['Consensus Avg Score'],
            mode='markers+text',
            name=provider,
            text=sub['Label'],
            textposition='top center',
            textfont=dict(size=9, color="#1e293b"),
            marker=dict(
                size=7,
                color=provider_colors.get(provider, '#64748b'),
                opacity=0.88,
                line=dict(width=1, color='white')
            ),
            customdata=custom_data,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br><br>"
                "🏆 <b>Quality Score:</b> %{customdata[1]:.1f} / 100<br>"
                "⏱️ <b>Avg Latency:</b> %{customdata[2]:.1f} s / task<br>"
                "💰 <b>Avg Cost:</b> $%{customdata[3]:.4f} / task<br>"
                "📊 <b>Total Benchmark Cost:</b> $%{customdata[5]:.3f}<br>"
                "<extra></extra>"
            )
        ))
        
    fig3d.update_layout(
        title=dict(
            text=f"<b>Interactive 3D Frontier: Score vs. Latency vs. Cost ({len(df)} LLMs)</b><br><span style='font-size:13px; color:#64748b;'>Rotate with left mouse button | Pan with right button | Scroll to zoom</span>",
            x=0.03,
            y=0.96
        ),
        scene=dict(
            xaxis=dict(title='Avg Latency (s)', backgroundcolor="#f8fafc", gridcolor="#e2e8f0"),
            yaxis=dict(title='Avg Cost ($ / Task)', backgroundcolor="#f8fafc", gridcolor="#e2e8f0"),
            zaxis=dict(title='Consensus Score (0-100)', backgroundcolor="#f8fafc", gridcolor="#e2e8f0"),
            camera=dict(
                eye=dict(x=-1.7, y=-1.7, z=1.3)
            )
        ),
        margin=dict(l=0, r=0, b=0, t=50),
        legend=dict(
            title=dict(text="<b>Provider</b>"),
            x=0.85,
            y=0.88,
            bgcolor="rgba(255, 255, 255, 0.85)"
        ),
        paper_bgcolor="#ffffff",
        font=dict(family="system-ui, -apple-system, sans-serif")
    )
    
    fig3d.write_html(out_3d_html, include_plotlyjs='cdn')
    print(f"Saved: {out_3d_html}")

    embed_html = fig3d.to_html(include_plotlyjs=True, full_html=False, default_height='650px')
    with open(out_embed_snippet, "w", encoding="utf-8") as f:
        f.write(embed_html)
    print(f"Saved Embed Snippet: {out_embed_snippet}")

if __name__ == "__main__":
    df = load_data()
    os.makedirs("resac2026", exist_ok=True)
    plot_leaderboard(df, "resac2026/chart_overall_leaderboard.png")
    plot_heatmap(df, "resac2026/chart_heatmap_31models_13tasks.png")
    plot_quality_vs_time(df, "resac2026/chart_quality_vs_time.png")
    plot_quality_vs_cost(df, "resac2026/chart_quality_vs_cost.png")
    plot_workflow_phases(df, "resac2026/chart_workflow_phases_comparison.png")
    build_interactive_plotly(df, "resac2026/interactive_3d_chart.html", "resac2026/interactive_3d_chart_embed.html")
