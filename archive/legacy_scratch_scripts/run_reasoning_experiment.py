"""
Reasoning Sensitivity Benchmark Experiment:
Evaluate test-time compute scaling across 4 frontier models:
1. google/gemini-3.8-flash (low vs high)
2. qwen/qwen3.8-max (low vs high)
3. openai/gpt-5.6-terra (low vs high)
4. x-ai/grok-4.6 (low vs high)
across all 13 tasks of the Digital Scholarly Editing Benchmark.
"""
import os
import time
import json
import asyncio
import httpx
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from dss_bench.translate import OpenRouterClient, extract_usage
from dss_bench.phase_bench import _score, load_benchmarks, SYSTEM_PHILOLOGIST, Cache

MODELS = [
    "google/gemini-3.8-flash",
    "qwen/qwen3.8-max",
    "openai/gpt-5.6-terra",
    "x-ai/grok-4.6"
]

EFFORTS = ["low", "high"]

TASK_COL_MAP = {
    "trans-greek-marchalianus-p11": "T: Greek (Q)",
    "trans-latin-vatlat629-f3v": "T: Latin (Isidore)",
    "trans-aramaic-4q530-f2ii": "T: Aramaic (4Q530)",
    "coll-greek-marchalianus-vitae": "C: Greek Apparatus",
    "coll-latin-vatlat629-isidore": "C: Latin Apparatus",
    "coll-aramaic-4q530-giants-parallels": "C: Aramaic Parallels",
    "translat-greek-marchalianus-siloam": "Tr: Greek (Siloam)",
    "translat-latin-vatlat629-seraphim": "Tr: Latin (Seraphim)",
    "translat-aramaic-4q530-tree-vision": "Lac: Aramaic Vision",
    "annot-greek-marchalianus-tei-msd": "A: Greek TEI <w>",
    "annot-latin-vatlat629-abbreviations": "A: Latin TEI <abbr>",
    "annot-aramaic-4q530-morphology": "A: Aramaic Stems",
    "encode-greek-marchalianus-teiheader": "Enc: Greek <teiHeader>"
}

async def run_single_eval(client, http, model, effort, prompt, cache):
    msgs = [
        {"role": "system", "content": SYSTEM_PHILOLOGIST},
        {"role": "user", "content": prompt},
    ]
    extra = {"reasoning": {"effort": effort}}
    key = cache.key(kind=f"phase_answer_{effort}", model=model, messages=msgs) if cache else None
    if cache:
        hit = cache.get(key)
        if hit is not None:
            return hit["text"], hit.get("cost", 0.0), hit.get("latency", 0.0), hit.get("reasoning_tokens", 0)
            
    t0 = time.time()
    try:
        resp = await client.chat(http, model, msgs, temperature=0.0, extra=extra)
        dur = time.time() - t0
        msg = resp["choices"][0]["message"]
        text = (msg.get("content") or msg.get("reasoning") or "").strip()
        p_tok, c_tok, t_tok, cost = extract_usage(resp)
        u = resp.get("usage", {}) or {}
        r_tok = u.get("completion_tokens_details", {}).get("reasoning_tokens", 0)
    except Exception as e:
        print(f"Error calling {model} ({effort}): {e}")
        return "", 0.0, time.time() - t0, 0
        
    if cache and text:
        cache.put(key, {
            "text": text,
            "cost": cost,
            "latency": dur,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "total_tokens": t_tok,
            "reasoning_tokens": r_tok
        })
    return text, cost, dur, r_tok

async def benchmark_model_effort(model, effort, benchmarks, rubrics, client, cache, scorers, sem):
    async with sem:
        label = f"{model} ({effort})"
        print(f"\n[START] {label} across 13 tasks...")
        scores = {}
        total_cost = 0.0
        total_dur = 0.0
        total_r_tokens = 0
        
        timeout = httpx.Timeout(600.0, connect=45.0)
        async with httpx.AsyncClient(timeout=timeout) as http:
            for idx, b in enumerate(benchmarks):
                bid = b["id"]
                tt = b["task_type"]
                rubric = rubrics.get(tt, rubrics.get("translation", {}))
                
                text, acost, adur, r_tok = await run_single_eval(client, http, model, effort, b["prompt"], cache)
                total_cost += acost
                total_dur += adur
                total_r_tokens += r_tok
                
                if not text:
                    print(f"  [{idx+1:2d}/13] {bid:35s} | FAILED")
                    scores[bid] = 0.0
                    continue
                    
                task_scores = []
                for s in scorers:
                    sc, raw, sc_cost, s_err = await _score(client, http, s, b, text, rubric, cache)
                    total_cost += sc_cost
                    if sc is not None:
                        task_scores.append(sc)
                mean_sc = sum(task_scores) / len(task_scores) if task_scores else 0.0
                scores[bid] = mean_sc
                print(f"  [{idx+1:2d}/13] {bid:32s} | sc:{mean_sc:5.1f} | {adur:4.1f}s | {r_tok:4d} r_toks | ${acost:.5f}")
                
        avg_score = sum(scores.values()) / len(scores) if scores else 0.0
        print(f"[DONE] {label:35s} | Consensus: {avg_score:5.1f} | Latency: {total_dur:5.1f}s | Cost: ${total_cost:.4f}")
        
        row = {
            "Model": model,
            "Reasoning Effort": effort,
            "Config Label": f"{model.split('/')[-1]} ({effort})",
            "Consensus Avg Score": round(avg_score, 1),
            "Avg Cost / Task ($)": round(total_cost / 13.0, 5),
            "Total Cost ($)": round(total_cost, 4),
            "Avg Latency / Task (s)": round(total_dur / 13.0, 1),
            "Total Latency (s)": round(total_dur, 1),
            "Avg Reasoning Tokens / Task": round(total_r_tokens / 13.0, 0),
        }
        for bid, col in TASK_COL_MAP.items():
            row[col] = round(scores.get(bid, 0.0), 1)
        return row

def plot_sensitivity_results(df: pd.DataFrame, out_png: str):
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    models = df["Model"].unique()
    colors = {"google/gemini-3.8-flash": "#2563eb", "qwen/qwen3.8-max": "#d97706",
              "openai/gpt-5.6-terra": "#059669", "x-ai/grok-4.6": "#dc2626"}
    
    # 1. Consensus Quality (Low vs High)
    x = np.arange(len(models))
    width = 0.35
    low_scores = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "low")]["Consensus Avg Score"].values[0] for m in models]
    high_scores = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "high")]["Consensus Avg Score"].values[0] for m in models]
    
    rects1 = ax1.bar(x - width/2, low_scores, width, label='Reasoning Low', color='#94a3b8', alpha=0.9)
    rects2 = ax1.bar(x + width/2, high_scores, width, label='Reasoning High', color='#2563eb', alpha=0.9)
    ax1.set_ylabel('Consensus Score (0–100 Scale)', fontweight='bold')
    ax1.set_title('A. Quality Impact: Low vs. High Reasoning Effort', fontweight='bold', pad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels([m.split('/')[-1] for m in models], rotation=15, ha='right', fontsize=9.5)
    ax1.legend(loc='lower right')
    ax1.set_ylim(50, 100)
    for r in rects1: ax1.text(r.get_x() + r.get_width()/2, r.get_height() + 0.8, f"{r.get_height():.1f}", ha='center', fontsize=8.5)
    for r in rects2: ax1.text(r.get_x() + r.get_width()/2, r.get_height() + 0.8, f"{r.get_height():.1f}", ha='center', fontsize=8.5, fontweight='bold')
    
    # 2. Latency Impact
    low_lat = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "low")]["Avg Latency / Task (s)"].values[0] for m in models]
    high_lat = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "high")]["Avg Latency / Task (s)"].values[0] for m in models]
    rects3 = ax2.bar(x - width/2, low_lat, width, label='Reasoning Low', color='#bae6fd')
    rects4 = ax2.bar(x + width/2, high_lat, width, label='Reasoning High', color='#0284c7')
    ax2.set_ylabel('Avg Latency / Task (seconds)', fontweight='bold')
    ax2.set_title('B. Latency Cost: Execution Delay from Reasoning', fontweight='bold', pad=10)
    ax2.set_xticks(x)
    ax2.set_xticklabels([m.split('/')[-1] for m in models], rotation=15, ha='right', fontsize=9.5)
    ax2.legend()
    for r in rects3: ax2.text(r.get_x() + r.get_width()/2, r.get_height() + 0.5, f"{r.get_height():.1f}s", ha='center', fontsize=8.5)
    for r in rects4: ax2.text(r.get_x() + r.get_width()/2, r.get_height() + 0.5, f"{r.get_height():.1f}s", ha='center', fontsize=8.5, fontweight='bold')

    # 3. Cost Multiplier
    low_cost = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "low")]["Avg Cost / Task ($)"].values[0] for m in models]
    high_cost = [df[(df["Model"] == m) & (df["Reasoning Effort"] == "high")]["Avg Cost / Task ($)"].values[0] for m in models]
    rects5 = ax3.bar(x - width/2, low_cost, width, label='Reasoning Low', color='#a7f3d0')
    rects6 = ax3.bar(x + width/2, high_cost, width, label='Reasoning High', color='#059669')
    ax3.set_ylabel('Avg Cost / Task ($ USD)', fontweight='bold')
    ax3.set_title('C. Financial Cost: Cost Escalation from Deliberation', fontweight='bold', pad=10)
    ax3.set_xticks(x)
    ax3.set_xticklabels([m.split('/')[-1] for m in models], rotation=15, ha='right', fontsize=9.5)
    ax3.legend()
    for r in rects5: ax3.text(r.get_x() + r.get_width()/2, r.get_height() + 0.0003, f"${r.get_height():.4f}", ha='center', fontsize=8)
    for r in rects6: ax3.text(r.get_x() + r.get_width()/2, r.get_height() + 0.0003, f"${r.get_height():.4f}", ha='center', fontsize=8, fontweight='bold')

    # 4. 2D Pareto Trajectory: Quality vs. Cost Vectors
    for m in models:
        c = colors.get(m, '#64748b')
        m_low = df[(df["Model"] == m) & (df["Reasoning Effort"] == "low")].iloc[0]
        m_high = df[(df["Model"] == m) & (df["Reasoning Effort"] == "high")].iloc[0]
        
        c_low, q_low = m_low["Avg Cost / Task ($)"], m_low["Consensus Avg Score"]
        c_high, q_high = m_high["Avg Cost / Task ($)"], m_high["Consensus Avg Score"]
        
        ax4.scatter([c_low], [q_low], color=c, s=100, marker='o', alpha=0.7)
        ax4.scatter([c_high], [q_high], color=c, s=140, marker='^', alpha=0.9, label=m.split('/')[-1])
        
        # Arrow from Low to High
        ax4.annotate('', xy=(c_high, q_high), xytext=(c_low, q_low),
                     arrowprops=dict(arrowstyle="-|>", color=c, lw=2, mutation_scale=15))
        ax4.text(c_low, q_low - 1.2, f"Low ({q_low:.1f})", fontsize=8, color=c, ha='center')
        ax4.text(c_high, q_high + 0.8, f"High ({q_high:.1f})", fontsize=8, fontweight='bold', color=c, ha='center')
        
    ax4.set_xscale('log')
    ax4.set_xlabel('Avg Cost / Task ($ USD, Log Scale)', fontweight='bold')
    ax4.set_ylabel('Consensus Score (0–100)', fontweight='bold')
    ax4.set_title('D. Reasoning Vector Trajectory: Quality vs. Cost (Low → High)', fontweight='bold', pad=10)
    ax4.legend(loc='lower right', fontsize=8.5)
    
    fig.suptitle('Test-Time Compute Scaling in Digital Scholarly Editing: Reasoning Effort Matrix', fontsize=15, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

async def main():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = doc["benchmarks"]
    rubrics = doc.get("rubrics", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_reasoning_experiment.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    sem = asyncio.Semaphore(4)
    tasks = []
    for m in MODELS:
        for eff in EFFORTS:
            tasks.append(benchmark_model_effort(m, eff, benchmarks, rubrics, client, cache, scorers, sem))
            
    results = await asyncio.gather(*tasks)
    df_res = pd.DataFrame(results)
    
    csv_out = "resac2026/reasoning_sensitivity_matrix.csv"
    xlsx_out = "resac2026/reasoning_sensitivity_matrix.xlsx"
    png_out = "resac2026/chart_reasoning_sensitivity_pareto.png"
    
    df_res.to_csv(csv_out, index=False)
    df_res.to_excel(xlsx_out, index=False)
    print(f"\nSaved results to {csv_out} and {xlsx_out}")
    
    plot_sensitivity_results(df_res, png_out)
    print("\nExperiment complete!")

if __name__ == "__main__":
    asyncio.run(main())
