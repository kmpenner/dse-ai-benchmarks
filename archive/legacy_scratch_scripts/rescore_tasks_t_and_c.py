"""
Re-run and re-score Task T (Greek Q Transcription) and Task C (Aramaic Giants Collation)
across all 33 models in the master benchmark dataset.
"""
import os
import json
import asyncio
import httpx
import pandas as pd
from pathlib import Path
from dss_bench.translate import OpenRouterClient
from dss_bench.phase_bench import _answer, _score, load_benchmarks, SYSTEM_PHILOLOGIST, Cache

async def run_two_tasks():
    # Load benchmarks
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    bench_t = [b for b in doc["benchmarks"] if b["id"] == "trans-greek-marchalianus-p11"][0]
    bench_c = [b for b in doc["benchmarks"] if b["id"] == "coll-aramaic-4q530-giants-parallels"][0]
    
    rubric_t = doc.get("rubrics", {}).get("transcription", {})
    rubric_c = doc.get("rubrics", {}).get("collation", {})
    
    csv_path = "resac2026/dss_benchmark_31models_13tasks.csv"
    df = pd.read_csv(csv_path)
    models = list(df["Model"])
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_task_tc.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    results = {}
    sem = asyncio.Semaphore(4)
    
    async def process_model(model: str, http: httpx.AsyncClient):
        async with sem:
            print(f"\n[START] Processing {model}...")
            
            # 1. Task T: Greek Q Transcription (Fresh prompt without ΤΩΝ)
            t_text, t_cost, _, t_err = await _answer(client, http, model, bench_t["prompt"], cache, temperature=0.0)
            if t_text:
                scores_t = []
                for s in scorers:
                    sc, _, _, _ = await _score(client, http, s, bench_t, t_text, rubric_t, cache)
                    if sc is not None:
                        scores_t.append(sc)
                mean_t = sum(scores_t) / len(scores_t) if scores_t else 0.0
            else:
                mean_t = 0.0
                
            # 2. Task C: Aramaic Parallels Collation
            c_text, c_cost, _, c_err = await _answer(client, http, model, bench_c["prompt"], cache, temperature=0.0)
            if c_text:
                scores_c = []
                for s in scorers:
                    sc, _, _, _ = await _score(client, http, s, bench_c, c_text, rubric_c, cache)
                    if sc is not None:
                        scores_c.append(sc)
                mean_c = sum(scores_c) / len(scores_c) if scores_c else 0.0
            else:
                mean_c = 0.0
                
            print(f"[DONE] {model:35s} | Task T: {mean_t:5.1f} | Task C: {mean_c:5.1f}")
            return model, mean_t, mean_c, (t_cost + c_cost)

    timeout = httpx.Timeout(600.0, connect=45.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        tasks = [process_model(m, http) for m in models]
        res = await asyncio.gather(*tasks)
        
    res_dict = {m: (t_score, c_score, cost) for m, t_score, c_score, cost in res}
    
    # Update DataFrame
    task_cols = [
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    
    for idx, row in df.iterrows():
        m = row["Model"]
        if m in res_dict:
            t_score, c_score, _ = res_dict[m]
            df.at[idx, "T: Greek (Q)"] = round(t_score, 1)
            df.at[idx, "C: Aramaic Parallels"] = round(c_score, 1)
            
    # Recalculate Consensus Avg Score
    df["Consensus Avg Score"] = df[task_cols].mean(axis=1).round(1)
    df = df.sort_values("Consensus Avg Score", ascending=False).reset_index(drop=True)
    
    df.to_csv(csv_path, index=False)
    df.to_excel("resac2026/dss_benchmark_31models_13tasks.xlsx", index=False)
    print("\nSuccessfully updated master dataset with refreshed Task T & Task C scores!")
    print(df[["Model", "Consensus Avg Score", "T: Greek (Q)", "C: Aramaic Parallels"]].head(15))

if __name__ == "__main__":
    asyncio.run(run_two_tasks())
