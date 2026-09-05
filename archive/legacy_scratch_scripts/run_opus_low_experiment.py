"""
Run anthropic/claude-opus-4.7 and anthropic/claude-opus-4.8 with reasoning effort: low
across all 13 tasks of the Digital Scholarly Editing Benchmark,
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
from dss_bench.phase_bench import _answer, _score, load_benchmarks, Cache

OPUS_MODELS = [
    "anthropic/claude-opus-4.7",
    "anthropic/claude-opus-4.8"
]

async def run_opus_low():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = doc["benchmarks"]
    rubrics = doc.get("rubrics", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_opus_low.sqlite"))
    scorers = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
    effort = "low"
    
    out_json = "resac2026/opus_low_results.json"
    results = {}
    if os.path.exists(out_json):
        try:
            with open(out_json) as f:
                results = json.load(f)
        except Exception:
            pass
            
    timeout = httpx.Timeout(180.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        for model in OPUS_MODELS:
            print(f"\n=======================================================")
            print(f"=== EVALUATING {model} WITH REASONING: LOW ===")
            print(f"=======================================================")
            
            task_scores = {}
            latencies = []
            costs = []
            
            for idx, b in enumerate(benchmarks, 1):
                bid = b["id"]
                img_path = b.get("image_path")
                
                t0 = time.time()
                text, cost, _, err = await _answer(
                    client, http, model, b["prompt"], cache,
                    temperature=0.0, image_path=img_path, reasoning_effort=effort
                )
                lat = time.time() - t0
                latencies.append(lat)
                costs.append(cost)
                
                rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
                scores = []
                for s in scorers:
                    try:
                        sc, raw, sc_cost, _ = await _score(
                            client, http, s, b, text, rubric, cache, reasoning_effort="low"
                        )
                        if sc is not None:
                            scores.append(sc)
                    except Exception as e:
                        print(f"Scorer error {s}: {e}")
                        
                avg_sc = sum(scores) / len(scores) if scores else 0.0
                task_scores[bid] = avg_sc
                print(f"[{idx:2d}/{len(benchmarks)}] {bid:35s} | Score: {avg_sc:5.1f} | Latency: {lat:4.1f}s | Cost: ${cost:.5f}")
                
            avg_score = sum(task_scores.values()) / len(task_scores)
            avg_lat = sum(latencies) / len(latencies)
            avg_cost = sum(costs) / len(costs)
            
            res_entry = {
                "Model": f"{model} (low)",
                "Base_Model": model,
                "Reasoning_Effort": "low",
                "Consensus Avg Score": round(avg_score, 1),
                "Avg Latency / Task (s)": round(avg_lat, 1),
                "Avg Cost / Task ($)": round(avg_cost, 5),
                "Total Latency (s)": round(sum(latencies), 1),
                "Total Cost ($)": round(sum(costs), 4),
                "Task_Scores": task_scores
            }
            results[model] = res_entry
            
            with open(out_json, "w") as f:
                json.dump(results, f, indent=2)
                
            print(f"\n[COMPLETED {model} (low)] Consensus: {avg_score:.1f}/100 | Avg Latency: {avg_lat:.1f}s | Avg Cost: ${avg_cost:.5f}")

    print("\nAll Opus Low evaluations complete!")
    return results

if __name__ == "__main__":
    asyncio.run(run_opus_low())
