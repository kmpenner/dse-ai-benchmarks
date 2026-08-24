#!/usr/bin/env python3
"""
Single-model benchmark runner (Penner SSHRC IDG).

Point this at ANY newly released model by passing its OpenRouter slug. The model
is run as the sole *target* across the full four-phase scholarly-edition workflow
benchmark (transcription, collation, translation, annotation — plus reading and
lacuna-handling), and graded by the scorer models already flagged in
config/models.json. Output is a per-task CSV plus a per-PHASE score summary, so a
new model can be dropped straight into the existing leaderboard.

Usage:
    python -m src.benchmark_model openai/gpt-5.5
    python -m src.benchmark_model anthropic/claude-fable-5 --label "Fable 5"
    python -m src.benchmark_model x-ai/grok-5 --phase transcription --phase collation
    python -m src.benchmark_model some/new-model --dry-run     # offline, no API/cost

Reproducibility, cost logging, graceful-failure and score-parsing behaviour are all
inherited from src.pipeline, so results are directly comparable to a full-slate run.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import datetime, timezone

import pandas as pd

from . import pipeline as P


def build_single_target_doc(base_doc: dict, slug: str, label: str | None) -> dict:
    """Return a models_doc whose only *target* is `slug`, keeping the scorer
    panel from config/models.json. If the slug is itself a configured scorer it
    is still added as the target and left in the scorer panel (self-scoring is
    allowed but reported transparently)."""
    # Demote scorers to role="scorer" so run() does NOT treat role="both" panel
    # members as targets — only `slug` answers; the panel only grades.
    scorers = [{**m, "role": "scorer"} for m in base_doc.get("models", []) if m.get("scorer")]
    if not scorers:
        raise P.SchemaError("config/models.json has no scorer models flagged.")
    target = {"id": slug, "label": label or slug, "role": "target", "scorer": False}
    return {"defaults": base_doc.get("defaults", {}), "models": [target, *scorers]}


def phase_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Mean score per workflow phase (task_type), averaged across scorers, N/A-safe."""
    score_cols = [c for c in df.columns if c.startswith("score::")]
    tidy = df.copy()
    for c in score_cols:
        tidy[c] = pd.to_numeric(tidy[c].replace(P.NA, pd.NA), errors="coerce")
    tidy["phase_mean"] = tidy[score_cols].mean(axis=1)
    per_phase = (
        tidy.groupby("task_type")["phase_mean"].agg(["mean", "count"]).round(1)
        .rename(columns={"mean": "mean_score", "count": "n_tasks"})
    )
    overall = pd.DataFrame(
        {"mean_score": [round(tidy["phase_mean"].mean(), 1)], "n_tasks": [len(tidy)]},
        index=["ALL_PHASES"],
    )
    return pd.concat([per_phase, overall])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Benchmark a single model (by OpenRouter slug) across the "
                    "four-phase scholarly-edition workflow.")
    ap.add_argument("slug", help="OpenRouter model slug, e.g. openai/gpt-5.5")
    ap.add_argument("--label", help="Human-readable label (default: the slug)")
    ap.add_argument("--phase", action="append", dest="phases", metavar="TASK_TYPE",
                    help="Restrict to one or more phases (task_type). Repeatable. "
                         "e.g. --phase transcription --phase collation")
    ap.add_argument("--dry-run", action="store_true", help="offline mock, no API calls")
    ap.add_argument("--validate-only", action="store_true", help="schema check then exit")
    ap.add_argument("--concurrency", type=int,
                    default=int(__import__("os").getenv("BENCH_CONCURRENCY", "4")))
    args = ap.parse_args(argv)

    try:
        base_doc, bench_doc = P.validate_inputs()
    except P.SchemaError as e:
        P.log.error("Schema validation failed: %s", e)
        return 2

    # Optional phase filter (task_type).
    if args.phases:
        wanted = set(args.phases)
        available = sorted({b["task_type"] for b in bench_doc["benchmarks"]})
        unknown = wanted - set(available)
        if unknown:
            P.log.error("Unknown phase(s) %s. Available: %s", sorted(unknown), available)
            return 2
        bench_doc = {**bench_doc,
                     "benchmarks": [b for b in bench_doc["benchmarks"]
                                    if b["task_type"] in wanted]}

    try:
        models_doc = build_single_target_doc(base_doc, args.slug, args.label)
    except P.SchemaError as e:
        P.log.error("%s", e)
        return 2

    scorer_labels = [m["label"] for m in models_doc["models"] if m.get("scorer")]
    P.log.info("Target: %s | scorers: %s", args.slug, ", ".join(scorer_labels))
    if args.validate_only:
        return 0

    cfg = P.RunConfig(concurrency=args.concurrency, dry_run=args.dry_run)
    df = asyncio.run(P.run(models_doc, bench_doc, cfg))
    if df.empty:
        P.log.warning("No rows produced (no benchmarks with ground truth for the "
                      "selected phase(s)?).")
        return 0

    stamp = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    safe_slug = args.slug.replace("/", "__")
    out_csv = P.RESULTS / f"model_{safe_slug}_{stamp}.csv"
    df.to_csv(out_csv, index=False)
    P.log.info("Wrote %s (%d rows)", out_csv, len(df))

    print("\n=== PER-TASK RESULTS ===")
    print(df.to_string(index=False))
    print("\n=== SCORE BY WORKFLOW PHASE ===")
    print(phase_summary(df).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
