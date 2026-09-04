"""
Run openai/gpt-5.6-sol with reasoning effort: low across all 13 tasks of the Digital Scholarly Editing Benchmark,
scored with the updated dual-judge panel (minimax/minimax-m3 + google/gemini-3.8-flash).
"""
import os
import time
import json
import asyncio
import httpx
import pandas as pd
from pathlib import Path
from dss_bench.translate import OpenRouterClient, extract_usage
from dss_bench.phase_bench import _score, load_benchmarks, SYSTEM_PHILOLOGIST, Cache

async def run_sol_low():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = doc["benchmarks"]
    rubrics = doc.get("rubrics", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_sol_low.sqlite"))
    scorers = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
    
    model = "openai/gpt-5.6-sol"
    effort = "low"
    
    print(f"=== EVALUATING {model} WITH REASONING: {effort.upper()} ACROSS ALL {len(benchmarks)} TASKS ===")
    
    timeout = httpx.Timeout(120.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        task_scores = {}
        latencies = []
        costs = []
        
        for idx, b in enumerate(benchmarks, 1):
            bid = b["id"]
            msgs = [
                {"role": "system", "content": SYSTEM_PHILOLOGIST},
                {"role": "user", "content": b["prompt"]}
            ]
            t0 = time.time()
            resp = await client.chat(
                http, model, msgs, temperature=0.0,
                extra={"reasoning": {"effort": effort}}
            )
            lat = time.time() - t0
            latencies.append(lat)
            msg = resp["choices"][0]["message"]
            text = (msg.get("content") or msg.get("reasoning") or "").strip()
            _, _, _, cost = extract_usage(resp)
            costs.append(cost)
            
            rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
            scores = []
            for s in scorers:
                sc, raw, sc_cost, _ = await _score(client, http, s, b, text, rubric, cache)
                if sc is not None:
                    scores.append(sc)
            avg_sc = sum(scores) / len(scores) if scores else 0.0
            task_scores[bid] = avg_sc
            print(f"[{idx:2d}/{len(benchmarks)}] {bid:35s} | Score: {avg_sc:5.1f} | Latency: {lat:4.1f}s | Cost: ${cost:.5f}")
            
    avg_score = sum(task_scores.values()) / len(task_scores)
    avg_lat = sum(latencies) / len(latencies)
    avg_cost = sum(costs) / len(costs)
    
    result = {
        "Model": "openai/gpt-5.6-sol (low)",
        "Base_Model": "openai/gpt-5.6-sol",
        "Reasoning_Effort": "low",
        "Consensus Avg Score": round(avg_score, 1),
        "Avg Latency / Task (s)": round(avg_lat, 1),
        "Avg Cost / Task ($)": round(avg_cost, 5),
        "Total Latency (s)": round(sum(latencies), 1),
        "Total Cost ($)": round(sum(costs), 4),
        "Task_Scores": task_scores
    }
    
    out_json = "resac2026/gpt_56_sol_low_results.json"
    with open(out_json, "w") as f:
        json.dump(result, f, indent=2)
        
    print(f"\nCompleted! gpt-5.6-sol (low) Overall Score: {avg_score:.1f} / 100 | Avg Latency: {avg_lat:.1f}s | Avg Cost: ${avg_cost:.5f}")
    return result

if __name__ == "__main__":
    asyncio.run(run_sol_low())
