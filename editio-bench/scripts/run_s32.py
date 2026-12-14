#!/usr/bin/env python3
"""Answer and score the s32 (Hebrew) benchmark for some models. Deterministic scoring (score_s32.py); no judges.

    set -a; . ../openrouter.env; set +a
    python3 scripts/run_s32.py --models openai/gpt-6.2-sol:low google/gemini-4-argon:low meta/muse-spark-1.3-contributor:low

Writes results/s32_<model>_<effort>_<date>.csv (answers + score + detail JSON). Answers are cached (.editio_cache.sqlite).
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "scripts"))
import httpx  # noqa: E402
import score_s32 as H  # noqa: E402
from editio_bench.phase_bench import _answer  # noqa: E402
from editio_bench.translate import OpenRouterClient  # noqa: E402
from editio_bench.cache import Cache  # noqa: E402


async def run(benches, model, effort):
    client, cache = OpenRouterClient(), Cache(HERE / ".editio_cache.sqlite")
    async with httpx.AsyncClient(timeout=900) as http:
        sem = asyncio.Semaphore(4)

        async def one(b):
            img = str(HERE.parent / b["image_path"]) if b.get("image_path") else None
            async with sem:
                return await _answer(client, http, model, b["prompt"], cache, 0.0, max_tokens=32000,
                                     image_path=img, reasoning_effort=effort)
        return await asyncio.gather(*[one(b) for b in benches])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="model:effort")
    ap.add_argument("--only", nargs="*", help="benchmark ids")
    a = ap.parse_args()
    benches = json.loads(H.BENCH.read_text(encoding="utf-8"))["benchmarks"]
    if a.only:
        benches = [b for b in benches if b["id"] in a.only]
    total = 0.0
    for spec in a.models:
        model, effort = spec.rsplit(":", 1)
        res = asyncio.run(run(benches, model, effort))
        out = HERE / f"results/s32_{model.replace('/', '__').replace(':', '_')}_{effort}_{date.today():%Y%m%d}.csv"
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["benchmark", "model", "effort_requested", "effort_used", "error", "cost_usd", "cached", "latency_s", "score", "detail", "answer"])
            for b, (text, cost, cached, err, lat, eff) in zip(benches, res):
                try:
                    d = H.score(b, text or "") if not err else {"score": None}
                except Exception as e:  # a scorer crash is recorded, not fatal
                    d = {"score": None, "scorer_error": repr(e)}
                total += cost or 0
                w.writerow([b["id"], model, effort, eff, err or "", cost, cached, round(lat, 1), d.get("score"),
                            json.dumps({k: v for k, v in d.items() if k != "score"}, ensure_ascii=False), text or ""])
                print(f"{model:40s} {b['id']:20s} {str(d.get('score')):>6s}  ${cost or 0:.4f}{'  ERR ' + err[:80] if err else ''}")
        print("->", out)
    print(f"total cost ${total:.4f}")


if __name__ == "__main__":
    main()
