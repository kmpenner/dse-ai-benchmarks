import os
import time
import json
import asyncio
import httpx
from pathlib import Path
from dss_bench.translate import OpenRouterClient, extract_usage
from dss_bench.phase_bench import _score, load_benchmarks, SYSTEM_PHILOLOGIST, Cache

async def run_model_none(model_id, out_name):
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = doc["benchmarks"]
    rubrics = doc.get("rubrics", {})
    
    client = OpenRouterClient()
    cache = Cache(Path(f".dss_cache_none_{out_name}.sqlite"))
    scorers = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
    
    print(f"\n========================================================")
    print(f"Evaluating {model_id} with reasoning effort: 'none' (100% OFF)")
    print(f"========================================================", flush=True)
    
    timeout = httpx.Timeout(120.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        task_scores = {}
        latencies = []
        costs = []
        r_tok_list = []
        
        for b in benchmarks:
            bid = b["id"]
            msgs = [
                {"role": "system", "content": SYSTEM_PHILOLOGIST},
                {"role": "user", "content": b["prompt"]}
            ]
            t0 = time.time()
            resp = await client.chat(
                http, model_id, msgs, temperature=0.0,
                extra={"reasoning": {"effort": "none"}}
            )
            lat = time.time() - t0
            latencies.append(lat)
            msg = resp["choices"][0]["message"]
            text = (msg.get("content") or msg.get("reasoning") or "").strip()
            _, _, _, cost = extract_usage(resp)
            costs.append(cost)
            r_tokens = resp.get("usage", {}).get("completion_tokens_details", {}).get("reasoning_tokens", 0)
            r_tok_list.append(r_tokens)
            
            # Score
            rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
            scores = []
            for s in scorers:
                sc, raw, sc_cost, _ = await _score(client, http, s, b, text, rubric, cache)
                if sc is not None:
                    scores.append(sc)
            avg_sc = sum(scores) / len(scores) if scores else 0.0
            task_scores[bid] = avg_sc
            print(f"  [{out_name}] Task {bid:35s} | Score: {avg_sc:5.1f} | Latency: {lat:4.2f}s | Cost: ${cost:.5f} | R_tokens: {r_tokens}", flush=True)
            
    avg_score = sum(task_scores.values()) / len(task_scores)
    avg_lat = sum(latencies) / len(latencies)
    avg_cost = sum(costs) / len(costs)
    
    result = {
        "Model": f"{model_id} (none)",
        "Base_Model": model_id,
        "Reasoning_Effort": "none",
        "Consensus Avg Score": round(avg_score, 1),
        "Avg Latency / Task (s)": round(avg_lat, 2),
        "Avg Cost / Task ($)": round(avg_cost, 5),
        "Total Latency (s)": round(sum(latencies), 1),
        "Total Cost ($)": round(sum(costs), 4),
        "Avg Reasoning Tokens": round(sum(r_tok_list) / len(r_tok_list), 1),
        "Task_Scores": task_scores
    }
    
    out_json = f"resac2026/{out_name}_none_results.json"
    with open(out_json, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nCompleted {model_id} (none)! Score: {avg_score:.1f} | Avg Latency: {avg_lat:.2f}s | Avg Cost: ${avg_cost:.5f}", flush=True)
    return result

async def main():
    await run_model_none("openai/gpt-5.6-terra", "gpt_56_terra")
    await run_model_none("openai/gpt-5.6-sol", "gpt_56_sol")

if __name__ == "__main__":
    asyncio.run(main())
