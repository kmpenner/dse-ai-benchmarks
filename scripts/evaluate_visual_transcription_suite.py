"""
Visual Transcription Benchmark Suite:
Evaluates Multimodal Vision-Language Models directly on high-resolution manuscript photographs
across all 3 primary project corpora:
1. Greek: Codex Marchalianus p. 11 (Uncial majuscule book hand)
2. Latin: Vat. lat. 629 f. 3v (Carolingian/Proto-Gothic with abbreviations)
3. Aramaic: 4Q530 Book of Giants Frag. 6 (Dead Sea Scrolls square script on leather)
"""
import os
import asyncio
import httpx
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from dss_bench.translate import OpenRouterClient
from dss_bench.phase_bench import _answer, _score, load_benchmarks, Cache

VISION_MODELS = [
    "anthropic/claude-opus-4.7",
    "anthropic/claude-opus-4.8",
    "openai/gpt-5.6-terra",
    "google/gemini-3.8-flash",
    "google/gemini-3.7-flash",
    "google/gemini-3.1-pro-preview",
    "qwen/qwen3-vl-235b-a22b-thinking",
    "x-ai/grok-4.6",
    "meta/muse-spark-1.3",
    "openai/gpt-4o"
]

TASK_IDS = [
    "trans-greek-marchalianus-p11",
    "trans-latin-vatlat629-f3v",
    "trans-aramaic-4q530-f2ii"
]

TASK_LABELS = {
    "trans-greek-marchalianus-p11": "Greek Visual (Marchalianus)",
    "trans-latin-vatlat629-f3v": "Latin Visual (Isidore)",
    "trans-aramaic-4q530-f2ii": "Aramaic Visual (4Q530 DSS)"
}

async def run_visual_suite():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = [b for b in doc["benchmarks"] if b["id"] in TASK_IDS]
    rubric = doc.get("rubrics", {}).get("transcription", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_visual_suite.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    sem = asyncio.Semaphore(3)
    
    async def evaluate_model(model: str, http: httpx.AsyncClient):
        async with sem:
            print(f"\n[START] Evaluating {model} on 3 visual transcription tasks...")
            row = {"Model": model}
            scores = []
            
            for b in benchmarks:
                bid = b["id"]
                col_name = TASK_LABELS[bid]
                text, cost, _, err = await _answer(
                    client, http, model, b["prompt"], cache,
                    temperature=0.0, image_path=b.get("image_path")
                )
                
                if text and not text.startswith("ERROR:"):
                    task_scores = []
                    for s in scorers:
                        sc, raw, sc_cost, _ = await _score(client, http, s, b, text, rubric, cache)
                        if sc is not None:
                            task_scores.append(sc)
                    m_score = sum(task_scores) / len(task_scores) if task_scores else 0.0
                else:
                    m_score = 0.0
                    
                row[col_name] = round(m_score, 1)
                scores.append(m_score)
                print(f"  {model:30s} | {col_name:30s}: {m_score:5.1f}")
                
            row["Visual Transcription Avg"] = round(sum(scores) / len(scores), 1) if scores else 0.0
            print(f"[DONE] {model:30s} | Visual Avg: {row['Visual Transcription Avg']:5.1f}")
            return row

    timeout = httpx.Timeout(120.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        tasks = [evaluate_model(m, http) for m in VISION_MODELS]
        results = await asyncio.gather(*tasks)
        
    df = pd.DataFrame(results)
    df = df.sort_values("Visual Transcription Avg", ascending=False).reset_index(drop=True)
    
    csv_out = "resac2026/visual_transcription_results.csv"
    xlsx_out = "resac2026/visual_transcription_results.xlsx"
    df.to_csv(csv_out, index=False)
    df.to_excel(xlsx_out, index=False)
    print(f"\nSaved results to {csv_out} and {xlsx_out}")
    
    plot_visual_results(df, "resac2026/chart_visual_transcription_3languages.png")
    return df

def plot_visual_results(df: pd.DataFrame, out_png: str):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=300)
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    # 1. Tri-Lingual Visual Leaderboard
    models_short = [m.split('/')[-1] for m in df["Model"]]
    y = np.arange(len(models_short))
    
    bars = ax1.barh(y, df["Visual Transcription Avg"], color='#2563eb', alpha=0.9, height=0.65)
    ax1.set_yticks(y)
    ax1.set_yticklabels(models_short, fontsize=10, fontweight='bold')
    ax1.invert_yaxis()
    ax1.set_xlabel('Visual Transcription Score (0–100 Scale)', fontweight='bold')
    ax1.set_title('A. Multimodal Primary-Source Paleography: Overall Visual Average', fontweight='bold', pad=12)
    ax1.set_xlim(0, 100)
    for b in bars:
        ax1.text(b.get_width() + 1.2, b.get_y() + b.get_height()/2, f"{b.get_width():.1f}",
                 va='center', fontsize=9.5, fontweight='bold')

    # 2. Language Breakdown (Greek vs. Latin vs. Aramaic)
    width = 0.25
    rects_gr = ax2.bar(y - width, df["Greek Visual (Marchalianus)"], width, label='Greek (Marchalianus Uncial)', color='#059669')
    rects_lat = ax2.bar(y, df["Latin Visual (Isidore)"], width, label='Latin (Vat. lat. 629 Medieval)', color='#d97706')
    rects_arc = ax2.bar(y + width, df["Aramaic Visual (4Q530 DSS)"], width, label='Aramaic (4Q530 DSS Fragment)', color='#dc2626')
    
    ax2.set_xticks(y)
    ax2.set_xticklabels(models_short, rotation=35, ha='right', fontsize=9)
    ax2.set_ylabel('Visual Transcription Score (0–100)', fontweight='bold')
    ax2.set_title('B. Visual Recognition by Script & Condition', fontweight='bold', pad=12)
    ax2.set_ylim(0, 105)
    ax2.legend(loc='upper right', fontsize=9.5)
    
    fig.suptitle('Multimodal Visual Paleography Across Greek, Latin, and Dead Sea Scrolls Manuscripts',
                 fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"Saved: {out_png}")

if __name__ == "__main__":
    asyncio.run(run_visual_suite())
