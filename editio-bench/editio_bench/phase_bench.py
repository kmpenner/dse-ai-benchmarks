"""Four-phase task-typed benchmark track (Penner SSHRC IDG).

The `run`/`pairwise` track scores *translation* candidates. This track covers the
other named workflow phases — transcription, collation, translation, annotation,
encoding — where each task carries its own ground truth and rubric
(`data/benchmarks.json`). A target model answers each task; a scorer panel grades
0-100 against the ground truth using the task's rubric.

It reuses dss-bench's OpenRouterClient (retries/backoff/USD cost) and SQLite Cache
rather than a second HTTP layer, so this track and the translation track share one
OpenRouter path and one cache.

Public entry point: `run_phase_bench(...)`. The CLI exposes it as `dss-bench phase`,
including a single-slug shortcut (`--model <openrouter-slug>`) for dropping any
newly released model straight onto the whole suite.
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


def parse_score(text: str) -> Optional[int]:
    """Extract an integer 0-100; prefer a fenced markdown block (checking from
    last to first), strip thinking tags, and fallback to trailing bounded integer.
    Returns None if nothing valid is found."""
    if not text:
        return None

    # Clean escaped newlines/returns that models occasionally mimic from prompt templates
    clean_text = text.replace("\\n", "\n").replace("\\r", "\n")

    # Check fenced code blocks in reverse order (score is placed at the end)
    fences = re.findall(r"```[a-zA-Z]*\s*(.*?)\s*```", clean_text, re.DOTALL)
    for chunk in reversed(fences):
        chunk_str = chunk.strip()
        m_exact = re.fullmatch(r"(100|\d{1,2})", chunk_str)
        if m_exact:
            return int(m_exact.group(1))
        m = re.search(r"\b(100|\d{1,2})\b", chunk_str)
        if m:
            val = int(m.group(1))
            if 0 <= val <= 100:
                return val

    # Fallback: search trailing lines from bottom up
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if lines:
        for line in reversed(lines[-5:]):
            m = re.fullmatch(r"(100|\d{1,2})", line)
            if m:
                return int(m.group(1))
            m = re.search(r"\b(100|\d{1,2})\b", line)
            if m:
                val = int(m.group(1))
                if 0 <= val <= 100:
                    return val
    return None


def _resolve_image_path(raw: str, benchmarks_path: Path) -> Path:
    """Resolve a benchmark's image_path independently of the launch directory.

    image_path values are stored repo-root-relative (e.g. "resac2026/foo.jpg"),
    but the sanctioned wrapper scripts run with cwd=editio-bench/, so a plain
    CWD-relative lookup silently fails there. Search the plausible anchors and
    hard-fail if a declared image is nowhere to be found: a missing manuscript
    image must abort the task, never quietly degrade it to a text-only prompt
    (which scores 0 and is indistinguishable from genuine model failure).
    """
    candidate = Path(raw)
    if candidate.is_absolute():
        if candidate.exists():
            return candidate
        raise FileNotFoundError(f"benchmark image_path not found: {candidate}")

    data_dir = benchmarks_path.resolve().parent      # .../editio-bench/data
    anchors = [
        Path.cwd(),
        data_dir,
        data_dir.parent,                             # .../editio-bench
        data_dir.parent.parent,                      # repo root
    ]
    for anchor in anchors:
        hit = anchor / candidate
        if hit.exists():
            return hit
    searched = "\n  ".join(str(a / candidate) for a in anchors)
    raise FileNotFoundError(
        f"benchmark image_path {raw!r} not found. Searched:\n  {searched}"
    )


def load_benchmarks(path: Path) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if "benchmarks" not in doc or not doc["benchmarks"]:
        raise ValueError(f"{path}: no benchmarks")
    doc.setdefault("rubrics", {})
    for b in doc["benchmarks"]:
        if b.get("image_path"):
            b["image_path"] = str(_resolve_image_path(b["image_path"], path))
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


async def _vision_capable(http, models: list[str]) -> dict[str, Optional[bool]]:
    """Map each model slug -> True/False/None for image input support.

    None means "unknown" (model list unreachable or slug absent); callers treat
    only an explicit False as grounds for skipping, so a lookup failure degrades
    to the previous behaviour rather than silently dropping every task.
    """
    try:
        resp = await http.get("https://openrouter.ai/api/v1/models", timeout=30.0)
        resp.raise_for_status()
        catalog = {m["id"]: m for m in resp.json()["data"]}
    except Exception as e:
        console.print(f"[yellow]Could not check model modalities ({e}); "
                      f"proceeding without the vision pre-check.[/yellow]")
        return {m: None for m in models}
    out: dict[str, Optional[bool]] = {}
    for m in models:
        entry = catalog.get(m)
        if entry is None:
            console.print(f"[yellow]{m} is not on OpenRouter's model list.[/yellow]")
            out[m] = None
        else:
            out[m] = "image" in entry.get("architecture", {}).get("input_modalities", [])
    return out


async def _answer(client, http, model, prompt, cache, temperature, max_tokens=None, image_path=None, reasoning_effort="low"):
    if image_path:
        # Paths are resolved and existence-checked in load_benchmarks; a missing
        # image raises there rather than silently degrading to a text-only prompt.
        import base64
        with open(image_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")
        user_content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}}
        ]
    else:
        user_content = prompt

    msgs = [
        {"role": "system", "content": SYSTEM_PHILOLOGIST},
        {"role": "user", "content": user_content},
    ]
    extra = {"reasoning": {"effort": reasoning_effort}} if reasoning_effort else None
    key = cache.key(kind=f"phase_answer_{reasoning_effort}", model=model, messages=msgs,
                    temperature=temperature, max_tokens=max_tokens) if cache else None
    if cache:
        hit = cache.get(key)
        if hit is not None:
            return hit["text"], hit.get("cost", 0.0), True, None
    try:
        resp = await client.chat(http, model, msgs, temperature=temperature,
                                 max_tokens=max_tokens, extra=extra)
        msg = resp["choices"][0]["message"]
        text = (msg.get("content") or msg.get("reasoning") or "").strip()
        p_tok, c_tok, t_tok, cost = extract_usage(resp)
    except Exception as e:
        err_str = str(e)
        if "modalit" in err_str.lower() or "image" in err_str.lower() or "vision" in err_str.lower() or "400" in err_str:
            return "ERROR: Model does not support image/vision input.", 0.0, False, err_str
        return None, 0.0, False, err_str
    if cache and text:
        cache.put(key, {
            "text": text,
            "cost": cost,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "total_tokens": t_tok,
        })
    return text, cost, False, None


async def _score(client, http, scorer, bench, candidate, rubric, cache, reasoning_effort="low"):
    msgs = _scorer_messages(bench, candidate, rubric)
    extra = {"reasoning": {"effort": reasoning_effort}} if reasoning_effort else None
    key = cache.key(kind=f"phase_score_{reasoning_effort}", model=scorer, messages=msgs) if cache else None
    if cache:
        hit = cache.get(key)
        if hit is not None and hit.get("raw"):
            # Re-validate score with robust parser
            revalidated_score = parse_score(hit.get("raw", ""))
            if revalidated_score is not None:
                return revalidated_score, hit.get("raw", ""), hit.get("cost", 0.0), None
    try:
        resp = await client.chat(http, scorer, msgs, temperature=0.0, max_tokens=None, extra=extra)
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
    cache_path: Path = Path(".dss_cache.sqlite"),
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
    timeout = httpx.Timeout(600.0, connect=45.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        vision = await _vision_capable(http, targets)
        # A text-only model cannot attempt an image-bearing task at all. Record
        # that as an explicit skip rather than letting it answer from memory of
        # published editions (which scores ~100 on a task it never saw) or 404
        # on the image payload — "can't" must stay distinguishable from "did
        # badly" in the CSV.
        pairs = [(b, t) for b in benches for t in targets
                 if not (b.get("image_path") and vision.get(t) is False)]
        no_vision = [(b["id"], t) for b in benches for t in targets
                     if b.get("image_path") and vision.get(t) is False]
        if no_vision:
            names = sorted({t for _, t in no_vision})
            console.print(
                f"[yellow]Skipping {len(no_vision)} image-bearing task(s): "
                f"no vision support in {names}[/yellow]")

        ans_tasks = {(b["id"], t): asyncio.create_task(
            bounded(_answer(client, http, t, b["prompt"], cache, temperature, max_tokens, b.get("image_path"))))
            for b, t in pairs}
        await asyncio.gather(*ans_tasks.values())

        for b in benches:
            rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
            for t in targets:
                if (b["id"], t) not in ans_tasks:
                    row = {"benchmark": b["id"], "siglum": b.get("siglum", ""),
                           "task_type": b["task_type"], "model": t,
                           "verification_status": b.get("verification_status", ""),
                           "answer": "", "answer_cached": False,
                           "answer_cost_usd": 0.0,
                           "answer_status": "skipped: model has no vision support"}
                    for s in scorers:
                        row[f"score::{s}"] = NA
                        row[f"score_raw::{s}"] = ""
                        row[f"score_error::{s}"] = "not_scored"
                        row[f"score_cost_usd::{s}"] = 0.0
                    rows.append(row)
                    continue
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
