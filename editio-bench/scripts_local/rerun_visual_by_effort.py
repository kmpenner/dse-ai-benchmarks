"""Fill the missing per-reasoning-effort visual-transcription data.

The master suite's reasoning-effort splits (gemini-3.8-flash, qwen3.8-max,
grok-4.6, gpt-5.6-terra low/high) never re-ran the three image-bearing
transcription tasks at each effort level -- reasoning_sensitivity_matrix.csv
has no trans-* columns at all for them. The synthesis script then silently
carried the single base-run V: score into both the low and high rows, making
them look reasoning-invariant when no such measurement was ever taken.

This script runs just the three transcription tasks, for just these four
models, at both reasoning efforts, with the current (image-path-fixed)
phase_bench pipeline and the same scorer panel as the rest of the phase
suite. Output: resac2026/visual_by_effort_results.json, keyed by
"<model> (<effort>)".
"""
import asyncio
import json
import os
from pathlib import Path

import httpx

from editio_bench.translate import OpenRouterClient
from editio_bench.phase_bench import _answer, _score, load_benchmarks
from editio_bench.cache import Cache

ROOT = Path(__file__).resolve().parent.parent.parent
TASK_IDS = [
    "trans-greek-marchalianus-p11",
    "trans-latin-vatlat629-f3v",
    "trans-aramaic-4q530-f2ii",
]
# (label used in the master CSV, actual OpenRouter slug to call, effort)
# qwen/qwen3.8-max is not a servable OpenRouter slug (see config.yaml); the
# master suite's rows under that name were actually served by qwen3.8-max-0902.
MODELS_EFFORTS = [
    ("google/gemini-3.8-flash", "google/gemini-3.8-flash", "low"),
    ("google/gemini-3.8-flash", "google/gemini-3.8-flash", "high"),
    ("qwen/qwen3.8-max", "qwen/qwen3.8-max-0902", "low"),
    ("qwen/qwen3.8-max", "qwen/qwen3.8-max-0902", "high"),
    ("x-ai/grok-4.6", "x-ai/grok-4.6", "low"),
    ("x-ai/grok-4.6", "x-ai/grok-4.6", "high"),
    ("openai/gpt-5.6-terra", "openai/gpt-5.6-terra", "low"),
    ("openai/gpt-5.6-terra", "openai/gpt-5.6-terra", "high"),
]
SCORERS = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
OUT_JSON = ROOT / "resac2026" / "visual_by_effort_results.json"


async def main():
    doc = load_benchmarks(ROOT / "editio-bench" / "data" / "benchmarks.json")
    benches = {b["id"]: b for b in doc["benchmarks"] if b["id"] in TASK_IDS}
    rubric = doc["rubrics"]["transcription"]

    results = {}
    if OUT_JSON.exists():
        results = json.loads(OUT_JSON.read_text())

    client = OpenRouterClient()
    cache = Cache(ROOT / "editio-bench" / ".editio_cache.sqlite")
    timeout = httpx.Timeout(600.0, connect=45.0)

    async with httpx.AsyncClient(timeout=timeout) as http:
        for label, slug, effort in MODELS_EFFORTS:
            key = f"{label} ({effort})"
            if key in results and len(results[key]["Task_Scores"]) == 3:
                print(f"[skip] {key} already complete")
                continue
            print(f"=== {key}  [{slug}] ===")
            task_scores, costs, errors = {}, [], {}
            for tid in TASK_IDS:
                b = benches[tid]
                text, cost, cached, err, latency = await _answer(
                    client, http, slug, b["prompt"], cache,
                    temperature=0.0, image_path=b["image_path"],
                    reasoning_effort=effort,
                )
                if err:
                    print(f"  {tid}: ANSWER ERROR: {err}")
                    errors[tid] = err
                    continue
                scores = []
                score_costs = 0.0
                for s in SCORERS:
                    sc, raw, sc_cost, sc_err = await _score(
                        client, http, s, b, text, rubric, cache,
                    )
                    score_costs += sc_cost or 0.0
                    if sc is not None:
                        scores.append(sc)
                    else:
                        print(f"  {tid} scorer {s}: unparseable ({sc_err})")
                avg = round(sum(scores) / len(scores), 1) if scores else None
                task_scores[tid] = avg
                costs.append((cost or 0.0) + score_costs)
                print(f"  {tid}: {avg}  (answer cost ${cost:.5f}, cached={cached})")
            results[key] = {
                "Model": label, "Slug": slug, "Reasoning_Effort": effort,
                "Task_Scores": task_scores,
                "Total Cost ($)": round(sum(costs), 4),
                "Errors": errors,
            }
            OUT_JSON.write_text(json.dumps(results, indent=2))

    print(f"\nWrote {OUT_JSON}")


if __name__ == "__main__":
    asyncio.run(main())
