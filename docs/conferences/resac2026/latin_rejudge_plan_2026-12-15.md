# Latin re-judge plan (2026-12-15) — prepared, not run

Status: **waiting on Ken's OK to spend.** Everything below is ready to
execute; nothing paid has been run. NEXT.md track: "Re-judge clean-suite
C: Latin and V: Latin (paid, ~$5–15; needs Ken's OK)".

## What changed in the Latin ground truth

`editio-bench/data/benchmarks.json` (worktree) now carries the corrected
Latin GT from the 2026-12-15 f.3v audit:

- `trans-latin-vatlat629-f3v`: diplomatic lines rewritten in scribal forms
  (no parenthesised alternates), `nuncupat̄` → `nuncupatꝰ`; the rubric note
  now reads "'Hic enim' is a misreading" (was: both acceptable).
- `coll-latin-vatlat629-isidore`: prompt and GT corrected — V reads **Ille**
  enim, agreeing with Chaparro Gómez (an earlier version reported "Hic").

## V: Latin (visual CER) — free, and unchanged

Recomputed as a preview 2026-12-15 (`scripts/score_visual_cer.py` against
the corrected GT, output compared in scratch, original CSV restored):
**0 of 104 Latin rows change**, in both `cer` and `cer_strict`. The loose
Latin stream already folds the corrected variants, so the GT correction
does not move the deterministic visual CER at recorded precision.

Side effect of the same rebuild: the new Greek look-alike fold in
`greek_stream` moves **12 Greek rows** (of 104), mostly improvements where
models wrote Latin/Cyrillic/Coptic homoglyphs in Greek words, e.g.
`meta-llama/llama-4-maverick (none)` 0.576 → 0.392,
`elorian/glimpse (none)` 0.160 → 0.088, `xiaomi/mimo-v2.6-pro-ultraspeed (none)`
0.120 → 0.040; one small regression (`…ultraspeed (low)` 0.120 → 0.136).
When V columns are next rebuilt for real, these Greek cells change with
them — document in PROVENANCE as a fold-rule change, not a GT change.

## C: Latin (judge scores) — the paid step

Mechanism (phase CLI replay): for each included config, re-run

```
cd editio-bench
python -m editio_bench.cli phase --config <cfg> --model <slug> \
  --reasoning <effort> --out results/rejudge_<slug>_<effort>_20261215.csv
```

- Answers replay from the sqlite cache (no target-model cost) **except**
  `coll-latin-vatlat629-isidore`, whose prompt changed one word
  (Hic → Ille): that one answer per config is regenerated.
- Judge calls bill only where the scorer message changed (GT/prompt) —
  i.e. the 4 Latin tasks. Non-Latin judge results are cache hits.
- Scope: 83 included configs (`clean_suite_master.csv`) × 4 Latin tasks =
  332 judge tasks. Historical judge cost summed over those same cells in
  the existing CSVs: **$3.38**. Expected bill ≈ $3–8 including the
  regenerated coll answers — inside NEXT.md's $5–15 planning figure.
- Runtime is the real cost: ~1–3 min/config sequential ≈ 2–4 h. Run
  per-model cache copies (`cache_path` per config) if parallelising;
  never share one sqlite across concurrent runs.

## After the OK + run (sequence, do not reorder)

1. Snapshot `editio-bench/resac2026_clean_sweep.json` (fold script backs
   up) and the current master CSV/charts.
2. Fold re-judged configs (results CSVs replace the Latin cells; use
   `scripts/fold_sweep.py` conventions from the idg-project skill — do not
   hand-recompute quality/cost).
3. Rebuild in order: `scripts/score_visual_cer.py` → `build_clean_suite_report.py`
   (writes `included`) → `build_per_task_pareto.py`. Read the exclusion
   list before reporting.
4. Register new C: Latin figures in `resac2026/PROVENANCE.md` (and mirror
   to `docs/conferences/resac2026/`), mark superseded cells CORRECTED with
   the 2026-12-15 audit as source; LEDGER §6 entry.
5. Revise `resac2026/findings_latin_isidore.md` and the RESAC paper Latin
   numbers from the rebuilt master CSV only (trace every number to a
   scored/re-judged file per the project prime directive).
6. Visual check of regenerated charts before any number leaves chat.
