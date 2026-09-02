"""
Re-run and re-score Task Enc: Greek <teiHeader> (encode-greek-marchalianus-teiheader)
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

async def run_encoding_task():
    # Load benchmarks
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    bench_enc = [b for b in doc["benchmarks"] if b["id"] == "encode-greek-marchalianus-teiheader"][0]
    rubric_enc = doc.get("rubrics", {}).get("encoding", {})
    
    csv_path = "resac2026/dss_benchmark_31models_13tasks.csv"
    df = pd.read_csv(csv_path)
    models = list(df["Model"])
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_task_enc.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    sem = asyncio.Semaphore(4)
    
    async def process_model(model: str, http: httpx.AsyncClient):
        async with sem:
            print(f"[START] Processing {model} on TEI Encoding...")
            
            # Task Enc: TEI Header
            text, cost, _, err = await _answer(client, http, model, bench_enc["prompt"], cache, temperature=0.0)
            if text:
                scores = []
                for s in scorers:
                    sc, raw, sc_cost, _ = await _score(client, http, s, bench_enc, text, rubric_enc, cache)
                    if sc is not None:
                        scores.append(sc)
                mean_score = sum(scores) / len(scores) if scores else 0.0
            else:
                mean_score = 0.0
                
            print(f"[DONE] {model:35s} | Enc: Greek <teiHeader>: {mean_score:5.1f}")
            return model, mean_score, cost

    timeout = httpx.Timeout(600.0, connect=45.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        tasks = [process_model(m, http) for m in models]
        res = await asyncio.gather(*tasks)
        
    res_dict = {m: score for m, score, _ in res}
    
    # Update DataFrame
    for idx, row in df.iterrows():
        m = row["Model"]
        if m in res_dict:
            df.at[idx, "Enc: Greek <teiHeader>"] = round(res_dict[m], 1)
            
    # Recalculate Consensus Avg Score
    task_cols = [
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    df["Consensus Avg Score"] = df[task_cols].mean(axis=1).round(1)
    df = df.sort_values("Consensus Avg Score", ascending=False).reset_index(drop=True)
    
    df.to_csv(csv_path, index=False)
    df.to_excel("resac2026/dss_benchmark_31models_13tasks.xlsx", index=False)
    print("\nSuccessfully updated master dataset with refreshed TEI Encoding scores!")
    print(df[["Model", "Consensus Avg Score", "Enc: Greek <teiHeader>"]].head(20))

if __name__ == "__main__":
    asyncio.run(run_encoding_task())
