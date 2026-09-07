# Superseded: the 16-task master suite

Everything here is superseded by `resac2026/clean_suite_master.csv` and
`resac2026/clean_chart_*.png` (built by `scripts/build_clean_suite_report.py`
from `editio-bench/resac2026_clean_sweep.json`). Kept for reference only —
do not cite these numbers.

## Why this was retired (2026-09-07)

Investigating why `claude-opus-4.7 (high)` cost less than `(low)` despite
being slower surfaced that this whole suite's comparisons were not
apples-to-apples, in several compounding ways:

1. **The `T:` "transcription" columns never measured what they claimed.**
   `run_new_models.py` called the transcription task's answer function
   without an `image_path` — silently omitting the manuscript image on a
   prompt that says "examine the provided image." Every `T:` score in
   `dss_benchmark_*.csv` is a model reciting from the published critical
   edition it was trained on, not reading anything. This affected every
   model that has a `T:` value, not a handful.

2. **Cost and latency permanently excluded the three real image tasks.**
   `run_visual_all_35_models.py` (which produced the `V:` columns using
   real images) computed its own cost and latency internally but never
   wrote them to disk — that data is gone. Verified: `Total Cost` and
   `Total Latency` are byte-identical before and after the `V:` columns
   were merged in, for all 35 models checked.

3. **The judge panel changed at least three times** (Grok-4.6+Minimax-M3 →
   Minimax-M3+DeepSeek-v4-flash → Minimax-M3+Gemini-3.8-Flash) without any
   row recording which panel scored it, and — worse — reasoning-effort
   variant rows (`(low)`/`(high)`/`(none)`) silently copied the base row's
   `V:` score into every variant, so a "(low)" and "(high)" row often
   showed identical visual-transcription scores despite genuinely different
   runs existing.

4. `config.yaml`'s `candidate_models` was never the complete roster either —
   several models (`muse-spark-1.3`, `gemini-3.8-flash`, `claude-fable-5.1`,
   `qwen3.8-27b`, the paid `gemma-4-31b-it`) have real data here but were
   added only through one-off scripts, several of which are archived in
   this same directory (`add_astra_to_master_suite.py`,
   `synthesize_reasoning_variants_into_suite.py`, `run_visual_all_35_models.py`,
   `rerun_visual_by_effort.py`, `retro_tiebreak.py`, etc.) that hand-merged
   results into the CSV without ever updating the declared config.

## The replacement

`editio-bench/scripts_local/adaptive_pareto_sweep.py` re-runs the full
roster through one pipeline: real images on every transcription task, one
consistent judge panel (minimax-m3 + gemini-3.8-flash, deepseek-v4-flash as
a tiebreak on >10-point scorer disagreement — see
`editio_bench.phase_bench._consensus_score`), real per-task cost and
latency capture, and an explicit `--reasoning {none,low,high}` control on
`editio-bench phase` instead of a fixed default with no override. It starts
every model at the lowest reasoning effort, then escalates one rung at a
time only the models that land on a quality-vs-cost or quality-vs-latency
Pareto frontier, converging when no frontier model has further room to
climb. `scripts/build_clean_suite_report.py` turns the resulting checkpoint
into the master CSV and charts.

There is no `T:`-equivalent column in the replacement: the retired task
variant (transcription with no image) doesn't exist in the current
`data/benchmarks.json` and was never a real measurement to begin with.

Two files that are *not* superseded and were deliberately left where they
are: `resac2026/hitl_comprehensive_audit.csv` / `hitl_evaluations_q11.csv`
(a separate, still-valid human-in-the-loop audit trail) and
`resac2026/PROVENANCE.md` / `greek_gt_decision_memo.md` (ground-truth
provenance for the corpus, unrelated to which model-comparison methodology
is current).
