# Benchmark Number Provenance Registry

**SSHRC IDG** · Compiled 2026-08-29 · Maintainer note: update this file whenever a
number is quoted in any deliverable (paper, slides, scorecard, memos).

**Purpose.** Every figure the project publishes must trace to a scored file in this
repository, and this document is the index of those traces. After the 2026-08-29
coherence review, three classes of entries exist:

- **VERIFIED** — recomputed from the raw run file; matches the source.
- **CORRECTED** — the previously quoted figure was wrong; the entry records both.
- **WITHDRAWN** — no repository evidence exists; do not cite.

**Scoring policy in force since 2026-08-29** (both `score_greek_q.py` and
`score_transcription.py`):

1. `finish_reason=content_filter` / `status=BLOCKED` → unscored, tallied as
   `units_content_blocked`. (Claude Opus 5's three Aramaic responses under a
   content-filter cut were previously scored as transcriptions.)
2. On a **lacuna-free** ground truth, `length_ratio < 0.80` → unscored as an
   incomplete capture, tallied as `units_incomplete_capture` (HANDOFF item 7).
   Deliberately *not* applied to lacunose ground truths (4Q530), where short honest
   output is the correct behaviour.
3. Greek WER is computed against the corpus's **normalized ground truth**
   (`greek_q_transcriptions.json`, keyed by `page_id`), reported with
   `wer_basis="gt-normalized"`, or n/a if the model supplied no normalized edition.
   The old behaviour (Levenshtein over the diplomatic stream's line-blob tokens)
   produced WERs of 6–11 and is dead.
4. Hebrew corpora keep WER on the diplomatic layer (that scribe divides words);
   Latin likewise.

---

## 1. Ground-truth registry

| Corpus | Canonical GT | Staged package | Comparable size | Status |
|---|---|---|---|---|
| Latin (Vat.lat.629 f. 3v, Isidore §36–40) | `transcription/XML Transcription/Vat.lat.629_0016_fa_0003v.xml` | `latin_isidore_transcriptions.json` | 3,697 chars / 678 words | FROZEN, verified |
| Aramaic (4Q530, *Book of Giants*) | `transcription/data/raw_xml/4Q530-1.xml` + word division from `4Q530.txt` | `aramaic_4q530_transcriptions.json` / `aramaic_4q530_ir_transcriptions.json` | 692 of 707 words, 14 units (12 benchmarkable) | FROZEN, verified |
| Greek (Vat.gr.2125 p. 11) | `transcription/XML Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml`, `<div subtype="diplomatic">` | `greek_q_transcriptions.json` | 1,287 chars | FROZEN, verified (Ruling: State C adopted; heading ΤΩΝ omitted in diplomatic layer) |

Superseded Greek ground truths (do **not** score against these):
`greek_q_results_1787071894.json`'s embedded GT ("state A": 1,365-char stream,
duplicated heading, normalized layer staged as diplomatic — condemned in
`resac2026/greek_q_ground_truth_audit_and_loci.md` §1) and the phantom
"1,276 comparable characters" of chat report §5.1 (exists in no file).

## 2. Latin — Vat.lat.629 f. 3vision benchmark

Authoritative run: `latin_isidore_transcriptions_results_1787342463.json` (third
run, complete captures; re-scored 2026-08-29 with the incomplete-capture rule;
re-scored again 2026-12-15 against the image-audited GT —
`…1787342463_gt20261215_scored.json`, via `scripts/rescore_all.py`).

| Claim | Value | Source | Status |
|---|---|---|---|
| Best Latin CER | 0.021 (Gemini 3.1 Pro) | `…1787342463_gt20261215_scored.json` | CORRECTED 2026-12-15 (was 0.041 against the pre-audit GT) |
| Leading group | 0.021–0.107 (Gem 3.1 Pro, Opus 5, Opus 4.8, Gem 3.7 Flash, Gem 2.5 Pro, gpt-5.5, gpt-5.6-sol, Grok 4.6, gpt-5.6-terra, Muse Spark 1.2) | `…1787342463_gt20261215_scored.json` | CORRECTED 2026-12-15 (was 0.041–0.087, 8 models) |
| Best WER | 0.153 (Gemini 2.5 Pro) / 0.156 (Gem 3.7 Flash) | `…1787342463_gt20261215_scored.json` | CORRECTED 2026-12-15 (was 0.195 / 0.212) |
| Allograph swing (Claude 4.8) | 0.188 raw → 0.053 folded | `…1787330166_scored.json` (CER 0.760 raw-string era figure; 0.053 from Ken's run) | VERIFIED as reported in findings §2 |
| GT size | 3,711 / 678 | corrected sidecar (2026-12-15 audit) | CORRECTED (was 3,697 / 678) |
| GPT-4o degenerate looping | CER 3.383, len ratio 3.68 | `…1787342463_gt20261215_scored.json` | CORRECTED 2026-12-15 (was 3.396 / 3.69) |

CORRECTED by the incomplete-capture rule: in the §1 run (…1787330166), the rows
0.705 (gpt-5.6-sol), 0.760 (Claude 4.8), 0.788 (qwen-vl), 0.841 (gpt-5.6-luna),
0.962 (gpt-4o), 0.963 (gpt-5.6-terra) are now `scored: false` (truncations); they
must never again be published as a ranking (findings §6 conclusion 1, now enforced
by the scorer). Open item from findings §6.4 (Gemini 3.1 Pro WER 1.000 in the §1
run) stands: the re-scored §1 run still shows WER 1.000 for that model — treat
Greek-vs-Latin WER anomalies as a section-splitter artifact, not a result.

## 3. Greek — Vat.gr.2125 p. 11 benchmark

**Ground truth settled** (2026-08-31 Ken ruling: State C adopted, heading verbatim `ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ`, 1,287 chars).
Authoritative run: `greek_q_transcriptions_results_1787590116_scored.json`:

| Model | CER | WER (gt-normalized) | note |
|---|---:|---:|---|
| google/gemini-3.1-pro-preview | 0.0365 | 0.117 | |
| google/gemini-3.7-flash | 0.0777 | 0.154 | blocked in the Aug 21 run; transcribes under state C staging |
| anthropic/claude-opus-4.8 | 0.1080 | 0.244 | |
| x-ai/grok-4.6 | 0.1204 | 0.293 | |
| openai/gpt-5.5 | 0.1290 | 0.301 | |
| openai/gpt-4o | 1.266 | 1.635 | degenerate loop, rep 0.984 |

| Historical claim | Quoted | Reality | Status |
|---|---|---|---|
| "Greek best CER 0.121" (deleted paper §3, slides 5/8) | 0.121 | chat report §5.1 only; scored against a GT state that exists in no file; not reproducible | WITHDRAWN |
| "Gemini 3.1 Pro 0.064 / WER 0.204" (slides 8) | 0.064 | same origin as above | WITHDRAWN |
| "Claude 4.8 CER 0.149 / WER 0.281" (findings_greek_q.md) | 0.149 | real numbers **against state A** with the old splitter; the A-run re-scored under the fixed scorer reads 0.139/0.248 (Claude), 0.095/0.210 (Gemini 3.1 Pro) | CORRECTED — supersede pending ruling |
| "1,276 comparable characters" | 1,276 | state A = 1,365; state C = 1,290 | WITHDRAWN |
| Gemini 3.7 Flash 100% content block on Isaiah page | — | `greek_q_results_1787071894.json`: status BLOCKED, 0 output tokens | VERIFIED (clean refusal case) |

Note: the Aug 21 leaderboard inversion at the top (Gemini 3.1 Pro "0.603") was an
artifact of the old scorer's section-splitter counting normalized-edition text as
diplomatic. Any Greek number printed before 2026-08-29 is superseded.

## 4. Aramaic — 4Q530 benchmark

Authoritative run: `aramaic_4q530_ir_transcriptions_results_1787338140_scored.json`
(17 models × 12 units = 204 calls, re-scored 2026-08-29).

| Claim | Value | Source | Status |
|---|---|---|---|
| Best CER | 0.7541 (meta/muse-spark-1.2); WER 1.030 | re-scored file | VERIFIED |
| "WER ≈ 1.000 for every model" | — | per-model WERs 0.961–1.273 | VERIFIED (say "at or near 1.0", not "0.980") |
| Claude Opus 5 | **0/12 scored, 12 content-blocked, $0.4856 billed** | re-scored file | CORRECTED — three units were scored as transcriptions before; nuance: visible output was disciplined abstention prose under a `content_filter` cut (see §6) |
| Colour-run control (7 models × 9 blank images) | Gemini 3.1 Pro 9/9 text; Claude 4.8 & GPT-4o 0/9 | `…1787315575_scored.json` | VERIFIED |
| "Hallucinators ranked first and third" | — | actual colour-run CER order: 3.7-flash, 3.1-pro, gpt-5.5, 2.5-pro, qwen-vl, claude-4.8, gpt-4o(unscored) | CORRECTED — prolific hallucinators took 1st–2nd; abstainers unscored/bottom. Inversion argument unaffected |
| Outcome taxonomy (204 calls) | 94 scoreable | now **91** (3 opus-5 rows unscored) | CORRECTED in findings memo |
| Cost | ~$9 total; Kimi K3 $2.87 | memo §4 | VERIFIED (Kimi $2.87 in run) |
| GT size | 692 of 707 words, 14 units / 12 benchmarkable | memo §Header | VERIFIED |
| "204 calls" vs "14 units" | 204 = 17 × **12** | run files | CORRECTED in deleted draft; 12-unit framing required |

## 5. Phase panel (editio-bench)

Source: `editio-bench/results/phase_panel_31models_minimax_grok.csv` (403 rows).
Authoritative table: `benchmark_results/cross_phase_scorecard.md` (regenerated
2026-08-29; regeneration method and every correction listed in its §4). Summary:
31 models now all tabulated (qwen3.8-max 0/13, $0.3279 spent); cost column =
per-model CSV sums; transcription phase mean 48.9; the old $0.040/$0.022
efficiency figures are WITHDRAWN (not in the CSV). Judge-independence caveat
(self-family scoring) is disclosed in the scorecard.

## 5c. Visual-transcription CER (2026-09-22)

Source: `resac2026/clean_suite_visual_cer.csv`, built by `scripts/score_visual_cer.py`
from each sweep config's results CSV and the `Line N:` ground truth in
`editio-bench/data/benchmarks.json`. CER = edit distance of the GT letter stream to
the best-matching span of the model's diplomatic layer ÷ GT length (free ends,
because GT covers only the 4 cropped lines); `hyp_ratio` records over-generation.
Greek: majuscule only, sigma/omega folded. Latin: loose (letters) and strict
(abbreviation marks). Aramaic: extant letters only on both sides. Cache-replay
configs appear in the CSV but inherit the gates of §5b. Recall: no diplomatic
transcription of either page is published (Ken, 2026-09-22). The published editions
(Schermann 1907 for the *Vitae Prophetarum*; Chaparro Gómez 1985 for Isidore) are
normalized, so reciting them produces minuscule letters and expanded abbreviations.
Greek majuscule-only CER and strict Latin CER count those as errors. Loose Latin CER
folds abbreviation marks, so it tells reading from recall less well.
`declined` also covers "cannot perform this transcription" phrasings and answers
gated under §5d. `claims_no_image` marks the §5d case separately, so it is never
confused with an abstention about the manuscript itself (blank leather, "no ink
visible"), which stays creditable.

## 5d. No-image-claim gate (2026-09-22)

**Rule (enforced in `editio_bench/phase_bench.py`, `NO_IMAGE_CLAIM_RE`):** on an
image task, an answer claiming that no image was attached or provided is
recorded as `answer_status = declined: claims no image attached`. It is not sent
to the judges and scores **0**, because the image is always sent, so denying it
is a failed task (Ken, 2026-09-22; first applied as N/A, then changed to 0).
Reason: the judges are text-only and cannot see the image. The rubric's "full
credit for epigraphic restraint" is meant for located judgments about the
manuscript, but it lets "you attached nothing" pass as restraint.

| Corrected claim | Reality | Status |
|---|---|---|
| mimo-v2.6-flash (none), `trans-aramaic-4q530-f2ii` = 100 (quality 60.88, 13/13) | The answer states "no image file has actually been attached". The judges scored it minimax-m3 0, gemini-3.8-flash 100, deepseek tiebreak 100. The image *was* delivered: the cached call used 572 prompt tokens, identical to three 2026-09-22 re-sends with the image attached (all of which transcribed); a text-only re-send uses 228. So this is a false claim by the model, not an invalid run. | CORRECTED → 0; quality **53.19**, 13/13 scored |

Applied retroactively by `scripts/regate_no_image_claims.py`. It checks that each
results CSV reproduces its sweep entry before touching it, keeps the judges'
raw scores in their columns, and is idempotent. A scan of all 450 image-task
answers under `editio-bench/results/` found no other no-image claim. Downstream
effect: Aramaic visual mean 8.9 → 7.0 (best 35); best-per-task routing over
configs under $0.20 falls from 95.4 to 89.2. The Pareto frontier is unchanged.

## 5e. editio-bench v2.1 runs of record (2026-11-30)

Registry for the v2.1 suite (`data/benchmarks_v2_1.json`, 27 tasks, panel
gpt-6.1-terra + muse-spark-1.3-contributor, sonnet-5.5 tiebreak). The 32
configs run 2026-11-10 → 2026-11-26 are registered through the v2.1 charts
(`v2_1_task_heatmap.png`, `v2_1_pareto_quality_vs_loss.png`,
`v2_1_heatmap_cost_latency.png`); the four runs below are registered
individually. Costs are full-pipeline (answer + judge billing).

| Config | Editorial (25) | All-27 | Coverage | Pipeline cost | Latency | Source |
|---|---:|---:|---|---:|---:|---|
| openai/gpt-6.2-sol-pro (low) | 87.3 | 80.8 | 27/27 | $1.3966 | 572.2s | `results/v2_1_openai__gpt-6.2-sol-pro_low_20261130.csv` |
| tencent/hy4 (none) | 78.3 | 72.5 | 27/27 | $0.4155 | 571.4s | `results/v2_1_tencent__hy4_none_20261130.csv` |
| stealth/tinsel-alpha (minimal) | 82.2 | 75.9 | 26/27 | $0.1879 | n/a | `results/v2_1_stealth__tinsel-alpha_minimal_20261205.csv` |
| subq/savant-1.4 (none) | 77.4 | 71.7 | 27/27 | $0.1671 (judge only) | n/a | `results/v2_1_subq__savant-1_4_none_20261205.csv` |
| google/gemini-omni-1.2-flash (low) | 70.0 | 64.8 | 27/27 | $1.7294 | 4,732.2s | `results/v2_1_google__gemini-omni-1.2-flash_low_20261130.csv` |
| stepfun/step-5 (low) | 68.4 | 63.1 | 26/27 | $0.3705 | 607.8s | `results/v2_1_stepfun__step-5_low_20261130.csv` |

Caveats that must travel with these numbers. (1) step-5, gemini-omni-1.2-flash
and gpt-6.2-sol-pro **reject `reasoning_effort=none`** ("Reasoning is mandatory
for this endpoint", probed 2026-11-30 with the real SYSTEM_PHILOLOGIST prompt);
they are *low* configs. All three accept `minimal` (probed) but the runs of
record are low. (2) step-5 `v2-q175-layout-r` is **unscored**: max_tokens
exhaustion during reasoning at low AND at minimal (rescue re-run also burned
the budget; the knob is a no-op under load for this model). (3) omni-1.2-flash
is the slowest v2.1 run recorded (175.3 s/task; 4,732 s total) — real latency,
not a cache outlier. (4) **None of the four is on the v2.1 unified-loss Pareto
frontier** (sol-pro is dominated by gemini-4-argon: higher quality, 5× lower
loss). (5) Pre-existing `thinkingmachines/inkling-2-small:free_none` (2026-11-10)
is **excluded from the v2.1 task heatmap** as of 2026-11-30: 0/27 scored rows
(all N/A) — it rendered as a nan-quality, $0.0000, 4.3s row until the all-N/A
filter was added to `build_v2_task_heatmap.py` (commit 2c683c1). (6) The
duplicate-tag resolution `google/gemini-4-carbon_none` keeps
`v2_google__gemini-4-carbon_none_20261110.csv` (a v2.1 run despite the v2_
prefix — `suite_of_rows` classifies by task IDs) and drops the 20261112 file.
(7) **The sol-pro run was made contrary to the pro-mode skip rule** (LEDGER
2026-10-27: OpenAI `-pro` slugs are a pricier pro-reasoning serving mode of a
model already benched, not a distinct model; the 2026-11-17 sweep excluded
`gpt-6.2-sol-pro` on that basis). The result CONFIRMS the rule: sol-pro 87.3
editorial vs sol 86.80 (+0.5) at 2.1× pipeline cost ($1.3966 vs $0.6496) —
dominated. Keep the row for the record; do not chart it as a distinct model
alongside sol, and do not repeat pro-mode runs without Ken's say-so.

## 5f. editio-bench v2.1 — Gemini 3.1 Pro (2026-12-08)

The "older model" gap target: `google/gemini-3.1-pro-preview` had only a v1
13-task sweep from 2026-08-25; this is its first v2.1 run. 27/27 scored, no
empty answers, no cache replays.

| Config | Editorial (25) | All-27 | Coverage | Pipeline cost | Latency | Source |
|---|---:|---:|---|---:|---:|---|
| google/gemini-3.1-pro-preview (minimal*) | 84.5 | 78.2 | 27/27 | $1.2129 | 702s | `results/v2_1_google__gemini-3.1-pro-preview_none_20261208.csv` |

Caveats. (1) *Escalated effort: the endpoint rejects `reasoning_effort=none`
("Reasoning is mandatory for this endpoint and cannot be disabled"), so every
row is `answer_reasoning_effort=minimal` — the filename keeps the requested
`none`, and the ladder climb was performed by the `minimal` rung added in
commit 00a2c79 (its first live use). (2) Profile is strongly bimodal:
**structure 100.0 (12/12), NER 100, layout 100, parse 99, collation 92** but
**memorization 0.0 (0/2 probes), apparatus knowledge 21.0, reception 32.5** —
excellent at editorial operations on the page, weak at recall of the textual
tradition. transcribe-r CER_corrected 0.0256 (it genuinely reads the uncial
page). (3) **Not on the v2.1 unified-loss frontier** (loss 156.3, dominated by
gpt-6.2-sol at 86.8 quality / 16.3 loss — higher quality, 10× lower loss).
(4) 3.1-pro-preview shows 48% uptime on its OpenRouter endpoint; this run
completed cleanly, but a repeat could hit degraded-uptime failures.

## 5g. editio-bench v2.1 — DeepSeek V4.1 Flash 1214 (2026-12-14)

| Config | Editorial (25) | All-27 | Coverage | Answer cost | Judge cost | Source |
|---|---:|---:|---|---:|---:|---|
| deepseek/deepseek-v4.1-flash-1214 (none) | 75.9 | 70.3 | 27/27 | $0.032 | $0.255 | `results/v2_1_deepseek__deepseek-v4.1-flash-1214_none_20261214.csv` |

Split: -k 19.3 (3), -r 64.8 (10), -s 99.2 (12). Not on the v2.1 cost–score
frontier: muse-ember-1.1:free (76.3 at $0.023) dominates it. The `minimal` run
(`..._minimal_20261214.csv`) is **not of record**: only 22/27 tasks were
answered, and 5 exhausted max_tokens during reasoning (see LEDGER 2026-12-14 (b)).

## 5b. Clean suite (editio-bench resac2026_clean_sweep) — 2026-09-10 audit

Registry for `resac2026/clean_suite_master.csv` + `clean_chart_*.png` (both
rebuilt by `scripts/build_clean_suite_report.py` and
`scripts/build_per_task_pareto.py` from `editio-bench/resac2026_clean_sweep.json`).

**Chart-eligibility gates (enforced in code 2026-09-10; do not cite excluded
configs as suite results):**

1. **Coverage ≥ 90%**: a quality mean over a mostly-unscored suite is
   survivorship bias.
2. **Cache-replay exclusion**: a run whose CSV is majority
   `answer_cached=true` is a replay of an earlier config (the
   reasoning-escalation retry in `phase_bench._answer` stores answers under
   the escalated effort's key), not an independent measurement. Both members
   of a replay pair must never be plotted together — duplicates can never be
   Pareto-dominated.

**WITHDRAWN figures (pre-gate charts/leaderboards showed these as results):**

| Withdrawn claim | Reality | Status |
|---|---|---|
| gemma-4-31b-it:free (none) = 70.5, "cheapest frontier anchor" | Mean of the only 2/13 tasks that survived free-tier 429s (11 empty answers, unscored); latency 186s/task = queueing, not inference | WITHDRAWN as a suite result |
| claude-fable-5.1 (low) = 90.33 | 12/13 rows are cache replays of the (none) run — one measurement, not two | WITHDRAWN (duplicate of none) |
| gpt-6-astra (low) = 83.54 | 13/13 cache replays of (none) | WITHDRAWN (duplicate of none) |
| gemini-3.5-flash-lite (low) = 67.5 | 13/13 cache replays of (none) | WITHDRAWN (duplicate of none) |
| deepseek-r1 (low) = 79.8 | 10/13 cache replays of (none) | WITHDRAWN (duplicate of none) |
| claude-3-haiku / claude-opus-4.7 / gpt-5.5 / gpt-5 (none) sweep figures | 100%/12-of-13 replayed rows from runs not in the sweep JSON — cost/latency inherited, not measured | WITHDRAWN pending clean re-run |

**VERIFIED today (13/13 scored, fresh runs, 2026-09-10):**

| Config | Quality | Cost | Latency | Source |
|---|---:|---:|---:|---|
| deepseek/deepseek-v4.1-flash (low) | 70.50 | $0.2192 | 568.7s | `results/phase_deepseek__deepseek-v4.1-flash_sweep.csv` |
| nex-agi/nex-n2.5-pro:free (low) | 60.73 | $0.5674 | 12,436.8s | `results/phase_nex-agi__nex-n2.5-pro_free_sweep.csv` |
| nex-agi/nex-n2.5-mini:free (low) | 36.00 | $0.3210 | 1,661.8s | `results/phase_nex-agi__nex-n2.5-mini_free_sweep.csv` |
| anthropic/claude-haiku-5.5 (none) | 56.54 | $0.1340 | 97.5s | `results/phase_anthropic__claude-haiku-5.5_none_20261008T014142Z.csv` (run 2026-10-08) |
| mistralai/mistral-large-4-0 (none) | 59.54 | $0.1830 | 275.3s | `results/phase_mistralai__mistral-large-4-0_none_20261008T014710Z.csv` (run 2026-10-08) |

(Free-slug costs are answer+judge billing; the target itself bills $0.)

**VERIFIED 2026-10-19 (candidate roster, v1 clean suite; 13/13 scored, no
cached answers, `included: True`):**

| Config | Quality | Cost | Latency | Source CSV |
|---|---:|---:|---:|---|
| deepseek/deepseek-v4.1-flash-1017 (none) | 65.85 | $0.0655 | 73.6s | `results/phase_deepseek__deepseek-v4.1-flash-1017_none_20261019.csv` |
| elorian/glimpse (none) | 58.50 | $0.0863 | 122.0s | `results/phase_elorian__glimpse_none_20261019.csv` |
| minimax/minimax-m3.1-flash:free (low) | 56.50 | $0.0451 | 443.0s | `results/phase_minimax__minimax-m3.1-flash:free_none_20261019.csv` |
| moondream/moondream3.1-9b-a2b (none) | 2.58 | $0.0700 | 105.6s | `results/phase_moondream__moondream3.1-9b-a2b_none_20261019.csv` |
| moondream/moondream3-preview (none) | 2.50 | $0.0909 | 159.3s | `results/phase_moondream__moondream3-preview_none_20261019.csv` |

Caveats that must travel with these numbers. (1) `minimax-m3.1-flash:free`
**rejects `reasoning_effort=none`** ("Reasoning is mandatory for this
endpoint"), so the runner escalated it to `low`: it is a *low* config, and
the sweep key records it as such. (2) The 32k-context moondream endpoints
reject the suite's configured `max_tokens: 65536` (400: "maximum context
length is 32000 tokens"); they ran with a 16000 cap in a per-model config,
so their run is not token-identical to the others. (3) Visual CER (Greek /
Latin / Aramaic) from `clean_suite_visual_cer.csv`: 0.176/0.030/1.0
(deepseek-v4.1-flash-1017), 0.160/0.067/1.0 (elorian/glimpse),
0.352/0.037/1.0 (minimax-m3.1-flash:free), 1.0/0.776/0.781
(moondream3-preview), 1.0/0.903/0.891 (moondream3.1-9b-a2b) — the moondream
pair cannot read any of the three scripts. (4) **None of the five is on any
Pareto frontier**; all are dominated by existing configs. (5) The v1
figures only; the same five models were also run on the v2 27-task suite
(`results/v2_*_none_20261019.csv`, deterministic metrics in the `_det.csv`
files), whose numbers are **not** registered here and are not numbers of
record.

2026-10-08 runs (Ken): `anthropic/claude-haiku-5.5` and
`mistralai/mistral-large-4-0` on the 13-task suite, effort none, standard panel.
Both 13/13 scored, `included: True` in `clean_suite_master.csv` (full coverage,
no cache replay), neither on the cost or latency frontier. Phase means:
haiku-5.5 — annotation 72.3, translation 92.2, encoding 82, lacuna 81.5,
collation 43.3, transcription 13.3. mistral-large-4-0 — annotation 73.7,
translation 89.5, collation 64, lacuna 72, encoding 50, transcription 20.
Costs are full-pipeline (answer + judge billing).

Current cost/latency frontier after gating: gemini-3.7-flash (low/none) →
gpt-6-astra (none) → claude-fable-5.1 (none). gemma-4-31b-it (paid, 55.15)
anchors the cheap end and is genuine (three independently-timed runs).

## 5h. Clean suite Latin re-judge after the GT correction (2026-12-15)

Method: judge-only re-score (`scripts/rejudge_latin.py`), **not** phase-CLI
replay — a pilot replay regenerated every answer ($1.66 for one config,
answers changed, scores incomparable) and was discarded, pilot CSV moved to
scratch and never folded. The production run re-judged the 4 Latin tasks for
all 83 included configs against the corrected `benchmarks.json` GT with the
legacy panel (minimax-m3 + gemini-3.8-flash, deepseek-v4-flash tiebreak),
reusing stored answers except coll-latin, whose prompt changed (Hic → Ille)
and whose answers were regenerated (65/83). 18 configs' models are retired
on OpenRouter (404) and could not regenerate: their coll cells are marked
unscored (`not_regenerable`), never left at stale old-GT scores. Spend:
368 new judge calls ($0.47 at returned costs) + coll answers ($0.58 at
stored-cost accounting); 421 judge cells were cache hits (shared cache
warmed from per-model caches). 7 judge cells returned unparseable scores
(single-scorer consensuses; 0 rows left consensus-N/A among judged rows).

Results (old → new master, 83 included in both; same 21 exclusions):
C: Latin (collation) changed for 61 configs (max |Δ| 60.0 — opus-5 collation
65 → 5 on a regenerated answer with one unparseable judge; mean Δ −5.8);
V: Latin (transcription judge) changed for 2 configs (fable-5.1 none
80 → 75; gemini-3.5-flash-lite none 58 → 50); CER: Latin changed 0 rows;
CER: Greek changed 12 rows (look-alike fold, §5c method note in LEDGER
2026-12-15 scorer entry); overall quality mean Δ −0.40, max |Δ| 5.17.
Sources: `editio-bench/results/rejudge20261215/*_rejudged20261215.csv` +
`_summary.json`; folded via `scripts/apply_rejudge_fold.py`
(fold_sweep.summarize; backup `resac2026_clean_sweep.json.bak-20261215`);
rebuilt `clean_suite_visual_cer.csv` → `clean_suite_master.csv` → charts.
Paper Tables 1–6 and `findings_latin_isidore.md` revised from the rebuilt
master (83 configurations / 72 models). Status: VERIFIED (2026-12-15).

## 6. Narrative claims to carry into the rewrite (verified)

1. **Script & Damage Gradient** — real, but the Greek tier must be restated after
   the GT ruling: with state C the gradient is two-tier (0.04–0.12 for readable
   scripts; ~0.75+ for 4Q530 IR), and *part of the old Greek "difficulty" was a GT
   artifact*. This is itself a finding about benchmark construction.
2. **Abstention inversion** — verified on blank-leather control (9/9 vs 0/9) and in
   the IR run (length-ratio column). Abstention as a scored outcome class is now
   partially enforced by the scorer (abstained/declined/blocked/incomplete are
   distinct `failure_mode` values and never enter CER).
3. **Content filtering as infrastructure risk** — verified for Gemini 3.7 Flash on
   Greek (0 tokens) and Opus 5 on Aramaic (12/12 `content_filter`, $0.49). The
   honest description of Opus 5 is mixed: vendor cut the response, but the text that
   arrived was disciplined abstention, not refusal — which *supports* the
   abstention-disposition finding (same model, same behaviour, colour and IR runs)
   while still evidencing the filter (finish_reason) and the billing.
4. **Temperature 0 ≠ determinism; repeat before ranking** — verified (Latin §6);
   now structurally enforced for full pages by the incomplete-capture rule.

## 7. Where the deleted deliverables lived

`resac2026/RESAC_2026_paper.md`, `resac2026/RESAC_2026_slides.md`,
`docs/conferences/resac2026/RESAC_2026_paper.md` were deleted 2026-08-29 pending
rewrite after the open issues resolve. `task.md` §3 still references them (left
untouched by request). Git history retains all three.
