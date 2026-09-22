"""Clean, uniform re-run of the whole candidate roster, replacing the
patchwork master sheet (three eras of scripts, three judge panels, a
transcription column that never saw an image, cost/latency permanently
missing the image tasks) with one dataset produced by one pipeline.

Algorithm (per Ken, 2026-09-07):
  Round 0: every model in ROSTER at the lowest reasoning effort ("none").
  Then repeat: for every model config on EITHER the quality-vs-cost or the
  quality-vs-latency Pareto frontier (computed over every row collected so
  far, across all models and efforts), escalate that model one rung up the
  ladder (none -> low -> high) and run it there too, UNLESS it's already at
  "high" (max, no further escalation). Recompute the frontiers with the new
  rows included; any model whose new point is itself on a frontier escalates
  again. Stops when a round produces no newly-qualifying escalation or every
  frontier model has reached "high".

Quality for a model+effort config = mean of score_consensus (tiebreak-
resolved where the two-scorer panel disagreed by >10pts, see phase_bench.
_consensus_score) across the 13 tasks in the CURRENT data/benchmarks.json --
no legacy "T:" text-only variant anywhere; that column in the old sheet was
the same image-bearing task run with no image; see git log for the audit.

Resumable: checkpoints every (model, effort) result to OUT_JSON as it
completes, and skips anything already recorded there on restart.
"""
import asyncio
import json
import sys
from pathlib import Path

import httpx
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from editio_bench.phase_bench import run_phase_bench, load_benchmarks
from editio_bench.runner import load_config

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "resac2026_clean_sweep.json"
RUNGS = ["none", "low", "high"]
MODEL_CONCURRENCY = 5  # top-level models run in parallel; each has its own
                        # internal per-task concurrency from config.yaml


# config.yaml's candidate_models was never actually the complete roster of
# models this project has benchmarked -- several were added over time only
# via one-off scratch scripts (archive/legacy_scratch_scripts/run_new_
# models.py etc.) that ran them and hand-merged results into the old master
# CSV without ever adding them here. Found 2026-09-07 by diffing every
# model slug that appears anywhere under resac2026/*.csv|*.json against
# this list -- these five are genuine gaps in the 0-100 rubric methodology
# (not the retired CER/WER track: moonshotai/kimi-k3 and xiaomi/mimo-v2.5
# only ever appear in hitl_evaluations_q11.csv, a different metric on a
# different scale, out of scope here).
EXTRA_MODELS = [
    "google/gemini-3.8-flash",     # also a phase_scorer; self-eval is fine (graded vs ground truth)
    "meta/muse-spark-1.3",
    "anthropic/claude-fable-5.1",
    "qwen/qwen3.8-27b",
    "google/gemma-4-31b-it",       # paid, distinct from the already-covered :free endpoint
    "google/gemini-3.5-flash-lite",  # latest flash-lite on OpenRouter as of 2026-09-07;
                                      # requested explicitly, wasn't in any prior roster
    "moonshotai/kimi-k3",   # only prior data is under the retired CER/WER track
    "xiaomi/mimo-v2.5",     # (hitl_evaluations_q11.csv) -- fresh 0-100 run here, not a port
    "openrouter/fusion",    # panel = gemini-2.5-flash + gemini-3.8-flash + minimax-m3
                            # (vision-capable), judge = deepseek-v4-flash (text-only) --
                            # config lives in phase_bench.FUSION_PLUGIN_CONFIG. Requested
                            # 2026-09-07 to see whether a cheap panel + judge can beat any
                            # single frontier model's quality for a fraction of its cost.
    "openai/gpt-6-sol",     # requested 2026-09-22
    "openai/gpt-6-luna",    # requested 2026-09-22
]

# reasoning_effort is meaningless for the fusion meta-endpoint (see
# phase_bench.FUSION_MODEL) -- there's no "target model" for the escalation
# ladder to turn a knob on. Run it once at "none" and never escalate it, so
# it doesn't pay for three identical panel+judge passes.
NO_ESCALATE_MODELS = {"openrouter/fusion"}


def load_roster() -> list[str]:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    roster = list(cfg["candidate_models"])
    if "openai/gpt-6-astra" not in roster:
        roster.append("openai/gpt-6-astra")  # explicitly requested this session
    for m in EXTRA_MODELS:
        if m not in roster:
            roster.append(m)
    return roster


def load_checkpoint() -> dict:
    if OUT_JSON.exists():
        return json.loads(OUT_JSON.read_text())
    return {}


def save_checkpoint(data: dict) -> None:
    OUT_JSON.write_text(json.dumps(data, indent=2))


def summarize(rows: list[dict]) -> dict:
    """One config's rows (13 tasks) -> quality/cost/latency summary."""
    scored = [r for r in rows if isinstance(r.get("score_consensus"), (int, float))]
    quality = round(sum(r["score_consensus"] for r in scored) / len(scored), 2) if scored else None
    total_cost = sum(r.get("answer_cost_usd", 0.0) or 0.0 for r in rows)
    total_cost += sum(v for r in rows for k, v in r.items()
                       if k.startswith("score_cost_usd::") and isinstance(v, (int, float)))
    total_latency = sum(r.get("answer_latency_s", 0.0) or 0.0 for r in rows)
    n = len(rows) or 1
    return {
        "quality": quality, "n_scored": len(scored), "n_tasks": len(rows),
        "total_cost_usd": round(total_cost, 4), "avg_cost_usd": round(total_cost / n, 5),
        "total_latency_s": round(total_latency, 1), "avg_latency_s": round(total_latency / n, 2),
    }


def pareto_front(points: list[tuple[str, float, float]]) -> set[str]:
    """points: (key, quality[higher better], resource[lower better]).
    Returns the keys that are not strictly dominated (someone else has
    quality >= and resource <= with at least one strict)."""
    front = set()
    for i, (k, q, r) in enumerate(points):
        dominated = any(
            j != i and q2 >= q and r2 <= r and (q2 > q or r2 < r)
            for j, (k2, q2, r2) in enumerate(points)
        )
        if not dominated:
            front.add(k)
    return front


async def run_one(model: str, effort: str, cfg: dict, benchmarks_path: Path,
                   sem: asyncio.Semaphore, checkpoint: dict) -> None:
    key = f"{model} ({effort})"
    if key in checkpoint:
        print(f"[skip] {key} already recorded")
        return
    async with sem:
        print(f"=== running {key} ===")
        out_csv = ROOT / "results" / f"phase_{model.replace('/', '__')}_{effort}_sweep.csv"
        try:
            rows = await run_phase_bench(
                benchmarks_path=benchmarks_path, out_csv=out_csv,
                targets=[model], scorers=cfg.get("phase_scorers"),
                concurrency=cfg.get("concurrency", 4),
                temperature=cfg.get("temperature", 0.0),
                max_tokens=cfg.get("max_tokens", 2048),
                cache_path=Path(cfg.get("cache_path", ".editio_cache.sqlite")),
                tiebreaker_scorer=cfg.get("phase_tiebreaker_scorer") or cfg.get("judge_model"),
                reasoning_effort=effort,
            )
        except Exception as e:
            print(f"  ERROR running {key}: {e}")
            checkpoint[key] = {"error": str(e)}
            save_checkpoint(checkpoint)
            return
        summary = summarize(rows)
        checkpoint[key] = {"model": model, "effort": effort, "csv": str(out_csv), **summary}
        save_checkpoint(checkpoint)
        print(f"  {key}: quality={summary['quality']} cost=${summary['total_cost_usd']} "
              f"latency={summary['total_latency_s']}s ({summary['n_scored']}/{summary['n_tasks']} scored)")


async def run_round(models_efforts: list[tuple[str, str]], cfg, benchmarks_path, checkpoint):
    sem = asyncio.Semaphore(MODEL_CONCURRENCY)
    await asyncio.gather(*[
        run_one(m, e, cfg, benchmarks_path, sem, checkpoint) for m, e in models_efforts
    ])


def next_rung(effort: str) -> str | None:
    i = RUNGS.index(effort)
    return RUNGS[i + 1] if i + 1 < len(RUNGS) else None


def current_frontier_keys(checkpoint: dict) -> set[str]:
    valid = {k: v for k, v in checkpoint.items() if v.get("quality") is not None}
    cost_pts = [(k, v["quality"], v["total_cost_usd"]) for k, v in valid.items()]
    lat_pts = [(k, v["quality"], v["total_latency_s"]) for k, v in valid.items()]
    return pareto_front(cost_pts) | pareto_front(lat_pts)


async def main():
    roster = load_roster()
    cfg = load_config(ROOT / "config.yaml")
    benchmarks_path = ROOT / "data" / "benchmarks.json"
    checkpoint = load_checkpoint()

    print(f"Roster: {len(roster)} models. Round 0 @ 'none' effort.")
    round0 = [(m, "none") for m in roster]
    await run_round(round0, cfg, benchmarks_path, checkpoint)

    already_escalated = set()  # (model, from_effort) pairs we've already acted on
    round_num = 1
    while True:
        frontier = current_frontier_keys(checkpoint)
        to_escalate = []
        for key in frontier:
            entry = checkpoint.get(key, {})
            model, effort = entry.get("model"), entry.get("effort")
            if not model or (model, effort) in already_escalated or model in NO_ESCALATE_MODELS:
                continue
            nxt = next_rung(effort)
            if nxt is None:
                continue
            already_escalated.add((model, effort))
            to_escalate.append((model, nxt))
        if not to_escalate:
            print(f"\nConverged after {round_num - 1} escalation round(s). "
                  f"Final frontier: {sorted(frontier)}")
            break
        print(f"\n--- Escalation round {round_num}: {to_escalate} ---")
        await run_round(to_escalate, cfg, benchmarks_path, checkpoint)
        round_num += 1

    print(f"\nDone. {len(checkpoint)} (model, effort) configs recorded in {OUT_JSON}")


if __name__ == "__main__":
    asyncio.run(main())
