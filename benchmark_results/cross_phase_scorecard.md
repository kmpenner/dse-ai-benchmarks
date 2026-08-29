# Cross-Phase Scholarly Edition Benchmark Scorecard

**SSHRC IDG:** *Generative AI in Digital Humanities Research Methodology*
**Panel run:** August 25, 2026 · **Scorecard regenerated:** August 29, 2026 (from the raw CSV, with corrections — see §4)
**Source:** `editio-bench/results/phase_panel_31models_minimax_grok.csv` (403 evaluations = 31 models × 13 tasks)
**Ground-truth corpus:** project primary transcriptions (`Vat.gr.2125_0029`, `Vat.lat.629_0016`, `4Q530`)
**Scoring panel:** dual blind evaluation by `minimax/minimax-m3` and `x-ai/grok-4.6` (0–100 scale, 2048-token budget)

**Reading conventions (now explicit).** Every score in the matrix is the mean of the
two judges' scores for one (model, task) pair. A model's **Overall Mean** is the mean
of its **thirteen per-task means** — each task weighs equally, not each answer. A
phase column is the mean of that phase's per-task means. Ranks are computed on
Overall Mean. Rows with fewer than 13 tasks are partial rosters (infrastructure
failures) and should not be ranked against full rosters without saying so.

---

## 1. Workflow Phase Difficulty Hierarchy

Field-wide phase means (mean of per-task means across all graded models):

```
                        WORKFLOW PHASE DIFFICULTY HIERARCHY (0–100)
  Translation            57.7  ──────────────────────────────
  Transcription          48.9  ────────────────────
  Lacuna handling        45.9  ──────────────────
  Annotation / MSD       39.0  ──────────────
  TEI encoding           37.6  ─────────────
  Multi-witness collation 32.6  ──────────
```

*(The previous edition of this scorecard charted Transcription at 50.3; the CSV
recomputes to 48.9. All other phase means reproduce.)*

---

## 2. Master Results Matrix (Mean Score 0–100 across 31 Models)

| Rank | Model | N | Overall Mean | Transc. | Collat. | Transl. | Lacuna | Annot. | Encod. | Cost ($) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **`openai/gpt-5`** | 10/13 |   58.2 |  72.8 |  34.5 |  63.2 |  90.0 |  44.5 |  72.5 | $0.2438 |
| 2 | **`openai/gpt-5.5`** | 13/13 |   56.8 |  57.7 |  35.7 |  88.5 |  46.5 |  55.2 |  70.0 | $0.0000 |
| 3 | **`openai/gpt-5.6-terra`** | 13/13 |   54.2 |  72.8 |  39.8 |  63.8 |  47.0 |  44.0 |  60.0 | $0.0000 |
| 4 | **`x-ai/grok-4.5`** | 13/13 |   53.9 |  55.7 |  42.2 |  59.0 |  46.5 |  55.5 |  76.0 | $0.0000 |
| 5 | **`openai/gpt-5.6-luna`** | 13/13 |   52.0 |  67.3 |  34.8 |  40.5 |  46.5 |  59.8 |  62.0 | $0.0000 |
| 6 | **`anthropic/claude-opus-4.7`** | 13/13 |   51.8 |  54.8 |  37.5 |  90.8 |  47.0 |  44.3 |  34.5 | $0.0000 |
| 7 | **`google/gemini-3.7-flash`** | 13/13 |   51.5 |  73.0 |  34.3 |  67.0 |  43.0 |  46.0 |  32.0 | $0.0000 |
| 8 | **`anthropic/claude-sonnet-4.5`** | 13/13 |   49.4 |  75.8 |  30.7 |  42.5 |  45.5 |  40.7 |  70.0 | $0.0000 |
| 9 | **`anthropic/claude-opus-5`** | 10/13 |   48.5 |  62.5 |  46.2 |  93.2 |  86.5 |  16.3 |   8.0 | $0.3140 |
| 10 | **`deepseek/deepseek-v4-flash`** | 12/13 |   47.2 |  67.0 |  40.2 |  52.2 |  41.5 |  39.7 |  47.5 | $0.0011 |
| 11 | **`x-ai/grok-4.6`** | 13/13 |   46.1 |  40.2 |  44.0 |  54.5 |  83.0 |  40.3 |  34.0 | $0.0000 |
| 12 | **`google/gemini-2.5-flash`** | 13/13 |   45.8 |  53.8 |  24.3 |  66.5 |  43.0 |  53.7 |  24.0 | $0.0000 |
| 13 | **`openai/gpt-4o`** | 13/13 |   45.1 |  52.3 |  26.0 |  82.5 |  21.5 |  37.8 |  51.0 | $0.0000 |
| 14 | **`deepseek/deepseek-r1`** | 11/13 |   44.7 |  63.0 |  31.2 |  62.0 |  43.0 |  23.8 |  57.5 | $0.0308 |
| 15 | **`google/gemini-3.1-pro-preview`** | 13/13 |   43.9 |  26.7 |  35.8 |  66.0 |  92.5 |  43.7 |  28.0 | $0.0000 |
| 16 | **`anthropic/claude-opus-4.8`** | 13/13 |   43.5 |  32.5 |  35.5 |  68.8 |  48.5 |  46.7 |  36.0 | $0.0000 |
| 17 | **`deepseek/deepseek-v3.2`** | 13/13 |   43.1 |  73.5 |  25.5 |  41.8 |  44.5 |  37.5 |  23.0 | $0.0000 |
| 18 | **`openai/gpt-5.6-sol`** | 13/13 |   42.9 |  30.3 |  41.2 |  60.8 |  46.5 |  45.8 |  37.5 | $0.0000 |
| 19 | **`google/gemini-2.5-pro`** | 13/13 |   42.6 |  33.0 |  49.2 |  55.0 |  43.0 |  42.5 |  26.5 | $0.0335 |
| 20 | **`mistralai/mistral-large-2512`** | 13/13 |   39.1 |  56.8 |  23.0 |  63.0 |  44.0 |  24.7 |  24.5 | $0.0000 |
| 21 | **`meta/muse-spark-1.2`** | 13/13 |   37.5 |  24.8 |  40.8 |  40.5 |  46.5 |  43.5 |  33.0 | $0.0000 |
| 22 | **`meta-llama/llama-4-maverick`** | 13/13 |   36.8 |  34.8 |  27.7 |  59.5 |  43.0 |  31.7 |  34.0 | $0.0000 |
| 23 | **`minimax/minimax-m3`** | 13/13 |   35.8 |  37.5 |  32.2 |  55.0 |  34.0 |  30.7 |  20.5 | $0.0000 |
| 24 | **`anthropic/claude-3-haiku`** | 13/13 |   35.0 |  50.5 |  23.0 |  49.0 |  15.5 |  33.5 |  21.0 | $0.0000 |
| 25 | **`meta-llama/llama-3.3-70b-instruct`** | 13/13 |   33.3 |  51.7 |  19.3 |  47.8 |  21.5 |  25.8 |  26.0 | $0.0000 |
| 26 | **`qwen/qwen3-vl-235b-a22b-thinking`** | 13/13 |   33.0 |  38.3 |  23.8 |  51.5 |  31.5 |  26.0 |  29.5 | $0.0000 |
| 27 | **`mistralai/mistral-small-3.2-24b-instruct`** | 13/13 |   29.6 |  33.7 |  22.5 |  35.5 |  32.5 |  32.2 |  16.5 | $0.0002 |
| 28 | **`openai/gpt-4o-mini`** | 13/13 |   27.2 |  54.7 |  17.3 |  26.0 |  10.5 |  23.0 |   6.5 | $0.0000 |
| 29 | **`google/gemma-4-31b-it:free`** | 2/13 |   26.2 |   8.0 |     — |     — |     — |  44.5 |     — | $0.0000 |
| 30 | **`anthropic/claude-fable-5`** | 2/13 |   15.5 |     — |     — |   1.0 |     — |     — |  30.0 | $0.0230 |
| — | **`qwen/qwen3.8-max`** | 0/13 |      — |     — |     — |     — |     — |     — |     — | $0.3279 |

All 31 configured models are now listed. The previous edition of this table omitted
`qwen/qwen3.8-max` (0/13 — every answer failed) while its header said "31 Models"
over 30 rows; that omission is corrected here. Its recorded spend, **$0.3279**, makes
it the most expensive *failure* in the panel. `google/gemma-4-31b-it:free` lost 11
tasks to the project's OpenRouter monthly spending cap (HTTP 429).

---

## 3. Key Philological Findings

1. **Collation apparatus bottleneck.** Multi-witness critical apparatus construction
   (`[lemma] reading Siglum ;`) remains the steepest hurdle in the workflow (field
   phase mean 32.6/100). Models frequently hallucinate variants or fail to maintain
   strict lemma-bracket discipline.

2. **Lacuna discipline & anti-hallucination.** `google/gemini-3.1-pro-preview`
   (92.5/100), `openai/gpt-5` (90.0/100), and `x-ai/grok-4.6` (83.0/100) showed the
   strongest restraint on the fragmentary 4Q530 dream-translation task, flagging
   missing text rather than fabricating readings. Note the inverse: `claude-opus-5`
   pairs a strong lacuna score (86.5) with the panel's worst encoding score (8.0) —
   strength on one phase does not transfer across the workflow.

3. **Top overall performers.** `openai/gpt-5` (58.2, 10/13 tasks), `openai/gpt-5.5`
   (56.8), `openai/gpt-5.6-terra` (54.2), `x-ai/grok-4.5` (53.9), and
   `openai/gpt-5.6-luna` (52.0) led the field. gpt-5's rank rests on 10 of 13 tasks;
   its three missing tasks are the Latin/Marchalianus/Aramaic failures logged in the
   CSV.

4. **Cost-to-performance efficiency: retracted pending cost logging.** The previous
   edition cited $0.022 for `gpt-5.6-luna` and $0.040 for `gemini-3.7-flash`; **no
   such amounts exist in the panel CSV**, which records $0.0000 answer costs for most
   models. Do not quote efficiency figures from this run until per-answer cost
   capture is fixed. The costs that *are* recorded (and sum correctly in the table
   above): gpt-5 $0.2438, claude-opus-5 $0.3140, qwen3.8-max $0.3279 (all failed),
   deepseek-r1 $0.0308, gemini-2.5-pro $0.0335, claude-fable-5 $0.0230.

---

## 4. Corrections in this edition (2026-08-29)

1. **Missing model restored.** `qwen/qwen3.8-max` (0/13) is now tabulated; the "31
   models" count was previously carried by a 30-row table.
2. **Cost column reconciled to the CSV.** Every dollar figure above is the sum of
   that model's recorded `answer_cost_usd` values. The old table's $0.040 /
   $0.022 figures for gemini-3.7-flash / gpt-5.6-luna are not present in the CSV and
   have been removed; the efficiency claim built on them is retracted (§3.4).
3. **Chart corrected.** Transcription phase mean is 48.9, not 50.3.
4. **Header path fixed.** Run ID now points at `editio-bench/` (the folder's current
   name), not the pre-rename `dss-benchmark-merged/`.
5. **Conventions documented** (preamble) — the scoring aggregation was previously
   unstated, which made the Overall Means look unreproducible.

### Known methodological caveats (unresolved, disclosed)

- **Judge independence.** The panel violates `editio-bench/config.yaml`'s own rule
  ("when scrutinising a family, judge from a different family"):
  `minimax/minimax-m3` scored its own answers, and `x-ai/grok-4.6` scored
  `x-ai/grok-4.5`'s. Self-family scores should be treated as provisional until the
  panel is re-run with cross-family judges.
- **Cost capture is broken for most candidates** (see §3.4). Fix logging before any
  cost-based claims.
- **`qwen/qwen3.8-max` infrastructure failure** is unexplained beyond `failed`
  statuses in the CSV; re-run before drawing any conclusion about the model.
- **LLM-judged scores are not the project's HITL evaluation.** Per the SSHRC
  proposal's evaluation strategy, blind human rubric grading (URA protocol) remains
  the authoritative measure; this panel is the AI-assisted screening layer.
