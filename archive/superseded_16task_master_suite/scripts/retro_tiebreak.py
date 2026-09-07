"""Retroactively apply the >10pt scorer-disagreement tiebreak to existing
phase-run CSVs, using only the answer text and scores already on disk --
no re-generation of any model's answer, just a third scoring call on the
discrepant rows.

Only runs against CSVs that actually stored both scorers' raw per-task
scores plus the answer text (the two produced this session); the rest of
the master suite's historical JSON files only kept an already-averaged
per-task number, so there's nothing to detect disagreement from and no
saved answer to re-score even if there were.
"""
import asyncio
import sys
from pathlib import Path

import httpx
import pandas as pd

from editio_bench.translate import OpenRouterClient
from editio_bench.phase_bench import _score, load_benchmarks, _consensus_score, TIEBREAK_THRESHOLD
from editio_bench.cache import Cache

ROOT = Path(__file__).resolve().parent.parent
TIEBREAKER = "deepseek/deepseek-v4-flash"
SCORER_A = "score::minimax/minimax-m3"
SCORER_B = "score::google/gemini-3.8-flash"


async def process(csv_path: Path):
    df = pd.read_csv(csv_path)
    doc = load_benchmarks(ROOT / "data" / "benchmarks.json")
    benches = {b["id"]: b for b in doc["benchmarks"]}
    rubrics = doc["rubrics"]

    tb_col = f"score::{TIEBREAKER} (tiebreak)"
    consensus_col = "score_consensus"
    trig_col = "tiebreak_triggered"
    for col, default in [(tb_col, pd.NA), (consensus_col, pd.NA), (trig_col, False)]:
        if col not in df.columns:
            df[col] = default

    client = OpenRouterClient()
    cache = Cache(ROOT / ".editio_cache.sqlite")
    timeout = httpx.Timeout(180.0, connect=30.0)

    changed = 0
    async with httpx.AsyncClient(timeout=timeout) as http:
        for i, row in df.iterrows():
            a, b = row.get(SCORER_A), row.get(SCORER_B)
            if not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
                continue
            consensus, needs_tiebreak = _consensus_score({"a": a, "b": b})
            if not needs_tiebreak:
                df.at[i, consensus_col] = round(consensus, 1)
                df.at[i, trig_col] = False
                continue
            bench = benches[row["benchmark"]]
            rubric = rubrics.get(bench["task_type"], rubrics.get("translation", {}))
            tb_score, tb_raw, tb_cost, tb_err = await _score(
                client, http, TIEBREAKER, bench, row["answer"], rubric, cache)
            df.at[i, tb_col] = tb_score if tb_score is not None else pd.NA
            if tb_score is not None:
                med, _ = _consensus_score({"a": a, "b": b, "c": tb_score})
                df.at[i, consensus_col] = round(med, 1)
            df.at[i, trig_col] = True
            changed += 1
            print(f"  {row['benchmark']:38s} minimax={a} gemini={b} "
                  f"-> deepseek-v4-flash={tb_score}  median={df.at[i, consensus_col]} "
                  f"(cost ${tb_cost:.5f})")

    df.to_csv(csv_path, index=False)
    print(f"{csv_path.name}: {changed} task(s) tiebroken with {TIEBREAKER}, rewrote in place.")


async def main():
    for f in sys.argv[1:]:
        await process(Path(f))


if __name__ == "__main__":
    asyncio.run(main())
