#!/usr/bin/env python3
"""Judge-only Latin re-judge for the clean suite (2026-12-15 corrections).

Why not phase-CLI replay: replaying a full config through `phase` regenerated
every answer for the pilot config (answer-cache keys from the original runs
do not reproduce under today's config; $1.66/config, answers changed, scores
incomparable). This script instead:

  * takes each included config's stored answers from its results CSV,
  * regenerates ONLY the coll-latin answer (its prompt changed Hic -> Ille,
    so the stored answer answers a different prompt) via phase_bench._answer,
  * re-judges the 4 Latin tasks against the corrected benchmarks.json GT via
    phase_bench._score + _consensus_score (exact production machinery,
    legacy panel minimax-m3 + gemini-3.8-flash, deepseek-v4-flash tiebreak),
  * writes a full 13-row replacement CSV per config (non-Latin rows copied
    byte-for-byte from the original), ready to fold by pointing the sweep
    JSON at the new file and recomputing that entry.

--dry-run: no API calls. Probes judge-cache presence for every Latin cell
across all .editio_cache*.sqlite files and reports expected misses/spend.

Usage:
  python3 scripts/rejudge_latin.py --dry-run
  python3 scripts/rejudge_latin.py            # pilot: first --limit configs
  python3 scripts/rejudge_latin.py --all
Env: OPENROUTER_API_KEY (source ../.env from editio-bench/).
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EB = ROOT / "editio-bench"
sys.path.insert(0, str(EB))
sys.path.insert(0, str(ROOT / "scripts"))

csv.field_size_limit(10**9)

LATIN_TASKS = ["trans-latin-vatlat629-f3v", "coll-latin-vatlat629-isidore",
               "translat-latin-vatlat629-seraphim", "annot-latin-vatlat629-abbreviations"]
COLL_TASK = "coll-latin-vatlat629-isidore"
SCORERS = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
TIEBREAKER = "deepseek/deepseek-v4-flash"
CACHE_PATH = EB / ".editio_cache.sqlite"
MASTER = ROOT / "resac2026/clean_suite_master.csv"
BENCH_JSON = EB / "data/benchmarks.json"


def resolve_csv(p: Path) -> Path:
    if p.exists():
        return p
    alt = EB / "results" / p.name
    return alt if alt.exists() else p


def load_included():
    rows = list(csv.DictReader(open(MASTER, encoding="utf-8")))
    return [r for r in rows if r.get("included") == "True"]


def load_bench():
    doc = json.loads(BENCH_JSON.read_text(encoding="utf-8"))
    return {b["id"]: b for b in doc["benchmarks"]}, doc.get("rubrics", {})


def cache_files():
    return sorted(EB.glob(".editio_cache*.sqlite"))


def key_in_any_cache(key: str) -> bool:
    for f in cache_files():
        try:
            conn = sqlite3.connect(f"file:{f}?mode=ro", uri=True, timeout=10)
            try:
                row = conn.execute("SELECT 1 FROM cache WHERE key=?", (key,)).fetchone()
            finally:
                conn.close()
            if row:
                return True
        except Exception:
            continue
    return False


def warm_from_anywhere(cache, key) -> bool:
    """Copy a cache entry from any per-model .editio_cache*.sqlite into the
    shared cache. Returns True if the key is now present. Read-only on the
    source files; no API calls."""
    if cache.get(key) is not None:
        return True
    for f in cache_files():
        try:
            conn = sqlite3.connect(f"file:{f}?mode=ro", uri=True, timeout=10)
            try:
                row = conn.execute("SELECT value FROM cache WHERE key=?", (key,)).fetchone()
            finally:
                conn.close()
        except Exception:
            continue
        if row:
            cache.put(key, json.loads(row[0]))
            return True
    return False


def dry_run(limit=None):
    from editio_bench.phase_bench import _scorer_messages
    from editio_bench.cache import Cache

    benches, rubrics = load_bench()
    probe_cache = Cache(CACHE_PATH)
    included = load_included()
    if limit:
        included = included[:limit]
    stats = {"configs": 0, "judge_cells": 0, "judge_hits_any": 0,
             "judge_hits_shared": 0, "coll_regen": 0, "rows_not_ok": 0}
    for cfg in included:
        path = resolve_csv(Path(cfg["csv"]))
        with open(path, newline="", encoding="utf-8") as fh:
            rows = {r["benchmark"]: r for r in csv.DictReader(fh)}
        stats["configs"] += 1
        for tid in LATIN_TASKS:
            row = rows.get(tid)
            if row is None or row.get("answer_status") != "ok":
                stats["rows_not_ok"] += 1
                continue
            if tid == COLL_TASK:
                stats["coll_regen"] += 1
                continue  # regenerated answer: judge keys computed at run time
            bench = benches[tid]
            rubric = rubrics.get(bench["task_type"], {})
            msgs = _scorer_messages(bench, row.get("answer") or "", rubric)
            for s in SCORERS:
                key = probe_cache.key(kind="phase_score_low", model=s, messages=msgs)
                stats["judge_cells"] += 1
                if probe_cache.get(key) is not None:
                    stats["judge_hits_shared"] += 1
                if key_in_any_cache(key):
                    stats["judge_hits_any"] += 1
    print(json.dumps(stats, indent=2))
    print(f"cache files probed: {len(cache_files())} under {EB}")
    return stats


async def rejudge_config(cfg, benches, rubrics, out_dir, sem):
    from editio_bench.phase_bench import (
        _answer, _consensus_score, _score, _scorer_messages, claims_no_image)
    from editio_bench.cache import Cache
    from editio_bench.translate import OpenRouterClient
    import httpx

    src = resolve_csv(Path(cfg["csv"]))
    with open(src, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        rows = list(reader)
    by_id = {r["benchmark"]: r for r in rows}
    cache = Cache(CACHE_PATH)
    client = OpenRouterClient()
    spend = {"answer_usd": 0.0, "judge_usd_new_calls": 0.0, "judge_calls": 0,
             "judge_cache_hits": 0}
    timeout = httpx.Timeout(600.0, connect=45.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        for tid in LATIN_TASKS:
            row = by_id.get(tid)
            bench = benches[tid]
            if row is None or row.get("answer_status") != "ok":
                continue
            answer = row.get("answer") or ""
            if tid == COLL_TASK:
                effort = row.get("answer_reasoning_effort") or cfg.get("Effort") or "none"
                text, acost, _cached, err, alat, eff = await _answer(
                    client, http, cfg["Model"], bench["prompt"], cache, 0.0,
                    8192, None, effort, None)
                if not text:
                    row["answer_status"] = err or "failed on rejudge regeneration"
                    continue
                answer = text
                row["answer"] = text
                row["answer_cached"] = str(_cached)
                row["answer_cost_usd"] = acost
                row["answer_latency_s"] = round(alat, 2)
                row["answer_reasoning_effort"] = eff
                spend["answer_usd"] += acost or 0.0
            if bench.get("image_path") and claims_no_image(answer):
                continue  # phase logic: consensus stays 0, not judged; keep row
            rubric = rubrics.get(bench["task_type"], rubrics.get("translation", {}))

            async def timed(s):
                async with sem:
                    from editio_bench.phase_bench import _scorer_messages
                    msgs = _scorer_messages(bench, answer, rubric)
                    key = cache.key(kind="phase_score_low", model=s, messages=msgs)
                    existed = warm_from_anywhere(cache, key)
                    t0 = time.monotonic()
                    out = await _score(client, http, s, bench, answer, rubric, cache)
                    return s, out, time.monotonic() - t0, existed

            results = await asyncio.gather(*(timed(s) for s in SCORERS))
            scores = {}
            for s, (score, raw, c, serr), slat, existed in results:
                scores[s] = score
                row[f"score::{s}"] = score if score is not None else "N/A"
                row[f"score_raw::{s}"] = raw
                row[f"score_error::{s}"] = serr or ""
                row[f"score_cost_usd::{s}"] = c
                if f"score_latency_s::{s}" in fieldnames:
                    row[f"score_latency_s::{s}"] = round(slat, 2)
                if existed:
                    spend["judge_cache_hits"] += 1
                else:
                    spend["judge_calls"] += 1
                    spend["judge_usd_new_calls"] += c or 0.0
            consensus, needs_tb = _consensus_score(scores)
            tb_col = f"{TIEBREAKER} (tiebreak)"
            if needs_tb:
                async with sem:
                    msgs = _scorer_messages(bench, answer, rubric)
                    key = cache.key(kind="phase_score_low", model=TIEBREAKER, messages=msgs)
                    existed = warm_from_anywhere(cache, key)
                    tb_score, tb_raw, tb_cost, tb_err = await _score(
                        client, http, TIEBREAKER, bench, answer, rubric, cache)
                if existed:
                    spend["judge_cache_hits"] += 1
                else:
                    spend["judge_calls"] += 1
                    spend["judge_usd_new_calls"] += tb_cost or 0.0
                row[f"score::{tb_col}"] = tb_score if tb_score is not None else "N/A"
                row[f"score_raw::{tb_col}"] = tb_raw
                row[f"score_error::{tb_col}"] = tb_err or ""
                row[f"score_cost_usd::{tb_col}"] = tb_cost
                if f"score_latency_s::{tb_col}" in fieldnames:
                    row[f"score_latency_s::{tb_col}"] = 0.0
                scores[tb_col] = tb_score
                consensus, _ = _consensus_score(scores)
                row["tiebreak_triggered"] = True
            else:
                row[f"score::{tb_col}"] = "N/A"
                row[f"score_raw::{tb_col}"] = ""
                row[f"score_error::{tb_col}"] = "not_needed"
                row[f"score_cost_usd::{tb_col}"] = 0.0
                if f"score_latency_s::{tb_col}" in fieldnames:
                    row[f"score_latency_s::{tb_col}"] = 0.0
                row["tiebreak_triggered"] = False
            row["score_consensus"] = round(consensus, 1) if consensus is not None else "N/A"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / src.name.replace(".csv", "_rejudged20261215.csv") \
        if not src.name.endswith("_rejudged20261215.csv") else out_dir / src.name
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows([{k: r.get(k, "") for k in fieldnames} for r in rows])
    return {"config": cfg["config"], "src": str(src), "out": str(out), **spend}


async def run_all(limit, out_dir):
    benches, rubrics = load_bench()
    included = load_included()
    if limit:
        included = included[:limit]
    sem = asyncio.Semaphore(8)
    summaries = []
    for i, cfg in enumerate(included, 1):
        s = await rejudge_config(cfg, benches, rubrics, Path(out_dir), sem)
        summaries.append(s)
        print(f"[{i}/{len(included)}] {s['config']}: coll answer "
              f"${s['answer_usd']:.4f}, new judge calls {s['judge_calls']} "
              f"(${s['judge_usd_new_calls']:.4f}), hits {s['judge_cache_hits']} "
              f"-> {Path(s['out']).name}", flush=True)
    tot = {
        "configs": len(summaries),
        "answer_usd": round(sum(s["answer_usd"] for s in summaries), 4),
        "judge_usd_new_calls": round(sum(s["judge_usd_new_calls"] for s in summaries), 4),
        "judge_calls": sum(s["judge_calls"] for s in summaries),
        "judge_cache_hits": sum(s["judge_cache_hits"] for s in summaries),
    }
    print("TOTAL", json.dumps(tot))
    Path(out_dir, "_summary.json").write_text(
        json.dumps({"totals": tot, "configs": summaries}, indent=2), encoding="utf-8")
    return summaries


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                    help="probe judge cache only; no API calls")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out-dir", type=Path,
                    default=EB / "results/rejudge20261215")
    args = ap.parse_args()
    if args.dry_run:
        dry_run(args.limit)
        return
    limit = None if args.all else (args.limit or 2)
    asyncio.run(run_all(limit, args.out_dir))


if __name__ == "__main__":
    main()
