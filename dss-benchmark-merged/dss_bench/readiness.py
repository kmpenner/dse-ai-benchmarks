"""Dataset readiness summaries for grant/HITL reporting."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from .metrics import has_usable_reference
from .phase_bench import load_benchmarks


def _load_passages(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln and not ln.startswith("//"):
                rows.append(json.loads(ln))
    return rows


def analyse_readiness(passages_path: Path, benchmarks_path: Path) -> dict:
    passages = _load_passages(passages_path)
    bench_doc = load_benchmarks(benchmarks_path)
    benchmarks = bench_doc["benchmarks"]

    passage_langs = Counter(p.get("language", "?") for p in passages)
    usable_refs = [
        p for p in passages
        if has_usable_reference(p.get("reference", ""), p.get("reference_source"))
    ]
    placeholder_refs = [p for p in passages if p not in usable_refs]

    by_phase = defaultdict(lambda: {"runnable": 0, "needs_work": 0, "statuses": Counter()})
    for b in benchmarks:
        phase = b.get("task_type", "?")
        status = b.get("verification_status") or (
            "RUNNABLE" if b.get("ground_truth") else "NEEDS_GT"
        )
        by_phase[phase]["statuses"][status] += 1
        if b.get("ground_truth"):
            by_phase[phase]["runnable"] += 1
        else:
            by_phase[phase]["needs_work"] += 1

    phase_rows = []
    for phase, data in sorted(by_phase.items()):
        phase_rows.append({
            "phase": phase,
            "runnable": data["runnable"],
            "needs_work": data["needs_work"],
            "statuses": dict(sorted(data["statuses"].items())),
        })

    return {
        "translation_track": {
            "passages": len(passages),
            "languages": dict(sorted(passage_langs.items())),
            "usable_reference_count": len(usable_refs),
            "placeholder_reference_count": len(placeholder_refs),
            "placeholder_reference_ids": [p["id"] for p in placeholder_refs],
        },
        "phase_track": {
            "benchmarks": len(benchmarks),
            "by_phase": phase_rows,
            "needs_ground_truth_ids": [
                b["id"] for b in benchmarks if not b.get("ground_truth")
            ],
        },
    }


def to_markdown(result: dict) -> str:
    tt = result["translation_track"]
    pt = result["phase_track"]
    lines = ["# dss-bench Readiness\n"]
    lines.append("## Translation Track\n")
    lines.append(f"- Passages: {tt['passages']}")
    lines.append(f"- Languages: {tt['languages']}")
    lines.append(f"- Usable reference translations: {tt['usable_reference_count']}")
    lines.append(f"- Placeholder references: {tt['placeholder_reference_count']}")
    if tt["placeholder_reference_ids"]:
        lines.append(
            "- Reference work remaining: "
            + ", ".join(f"`{pid}`" for pid in tt["placeholder_reference_ids"])
        )
    lines.append("\n## Phase Track\n")
    lines.append(f"- Benchmark tasks: {pt['benchmarks']}")
    lines.append("\n| Phase | Runnable | Needs work | Verification statuses |")
    lines.append("|---|---:|---:|---|")
    for row in pt["by_phase"]:
        statuses = ", ".join(f"{k}: {v}" for k, v in row["statuses"].items())
        lines.append(
            f"| {row['phase']} | {row['runnable']} | "
            f"{row['needs_work']} | {statuses} |"
        )
    if pt["needs_ground_truth_ids"]:
        lines.append(
            "\nGround-truth work remaining: "
            + ", ".join(f"`{bid}`" for bid in pt["needs_ground_truth_ids"])
        )
    return "\n".join(lines) + "\n"
