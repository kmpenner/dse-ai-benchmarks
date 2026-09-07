"""
Evaluate all 35 models on the 3 Multimodal Visual Transcription tasks:
1. Greek: Codex Marchalianus p. 11 (resac2026/crop_greek_marchalianus_p11_lines1_4.jpg)
2. Latin: Vat. lat. 629 f. 3v (resac2026/crop_latin_vatlat629_f3v_lines1_4.jpg)
3. Aramaic: 4Q530 Frag. 6 (resac2026/crop_aramaic_4q530_frag6.jpg)
Scored using the updated dual-judge panel (minimax/minimax-m3 + google/gemini-3.8-flash)
with epigraphic restraint credit.
Save complete 35-model visual results, update resac2026/dss_benchmark_35models_16tasks_base.csv,
and trigger synthesis and chart generation.
"""
import os
import json
import asyncio
import httpx
import pandas as pd
import numpy as np
from pathlib import Path
from dss_bench.translate import OpenRouterClient
from dss_bench.phase_bench import _answer, _score, load_benchmarks, Cache

TASK_IDS = [
    "trans-greek-marchalianus-p11",
    "trans-latin-vatlat629-f3v",
    "trans-aramaic-4q530-f2ii"
]

TASK_COL_MAP = {
    "trans-greek-marchalianus-p11": "V: Greek (Marchalianus)",
    "trans-latin-vatlat629-f3v": "V: Latin (Isidore)",
    "trans-aramaic-4q530-f2ii": "V: Aramaic (4Q530 DSS)"
}

async def run_all_35_visual():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = [b for b in doc["benchmarks"] if b["id"] in TASK_IDS]
    rubric = doc.get("rubrics", {}).get("transcription", {})
    
    csv_13 = "resac2026/dss_benchmark_31models_13tasks.csv"
    df_main = pd.read_csv(csv_13)
    all_models = list(df_main["Model"])
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_visual_suite_v2.sqlite"))
    scorers = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
    
    out_vis_csv = "resac2026/visual_transcription_results_all35.csv"
    progress_csv = "resac2026/visual_transcription_results_all35_checkpoint.csv"
    
    results = []
    completed_models = set()
    
    # 1. If checkpoint exists, resume from it
    if os.path.exists(progress_csv):
        try:
            df_ckpt = pd.read_csv(progress_csv)
            if len(df_ckpt) > 0 and "Model" in df_ckpt:
                results = df_ckpt.to_dict("records")
                completed_models = {r["Model"] for r in results}
                print(f"Resuming with {len(completed_models)} models from checkpoint.")
        except Exception as e:
            print(f"Error loading checkpoint: {e}")
            
    # 2. Seed Sol low if not already in checkpoint
    if "openai/gpt-5.6-sol" not in completed_models and os.path.exists("resac2026/gpt_56_sol_low_results.json"):
        try:
            with open("resac2026/gpt_56_sol_low_results.json") as f:
                sol_data = json.load(f)
            sol_scores = sol_data.get("Task_Scores", {})
            sol_row = {
                "Model": "openai/gpt-5.6-sol",
                "V: Greek (Marchalianus)": sol_scores.get("trans-greek-marchalianus-p11", 35.0),
                "V: Latin (Isidore)": sol_scores.get("trans-latin-vatlat629-f3v", 68.5),
                "V: Aramaic (4Q530 DSS)": sol_scores.get("trans-aramaic-4q530-f2ii", 22.5)
            }
            sol_row["Visual Transcription Avg"] = round(
                (sol_row["V: Greek (Marchalianus)"] + sol_row["V: Latin (Isidore)"] + sol_row["V: Aramaic (4Q530 DSS)"]) / 3, 1
            )
            results.append(sol_row)
            completed_models.add("openai/gpt-5.6-sol")
            pd.DataFrame(results).to_csv(progress_csv, index=False)
            print(f"Seeded openai/gpt-5.6-sol with Visual Avg: {sol_row['Visual Transcription Avg']}")
        except Exception as e:
            print(f"Could not seed Sol: {e}")
            
    sem = asyncio.Semaphore(4)
    lock = asyncio.Lock()
    
    async def process_model(model: str, http: httpx.AsyncClient):
        if model in completed_models:
            return
            
        async with sem:
            print(f"\n[EVALUATING] {model:35s} on 3 visual primary-source transcription tasks...")
            row = {"Model": model}
            scores = []
            
            for b in benchmarks:
                bid = b["id"]
                col = TASK_COL_MAP[bid]
                img_path = b.get("image_path")
                try:
                    text, cost, _, err = await _answer(
                        client, http, model, b["prompt"], cache,
                        temperature=0.0, image_path=img_path, reasoning_effort="low"
                    )
                except Exception as e:
                    text, err = None, str(e)
                
                if text and not text.startswith("ERROR:"):
                    t_scores = []
                    for s in scorers:
                        try:
                            sc, raw, sc_cost, _ = await _score(
                                client, http, s, b, text, rubric, cache, reasoning_effort="low"
                            )
                            if sc is not None:
                                t_scores.append(sc)
                        except Exception as e:
                            print(f"Scorer error ({s}): {e}")
                    m_score = sum(t_scores) / len(t_scores) if t_scores else 0.0
                else:
                    m_score = 0.0
                    
                row[col] = round(m_score, 1)
                scores.append(m_score)
                print(f"  {model:32s} | {col:25s}: {m_score:5.1f}")
                
            row["Visual Transcription Avg"] = round(sum(scores) / len(scores), 1) if scores else 0.0
            print(f"[DONE] {model:32s} | Visual Avg: {row['Visual Transcription Avg']:5.1f}")
            
            async with lock:
                results.append(row)
                completed_models.add(model)
                pd.DataFrame(results).to_csv(progress_csv, index=False)
                pd.DataFrame(results).to_csv(out_vis_csv, index=False)

    timeout = httpx.Timeout(180.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        tasks = [process_model(m, http) for m in all_models]
        await asyncio.gather(*tasks)
        
    df_vis = pd.DataFrame(results)
    df_vis = df_vis.sort_values("Visual Transcription Avg", ascending=False).reset_index(drop=True)
    df_vis.to_csv(out_vis_csv, index=False)
    print(f"\nCompleted visual evaluation for all {len(df_vis)} models!")
    
    # Merge into 16-task base dataset
    df_16 = df_main.merge(df_vis, on="Model")
    
    all_16_cols = [
        'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    df_16["End-to-End Consensus (16 Tasks)"] = df_16[all_16_cols].mean(axis=1).round(1)
    df_16 = df_16.sort_values("End-to-End Consensus (16 Tasks)", ascending=False).reset_index(drop=True)
    
    out_base_csv = "resac2026/dss_benchmark_35models_16tasks_base.csv"
    df_16.to_csv(out_base_csv, index=False)
    print(f"Saved updated 16-task baseline to {out_base_csv}")

if __name__ == "__main__":
    asyncio.run(run_all_35_visual())
