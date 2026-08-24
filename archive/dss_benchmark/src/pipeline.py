#!/usr/bin/env python3
"""
Dead Sea Scrolls LLM benchmarking pipeline (Penner SSHRC IDG).

Routes every model through a single OpenRouter endpoint (OpenAI-compatible
/chat/completions), as recommended in benchmarking_protocols.md:
  - one OPENROUTER_API_KEY funds all providers (simplified grant accounting)
  - temperature 0.0 + seed for reproducibility
  - structured JSONL logging of every request/response

Flow:  target models answer each benchmark prompt  ->  scorer models grade each
answer 0-100 against the ground truth + rubric  ->  results compiled to a pandas
DataFrame and written to results/.

Run:   python -m src.pipeline            (full run)
       python -m src.pipeline --dry-run  (offline: mock provider, no API calls)
       python -m src.pipeline --validate-only
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx
import pandas as pd

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:  # dotenv optional
    pass

# --- logging: force=True avoids Colab/Jupyter handler conflicts ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    force=True,
)
log = logging.getLogger("dss-bench")

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "models.json"
BENCH = ROOT / "data" / "benchmarks.json"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

NA = "N/A"  # sentinel for failed calls in the final table


# ------------------------------------------------------------------ schema check
class SchemaError(Exception):
    pass


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise SchemaError(msg)


def validate_inputs() -> tuple[dict, dict]:
    """Pre-flight schema validation of models.json and benchmarks.json."""
    _require(CONFIG.exists(), f"missing {CONFIG}")
    _require(BENCH.exists(), f"missing {BENCH}")
    models_doc = json.loads(CONFIG.read_text(encoding="utf-8"))
    bench_doc = json.loads(BENCH.read_text(encoding="utf-8"))

    _require("models" in models_doc and models_doc["models"], "models.json: 'models' empty")
    seen = set()
    for m in models_doc["models"]:
        for k in ("id", "label", "role"):
            _require(k in m, f"model entry missing '{k}': {m}")
        _require(m["id"] not in seen, f"duplicate model id {m['id']}")
        seen.add(m["id"])
        _require(isinstance(m.get("scorer", False), bool), f"{m['id']}: 'scorer' must be bool")
    _require(any(m.get("scorer") for m in models_doc["models"]), "no scorer models flagged")
    _require(any(m.get("role") in ("target", "both") for m in models_doc["models"]),
             "no target models flagged")

    _require("benchmarks" in bench_doc and bench_doc["benchmarks"], "benchmarks.json: empty")
    ids = set()
    for b in bench_doc["benchmarks"]:
        for k in ("id", "prompt", "ground_truth", "task_type"):
            _require(k in b, f"benchmark missing '{k}': {b.get('id', '?')}")
        _require(b["id"] not in ids, f"duplicate benchmark id {b['id']}")
        ids.add(b["id"])

    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        log.warning("OPENROUTER_API_KEY not set — only --dry-run will work.")
    log.info("Schema OK: %d models, %d benchmarks.",
             len(models_doc["models"]), len(bench_doc["benchmarks"]))
    return models_doc, bench_doc


# --------------------------------------------------------------- score extraction
_FENCE = re.compile(r"```[a-zA-Z]*\s*\n?(.*?)```", re.DOTALL)
_INT = re.compile(r"\b(100|\d{1,2})\b")


def parse_score(text: Optional[str]) -> Optional[int]:
    """Extract an integer 0-100. Prefer a fenced markdown block; fall back to
    the first bounded integer anywhere in the text. Handles strings like
    '```markdown\\n85\\n```' and 'Score: 85/100'."""
    if not text:
        return None
    candidates: list[str] = _FENCE.findall(text)
    candidates.append(text)  # fallback: whole string
    for chunk in candidates:
        m = _INT.search(chunk)
        if m:
            val = int(m.group(1))
            if 0 <= val <= 100:
                return val
    return None


# --------------------------------------------------------------------- API layer
@dataclass
class CallResult:
    text: Optional[str] = None
    refused: bool = False
    error: Optional[str] = None
    in_tokens: int = 0
    out_tokens: int = 0


REFUSAL_MARKERS = ("i can't help with", "i cannot help with", "i'm unable to assist")


async def call_model(
    client: httpx.AsyncClient,
    model_id: str,
    messages: list[dict],
    defaults: dict,
    cache_system: bool = False,
) -> CallResult:
    """Single OpenRouter chat completion with graceful failure.

    Returns CallResult; never raises for expected API failures (timeout, 429,
    5xx, refusal) — those yield text=None so the caller records N/A."""
    if cache_system:
        # OpenRouter passes cache_control through to Anthropic-family models.
        for msg in messages:
            if msg["role"] == "system" and isinstance(msg["content"], str):
                msg["content"] = [{
                    "type": "text",
                    "text": msg["content"],
                    "cache_control": {"type": "ephemeral"},
                }]
    payload = {
        "model": model_id,
        "messages": messages,
        "temperature": defaults.get("temperature", 0.0),
        "max_tokens": defaults.get("max_tokens", 2048),
    }
    if defaults.get("seed") is not None:
        payload["seed"] = defaults["seed"]

    try:
        r = await client.post("/chat/completions", json=payload)
    except httpx.TimeoutException:
        log.warning("[%s] timeout", model_id)
        return CallResult(error="timeout")
    except httpx.HTTPError as e:
        log.warning("[%s] transport error: %s", model_id, e)
        return CallResult(error=f"transport:{e}")

    if r.status_code == 429:
        log.warning("[%s] 429 rate limited — returning None for this run", model_id)
        return CallResult(error="rate_limited")
    if r.status_code == 400 and cache_system and "prompt caching" in r.text.lower():
        # Self-correct: this model/provider rejected the cache_control passthrough.
        # Strip it and retry once without caching.
        log.warning("[%s] prompt caching unsupported — retrying without cache_control", model_id)
        for msg in messages:
            if msg["role"] == "system" and isinstance(msg["content"], list):
                msg["content"] = "".join(p.get("text", "") for p in msg["content"]
                                         if isinstance(p, dict))
        try:
            r = await client.post("/chat/completions", json=payload)
        except httpx.HTTPError as e:
            return CallResult(error=f"transport:{e}")
    if r.status_code == 429:
        log.warning("[%s] 429 rate limited (retry) — returning None", model_id)
        return CallResult(error="rate_limited")
    if r.status_code >= 400:
        log.warning("[%s] HTTP %s: %s", model_id, r.status_code, r.text[:200])
        return CallResult(error=f"http_{r.status_code}")

    data = r.json()
    choice = (data.get("choices") or [{}])[0]
    finish = choice.get("finish_reason") or choice.get("native_finish_reason")
    msg = choice.get("message", {}) or {}
    content = msg.get("content")
    if isinstance(content, list):  # some providers return content parts
        content = "".join(p.get("text", "") for p in content if isinstance(p, dict))

    usage = data.get("usage", {}) or {}
    in_tok = usage.get("prompt_tokens", 0) or 0
    out_tok = usage.get("completion_tokens", 0) or 0

    # Fable-style refusal: a well-formed 200 whose stop_reason signals refusal.
    refused = (
        finish in ("refusal", "content_filter")
        or (msg.get("refusal") is not None)
        or (isinstance(content, str) and content.strip().lower().startswith(REFUSAL_MARKERS))
    )
    if refused:
        log.warning("[%s] refusal (finish_reason=%s)", model_id, finish)
        return CallResult(refused=True, in_tokens=in_tok, out_tokens=out_tok)

    return CallResult(text=content, in_tokens=in_tok, out_tokens=out_tok)


# -------------------------------------------------------------------- benchmark
SYSTEM_PHILOLOGIST = (
    "You are a strict philologist working on the Dead Sea Scrolls. Do NOT normalize "
    "spelling variations. Preserve all scribal anomalies exactly as transcribed. When "
    "text is broken (lacuna), say so explicitly and never present a conjectural "
    "restoration as certain."
)


def scorer_messages(bench: dict, candidate: str, rubric: dict) -> list[dict]:
    rubric_txt = json.dumps(rubric, ensure_ascii=False, indent=2)
    system = (
        "You are an expert evaluator of Ancient Hebrew/Aramaic scholarship. Score the "
        "candidate answer against the ground truth using this rubric:\n" + rubric_txt
    )
    user = (
        f"TASK TYPE: {bench['task_type']}\n\nPROMPT GIVEN TO THE MODEL:\n{bench['prompt']}\n\n"
        f"GROUND TRUTH:\n{bench['ground_truth']}\n\nCANDIDATE ANSWER:\n{candidate}\n\n"
        "Return ONLY your integer score 0-100 inside a fenced markdown code block."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


@dataclass
class RunConfig:
    concurrency: int = 4
    dry_run: bool = False
    cost: bool = True


async def _mock_post(model_id: str, messages: list[dict]) -> CallResult:
    """Offline stand-in used by --dry-run and unit tests."""
    await asyncio.sleep(0)
    is_scoring = any("Return ONLY your integer score" in m["content"]
                     for m in messages if isinstance(m.get("content"), str))
    if "REFUSE" in model_id:
        return CallResult(refused=True)
    if is_scoring:
        return CallResult(text="```markdown\n87\n```", in_tokens=120, out_tokens=6)
    return CallResult(text=f"[mock answer from {model_id}]", in_tokens=200, out_tokens=40)


async def run(models_doc: dict, bench_doc: dict, cfg: RunConfig) -> pd.DataFrame:
    defaults = models_doc.get("defaults", {})
    targets = [m for m in models_doc["models"] if m.get("role") in ("target", "both")]
    scorers = [m for m in models_doc["models"] if m.get("scorer")]
    benches = [b for b in bench_doc["benchmarks"] if b.get("ground_truth")]
    skipped = [b["id"] for b in bench_doc["benchmarks"] if not b.get("ground_truth")]
    if skipped:
        log.info("Skipping %d benchmark(s) with no ground truth yet: %s", len(skipped), skipped)

    rubrics = bench_doc.get("rubrics", {})
    sem = asyncio.Semaphore(cfg.concurrency)
    run_log = RESULTS / f"run_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.jsonl"
    rows: list[dict] = []

    headers = {
        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY', '')}",
        "HTTP-Referer": os.getenv("OPENROUTER_APP_URL", ""),
        "X-Title": os.getenv("OPENROUTER_APP_TITLE", "DSS Benchmark"),
    }
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    timeout = httpx.Timeout(defaults.get("request_timeout_s", 120))

    async def guarded(model_id, messages, cache=False, client=None):
        async with sem:
            if cfg.dry_run:
                return await _mock_post(model_id, messages)
            return await call_model(client, model_id, messages, defaults, cache)

    async with httpx.AsyncClient(base_url=base_url, headers=headers, timeout=timeout) as client:
        def jlog(rec: dict):
            with run_log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        # 1) targets answer every benchmark
        answer_tasks = {}
        for b in benches:
            for t in targets:
                msgs = [
                    {"role": "system", "content": SYSTEM_PHILOLOGIST},
                    {"role": "user", "content": b["prompt"]},
                ]
                answer_tasks[(b["id"], t["id"])] = asyncio.create_task(
                    guarded(t["id"], msgs, client=client))
        await asyncio.gather(*answer_tasks.values())

        # 2) scorers grade every answer
        for b in benches:
            rubric = rubrics.get(b["task_type"], rubrics.get("translation", {}))
            for t in targets:
                res: CallResult = answer_tasks[(b["id"], t["id"])].result()
                row = {"benchmark": b["id"], "siglum": b.get("siglum", ""),
                       "task_type": b["task_type"], "model": t["label"]}
                if res.text is None:
                    row["answer_status"] = "REFUSED" if res.refused else (res.error or "failed")
                    for s in scorers:
                        row[f"score::{s['label']}"] = NA
                    jlog({"benchmark": b["id"], "model": t["id"], "status": row["answer_status"]})
                    rows.append(row)
                    continue

                row["answer_status"] = "ok"
                score_tasks = {}
                for s in scorers:
                    smsgs = scorer_messages(b, res.text, rubric)
                    score_tasks[s["id"]] = asyncio.create_task(
                        guarded(s["id"], smsgs, cache=s.get("cache_system", False), client=client))
                await asyncio.gather(*score_tasks.values())

                for s in scorers:
                    sres: CallResult = score_tasks[s["id"]].result()
                    score = parse_score(sres.text) if sres.text else None
                    # graceful N/A — never let None crash downstream indexing
                    row[f"score::{s['label']}"] = score if score is not None else NA
                    jlog({"benchmark": b["id"], "model": t["id"], "scorer": s["id"],
                          "raw": (sres.text or "")[:300], "parsed": score})
                rows.append(row)

    df = pd.DataFrame(rows)
    if cfg.cost:
        log.info("Run log: %s", run_log)
    return df


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Mean score per model across scorers, N/A-safe."""
    score_cols = [c for c in df.columns if c.startswith("score::")]
    tidy = df.copy()
    for c in score_cols:
        tidy[c] = pd.to_numeric(tidy[c].replace(NA, pd.NA), errors="coerce")
    agg = tidy.groupby("model")[score_cols].mean(numeric_only=True).round(1)
    return agg


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DSS LLM benchmarking pipeline")
    ap.add_argument("--dry-run", action="store_true", help="offline mock, no API calls")
    ap.add_argument("--validate-only", action="store_true", help="schema check then exit")
    ap.add_argument("--concurrency", type=int,
                    default=int(os.getenv("BENCH_CONCURRENCY", "4")))
    args = ap.parse_args(argv)

    try:
        models_doc, bench_doc = validate_inputs()
    except SchemaError as e:
        log.error("Schema validation failed: %s", e)
        return 2
    if args.validate_only:
        return 0

    cfg = RunConfig(concurrency=args.concurrency, dry_run=args.dry_run)
    df = asyncio.run(run(models_doc, bench_doc, cfg))
    if df.empty:
        log.warning("No rows produced.")
        return 0

    out_csv = RESULTS / f"results_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.csv"
    df.to_csv(out_csv, index=False)
    log.info("Wrote %s (%d rows)", out_csv, len(df))
    print("\n=== RESULTS ===")
    print(df.to_string(index=False))
    print("\n=== MEAN SCORE BY MODEL ===")
    print(summarize(df).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
