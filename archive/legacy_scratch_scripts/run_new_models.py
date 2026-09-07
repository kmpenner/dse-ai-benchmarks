"""
Run the 13-task Digital Scholarly Editing Benchmark on:
1. meta/muse-spark-1.3
2. google/gemini-3.8-flash
and integrate both models into master datasets and publication charts.
"""
import os
import json
import asyncio
import httpx
import time
import pandas as pd
from pathlib import Path
from dss_bench.translate import OpenRouterClient
from dss_bench.phase_bench import _answer, _score, load_benchmarks, Cache

NEW_MODELS = [
    "meta/muse-spark-1.3",
    "google/gemini-3.8-flash"
]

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

async def benchmark_model(model: str, benchmarks: list, rubrics: dict, client: OpenRouterClient, cache: Cache, scorers: list):
    print(f"\n=======================================================")
    print(f"=== BENCHMARKING: {model} ===")
    print(f"=======================================================")
    
    timeout = httpx.Timeout(600.0, connect=45.0)
    scores = {}
    total_cost = 0.0
    start_time = time.time()
    
    async with httpx.AsyncClient(timeout=timeout) as http:
        for idx, b in enumerate(benchmarks):
            bid = b["id"]
            tt = b["task_type"]
            rubric = rubrics.get(tt, rubrics.get("translation", {}))
            
            t0 = time.time()
            text, acost, cached, err = await _answer(client, http, model, b["prompt"], cache, temperature=0.0)
            ans_time = time.time() - t0
            total_cost += acost
            
            if not text:
                print(f"[{idx+1:2d}/13] {bid:35s} | FAILED / EMPTY ({err})")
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
            print(f"[{idx+1:2d}/13] {bid:35s} | len:{len(text):5d} | score:{mean_sc:5.1f} ({'/'.join(str(s) for s in task_scores)}) | {ans_time:4.1f}s | ${acost:.5f}")

    total_time = time.time() - start_time
    avg_score = sum(scores.values()) / len(scores) if scores else 0.0
    print(f"\nCompleted {model} in {total_time:.1f}s — Consensus Average: {avg_score:.1f} / 100 — Total Cost: ${total_cost:.4f}")
    
    row = {
        "Model": model,
        "Completed Tasks": len([s for s in scores.values() if s > 0]),
        "Consensus Avg Score": round(avg_score, 1),
        "Total Cost ($)": round(total_cost, 4),
        "Avg Cost / Task ($)": round(total_cost / 13.0, 4),
        "Total Latency (s)": round(total_time, 1),
        "Avg Latency / Task (s)": round(total_time / 13.0, 1),
    }
    for bid, col in TASK_COL_MAP.items():
        row[col] = round(scores.get(bid, 0.0), 1)
        
    return row

async def main():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = doc["benchmarks"]
    rubrics = doc.get("rubrics", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_new_models.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    new_rows = []
    for m in NEW_MODELS:
        r = await benchmark_model(m, benchmarks, rubrics, client, cache, scorers)
        new_rows.append(r)
        
    csv_path = "resac2026/dss_benchmark_31models_13tasks.csv"
    df = pd.read_csv(csv_path)
    
    for r in new_rows:
        df = df[df["Model"] != r["Model"]]
        df = pd.concat([df, pd.DataFrame([r])], ignore_index=True)
        
    task_cols = list(TASK_COL_MAP.values())
    df["Consensus Avg Score"] = df[task_cols].mean(axis=1).round(1)
    df = df.sort_values("Consensus Avg Score", ascending=False).reset_index(drop=True)
    
    df.to_csv(csv_path, index=False)
    df.to_excel("resac2026/dss_benchmark_31models_13tasks.xlsx", index=False)
    print(f"\nUpdated {csv_path} with {len(df)} models!")
    print(df[["Model", "Consensus Avg Score", "Total Cost ($)", "Avg Latency / Task (s)"]].head(20))

if __name__ == "__main__":
    asyncio.run(main())
