#!/usr/bin/env python3
"""Point the clean-sweep JSON at the 2026-12-15 Latin re-judge CSVs and
recompute those entries with fold_sweep.summarize (the sanctioned fold
math — mean score_consensus over scored rows, N/A-safe; answer + judge
costs; answer latency). Backs up the sweep JSON first (.bak-20261215).

Run after scripts/rejudge_latin.py --all completes:
  .venv/bin/python scripts/apply_rejudge_fold.py
Then rebuild in order: scripts/score_visual_cer.py ->
scripts/build_clean_suite_report.py -> scripts/build_per_task_pareto.py
(repo-root venv for the latter two).
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EB = ROOT / "editio-bench"
SWEEP = EB / "resac2026_clean_sweep.json"
REJUDGE_DIR = EB / "results/rejudge20261215"
FOLD_SWEEP = Path.home() / ".hermes/skills/idg-project/scripts/fold_sweep.py"


def load_summarize():
    if not FOLD_SWEEP.exists():
        sys.exit(f"fold_sweep.py not found at {FOLD_SWEEP} — "
                 "install/load the idg-project skill; refusing to hand-roll fold math.")
    spec = importlib.util.spec_from_file_location("fold_sweep", FOLD_SWEEP)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.summarize


def main():
    summarize = load_summarize()
    data = json.loads(SWEEP.read_text(encoding="utf-8"))
    backup = str(SWEEP) + ".bak-20261215"
    shutil.copy2(SWEEP, backup)
    replaced, missing = [], []
    for key, entry in list(data.items()):
        if not isinstance(entry, dict) or "csv" not in entry:
            continue
        src_name = Path(entry["csv"]).name
        if src_name.endswith("_rejudged20261215.csv"):
            continue
        cand = REJUDGE_DIR / src_name.replace(".csv", "_rejudged20261215.csv")
        if not cand.exists():
            missing.append((key, str(cand)))
            continue
        new = summarize(str(cand), entry["model"], entry["effort"])
        if new is None:
            sys.exit(f"REFUSING: rejudged CSV has 0 scored rows for {key}: {cand}")
        print(f"{key}: quality {entry.get('quality')}->{new['quality']} "
              f"cost ${entry.get('total_cost_usd')}->${new['total_cost_usd']} "
              f"n_scored {entry.get('n_scored')}->{new['n_scored']}")
        data[key] = new
        replaced.append(key)
    with open(SWEEP, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"backup: {backup}")
    print(f"replaced {len(replaced)} entries; missing rejudge CSVs: {len(missing)}")
    for k, p in missing:
        print(f"  MISSING {k}: {p}")


if __name__ == "__main__":
    main()
