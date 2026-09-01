"""The scholarly-edition workflow suite (Penner SSHRC IDG).

Every named workflow phase — transcription, collation, translation, annotation,
encoding — lives here as a task in `data/benchmarks.json`, each carrying its own
ground truth and rubric. A target model answers each task; a scorer panel grades
0-100 against the ground truth using the task's rubric. `run`/`pairwise`/`report`/
`review` (chrF/BLEU, pairwise ELO, human review) apply to the translation-type
tasks within this same file — there is no longer a separate corpus or track.

It reuses editio-bench's OpenRouterClient (retries/backoff/USD cost) and SQLite
Cache rather than a second HTTP layer, so every command in the CLI shares one
OpenRouter path and one cache.

Public entry point: `run_phase_bench(...)`. The CLI exposes it as `editio-bench
phase`, including a single-slug shortcut (`--model <openrouter-slug>`) for
dropping any newly released model straight onto the whole suite.
"""
from __future__ import annotations

import asyncio
import csv
import json
import re
import statistics
from pathlib import Path
from typing import Optional

import httpx
from rich.console import Console

from .translate import OpenRouterClient, extract_usage
from .cache import Cache

console = Console()

NA = "N/A"

SYSTEM_PHILOLOGIST = (
    "You are a strict philologist working on ancient manuscript texts (Dead Sea "
    "Scrolls, Septuagint, Latin parabiblica). Do NOT normalize spelling variations. "
    "Preserve all scribal anomalies exactly as transcribed. When text is broken "
    "(lacuna), say so explicitly and never present a conjectural restoration as certain."
)

_FENCE = re.compile(r"```[a-zA-Z]*\s*\n?(.*?)\n?```", re.DOTALL)
_INT = re.compile(r"\b(100|\d{1,2})\b")


def parse_score(text: Optional[str]) -> Optional[int]:
    """Extract an integer 0-100; prefer a fenced markdown block (checking from
    last to first), strip thinking tags, and fallback to trailing bounded integer.
    Returns None if nothing valid is found."""
    if not text:
        return None
    # Strip thinking blocks from reasoning models so internal CoT integers aren't parsed as scores
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    target = cleaned if cleaned else text

    # Check fenced code blocks in reverse order (score is placed at the end)
    fences = _FENCE.findall(target)
    for chunk in reversed(fences):
        chunk_str = chunk.strip()
        m_exact = re.fullmatch(r"(100|\d{1,2})", chunk_str)
        if m_exact:
            return int(m_exact.group(1))
        m = _INT.search(chunk_str)
        if m:
            val = int(m.group(1))
            if 0 <= val <= 100:
                return val

    # Fallback: search trailing lines from bottom up
    for line in reversed(target.splitlines()):
        line_str = line.strip()
        if not line_str:
            continue
        m = _INT.search(line_str)
        if m:
            val = int(m.group(1))
            if 0 <= val <= 100:
                return val
    return None


def load_benchmarks(path: Path) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if "benchmarks" not in doc or not doc["benchmarks"]:
        raise ValueError(f"{path}: no benchmarks")
    doc.setdefault("rubrics", {})
    return doc


def _scorer_messages(bench: dict, candidate: str, rubric: dict) -> list[dict]:
    rubric_txt = json.dumps(rubric, ensure_ascii=False, indent=2)
    system = (
        "You are an expert evaluator of ancient-language scholarship. Score the "
        "candidate answer against the ground truth using this rubric:\n" + rubric_txt
    )
    user = (
        f"TASK TYPE: {bench['task_type']}\n\nPROMPT GIVEN TO THE MODEL:\n{bench['prompt']}\n\n"
        f"GROUND TRUTH:\n{bench['ground_truth']}\n\nCANDIDATE ANSWER:\n{candidate}\n\n"
        "Return ONLY your integer score 0-100 inside a fenced markdown code block."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


async def _answer(client, http, model, prompt, cache, temperature, max_tokens=None):
    msgs = [
        {"role": "system", "content": SYSTEM_PHILOLOGIST},
        {"role": "user", "content": prompt},
    ]
    key = cache.key(kind="phase_answer", model=model, messages=msgs,
                    temperature=temperature, max_tokens=max_tokens) if cache else None
    if cache:
        hit = cache.get(key)
        if hit is not None:
            return hit["text"], hit.get("cost", 0.0), True, None
    try:
        resp = await client.chat(http, model, msgs, temperature=temperature,
                                 max_tokens=max_tokens)
        msg = resp["choices"][0]["message"]
        text = (msg.get("content") or msg.get("reasoning") or "").strip()
        p_tok, c_tok, t_tok, cost = extract_usage(resp)
    except Exception as e:
        return None, 0.0, False, str(e)
    if cache and text:
        cache.put(key, {
            "text": text,
            "cost": cost,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "total_tokens": t_tok,
        })
    return text, cost, False, None


async def _score(client, http, scorer, bench, candidate, rubric, cache):
    msgs = _scorer_messages(bench, candidate, rubric)
    key = cache.key(kind="phase_score", model=scorer, messages=msgs) if cache else None
    if cache:
        hit = cache.get(key)
        if hit is not None and hit.get("score") is not None and not hit.get("error"):
            return hit["score"], hit.get("raw", ""), hit.get("cost", 0.0), hit.get("error")
    try:
        resp = await client.chat(http, scorer, msgs, temperature=0.0, max_tokens=None)
        msg = resp["choices"][0]["message"]
        raw = msg.get("content") or msg.get("reasoning") or ""
        p_tok, c_tok, t_tok, cost = extract_usage(resp)
    except Exception as e:
        return None, "", 0.0, str(e)
    score = parse_score(raw)
    error = None if score is not None else "unparseable_score"
    if cache:
        cache.put(key, {
            "score": score,
            "raw": raw,
            "error": error,
            "cost": cost,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "total_tokens": t_tok,
        })
    return score, raw, cost, error


async def run_phase_bench(
    benchmarks_path: Path,
    out_csv: Path,
    targets: list[str],
    scorers: list[str],
    *,
    phases: Optional[list[str]] = None,
    concurrency: int = 4,
    temperature: float = 0.0,
    max_tokens: Optional[int] = None,
    cache_path: Path = Path(".editio_cache.sqlite"),
) -> list[dict]:
    doc = load_benchmarks(benchmarks_path)
    rubrics = doc.get("rubrics", {})
    sel = set(phases) if phases else None
    benches = [b for b in doc["benchmarks"] if b.get("ground_truth")]
    if sel:
        benches = [b for b in benches if b["task_type"] in sel]
    skipped = [b["id"] for b in doc["benchmarks"]
               if not b.get("ground_truth") and (sel is None or b["task_type"] in sel)]
    if not benches:
        console.print("[red]No benchmarks with ground truth for the selected phase(s).[/red]")
        return []
    if skipped:
        console.print(f"[yellow]Skipping {len(skipped)} task(s) awaiting ground truth: {skipped}[/yellow]")

    client = OpenRouterClient()
    cache = Cache(cache_path)
    sem = asyncio.Semaphore(concurrency)
    cost = 0.0

    async def bounded(coro):
        async with sem:
            return await coro

    rows: list[dict] = []
    timeout = httpx.Timeout(180.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        ans_tasks = {(b["id"], t): asyncio.create_task(
            bounded(_answer(client, http, t, b["prompt"], cache, temperature, max_tokens)))
            for b in benches for t in targets}
        await asyncio.gather(*ans_tasks.values())

        for b in benches:
            rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
            for t in targets:
                text, acost, _cached, err = ans_tasks[(b["id"], t)].result()
                cost += acost
                row = {"benchmark": b["id"], "siglum": b.get("siglum", ""),
                       "task_type": b["task_type"], "model": t,
                       "verification_status": b.get("verification_status", ""),
                       "answer": text or "", "answer_cached": _cached,
                       "answer_cost_usd": acost}
                if not text:
                    row["answer_status"] = err or "failed"
                    for s in scorers:
                        row[f"score::{s}"] = NA
                        row[f"score_raw::{s}"] = ""
                        row[f"score_error::{s}"] = "not_scored"
                        row[f"score_cost_usd::{s}"] = 0.0
                    rows.append(row)
                    continue
                row["answer_status"] = "ok"
                sc_tasks = {s: asyncio.create_task(
                    bounded(_score(client, http, s, b, text, rubric, cache)))
                    for s in scorers}
                await asyncio.gather(*sc_tasks.values())
                for s in scorers:
                    score, raw, c, serr = sc_tasks[s].result()
                    cost += c
                    row[f"score::{s}"] = score if score is not None else NA
                    row[f"score_raw::{s}"] = raw
                    row[f"score_error::{s}"] = serr or ""
                    row[f"score_cost_usd::{s}"] = c
                rows.append(row)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    cols = ["benchmark", "siglum", "task_type", "verification_status", "model",
            "answer_status", "answer_cached", "answer_cost_usd", "answer",
            *[f"score::{s}" for s in scorers],
            *[f"score_raw::{s}" for s in scorers],
            *[f"score_error::{s}" for s in scorers],
            *[f"score_cost_usd::{s}" for s in scorers]]
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    console.print(f"[green]Wrote {out_csv}[/green] ({len(rows)} rows)  "
                  f"API cost this run: ${cost:.4f}")
    return rows


def phase_summary(rows: list[dict], scorers: list[str]) -> list[dict]:
    """Mean score per (model, phase) across scorers, N/A-safe, plus per-model overall."""
    def numeric(r):
        vals = [r[f"score::{s}"] for s in scorers
                if isinstance(r.get(f"score::{s}"), (int, float))]
        return statistics.mean(vals) if vals else None

    by: dict = {}
    per_model: dict = {}
    for r in rows:
        m = numeric(r)
        if m is None:
            continue
        by.setdefault((r["model"], r["task_type"]), []).append(m)
        per_model.setdefault(r["model"], []).append(m)
    out = [{"model": model, "phase": phase,
            "mean_score": round(statistics.mean(xs), 1), "n_tasks": len(xs)}
           for (model, phase), xs in sorted(by.items())]
    out += [{"model": model, "phase": "ALL_PHASES",
             "mean_score": round(statistics.mean(xs), 1), "n_tasks": len(xs)}
            for model, xs in sorted(per_model.items())]
    return out


def print_phase_summary(rows: list[dict], scorers: list[str]) -> None:
    summ = phase_summary(rows, scorers)
    console.print("\n[bold]=== SCORE BY MODEL x WORKFLOW PHASE ===[/bold]")
    console.print(f"{'model':32} {'phase':22} {'mean':>6} {'n':>4}")
    for s in summ:
        console.print(f"{s['model']:32} {s['phase']:22} {s['mean_score']:>6} {s['n_tasks']:>4}")
