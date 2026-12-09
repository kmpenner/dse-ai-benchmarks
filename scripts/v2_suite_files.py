"""Suite-aware file selection for the editio-bench v2 / v2.1 chart builders.

v2 (benchmarks_v2.json, legacy judge panel) and v2.1 (benchmarks_v2_1.json,
terra + muse-spark -> sonnet panel) have different task IDs and judges, so a
chart must read exactly one suite. Before this module the builders globbed
`v2_*.csv` (which also matches `v2_1_*.csv`), stripped both prefixes into one
tag, and applied the v2 `normrescore` overrides to v2.1 runs of the same model.

    results/v2_<tag>_<date>.csv     -> suite v2
    results/v2_1_<tag>_<date>.csv   -> suite v2.1
    results/v2_normrescore_*.csv    -> single-task rescores of v2 runs
    results/v2_1_normrescore_*.csv  -> single-task rescores of v2.1 runs (none yet)
"""
import csv
import glob
import math
import os
import re

csv.field_size_limit(10**9)

_NOT_RUNS = re.compile(r"_det|normrescore|scoretest|deterministic")
# known duplicate: the 20261020b run supersedes this one (same model, same day)
_SHADOWED = ("mercury-3_none_20261020.csv",)


# Task IDs that exist in only one suite: v2 reasoning tasks end -k, v2.1 renamed them -r.
_V2_ONLY = {"v2-q175-layout-k", "v2-q175-transcribe-k", "v2-q175-reconcile-k", "v2-q175-normalize-k",
            "v2-q175-parse-k", "v2-q175-ner-k", "v2-q175-collate-k", "v2-q175-translate-k",
            "v2-q175-commentary-1_16-20-k", "v2-q175-commentary-1_21-24-k"}
_V21_ONLY = {t[:-2] + "-r" for t in _V2_ONLY}


def suite_of_rows(rows):
    """Suite from the task IDs a run actually contains, not from its filename.
    (v2_google__gemini-4-carbon_none_20261110.csv is named v2 but is a v2.1 run.)"""
    ids = {r["benchmark"] for r in rows}
    if ids & _V21_ONLY:
        return "v2.1"
    if ids & _V2_ONLY:
        return "v2"
    return None


def suite_files(results_dir, suite, verbose=True):
    """Run CSVs belonging to exactly one suite, one per tag.

    When two runs share a tag, an original beats a cache replay (majority
    answer_cached=True: same answers re-judged, not an independent measurement),
    then the newer date wins; every such choice is printed rather than left to
    glob order. A replay that is a model's only run is kept: re-running from
    cache is also how an interrupted sweep (402, crash) is completed."""
    by_tag = {}
    for f in sorted(glob.glob(os.path.join(results_dir, "v2_*.csv"))):
        b = os.path.basename(f)
        if _NOT_RUNS.search(b) or b.endswith(_SHADOWED):
            continue
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        if suite_of_rows(rows) != suite:
            continue
        replay = sum(r.get("answer_cached") == "True" for r in rows) > len(rows) / 2
        tag = run_tag(f)
        date = re.search(r"_(\d{8})b?\.csv$", b)
        key = (not replay, date.group(1) if date else "", b)
        if tag in by_tag:
            old = by_tag[tag]
            keep, drop = (f, old[1]) if key > old[0] else (old[1], f)
            if verbose:
                print(f"[{suite}] duplicate tag {tag}: keeping {os.path.basename(keep)}, "
                      f"dropping {os.path.basename(drop)}")
            if keep == old[1]:
                continue
        by_tag[tag] = (key, f)
    return sorted(v[1] for v in by_tag.values())


def suite_rescores(results_dir, suite, canon=lambda t: t):
    """(model, canonical task id) -> score, from that suite's rescore files only."""
    prefix = "v2_1_normrescore_" if suite == "v2.1" else "v2_normrescore_"
    resc = {}
    for f in sorted(glob.glob(os.path.join(results_dir, prefix + "*.csv"))):
        if suite == "v2" and os.path.basename(f).startswith("v2_1_"):
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            # "N/A" (unscored: failed answer, max_tokens exhaustion, no-vision
            # skip) registers NO override -- never coerce it to 0.0.
            try:
                resc[(r["model"], canon(r["benchmark"]))] = float(r["score_consensus"])
            except (TypeError, ValueError):
                continue
    return resc


def run_tag(path):
    """'v2_1_openai__gpt-6.2-sol_none_20261117.csv' -> 'openai/gpt-6.2-sol_none'."""
    b = os.path.basename(path)
    b = re.sub(r"^v2_1_|^v2_", "", b)
    b = re.sub(r"_\d{8}b?\.csv$", "", b)
    return b.replace("__", "/")


def out_name(v2_name, suite):
    """Keep the historical v2_* names for v2; v2.1 charts get a v2_1_ prefix."""
    return v2_name if suite == "v2" else "v2_1_" + v2_name[len("v2_"):]


def coverage_filter(files, resc, canon=lambda t: t, n_tasks=27, min_frac=0.9, verbose=True):
    """Keep only runs that scored at least `min_frac` of the suite's tasks (project rule: 90%).

    A row counts as scored when its score (after the suite's rescore overrides) is a real number,
    so N/A, blank and unparseable rows do not count. Dropped runs are printed, never averaged."""
    kept = []
    for f in files:
        try:
            rs = list(csv.DictReader(open(f, encoding="utf-8")))
        except Exception:
            continue
        scored = 0
        for r in rs:
            cid = canon(r["benchmark"])
            v = resc.get((r["model"], cid), r.get("score_consensus"))
            try:
                ok = v not in ("", None, "N/A") and not math.isnan(float(v))
            except (TypeError, ValueError):
                ok = False
            scored += ok
        if scored >= min_frac * n_tasks:
            kept.append(f)
        elif verbose:
            print(f"[coverage] dropped {os.path.basename(f)}: {scored}/{n_tasks} scored (gate {min_frac:.0%})")
    return kept
