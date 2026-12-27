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
run, complete captures; re-scored 2026-08-29 with the incomplete-capture rule).

| Claim | Value | Source | Status |
|---|---|---|---|
| Best Latin CER | 0.041 (Gemini 3.1 Pro; 0.042 in the §1 run) | `…1787342463_scored.json` / `…1787330166_scored.json` | VERIFIED |
| Leading group | 0.041–0.087 (Gem 3.1 Pro, Opus 5, Gem 2.5 Pro, Opus 4.8, Gem 3.7 Flash, gpt-5.6-sol, gpt-5.5, Grok 4.6) | `…1787342463_scored.json` | VERIFIED |
| Best WER | 0.195 (Gemini 2.5 Pro) / 0.212 (Gem 3.7 Flash) | `…1787342463_scored.json` | VERIFIED |
| Allograph swing (Claude 4.8) | 0.188 raw → 0.053 folded | `…1787330166_scored.json` (CER 0.760 raw-string era figure; 0.053 from Ken's run) | VERIFIED as reported in findings §2 |
| GT size | 3,697 / 678 | memo §Header | VERIFIED |
| GPT-4o degenerate looping | CER 3.396, len ratio 3.69 | `…1787342463_scored.json` | VERIFIED |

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

(Free-slug costs are answer+judge billing; the target itself bills $0.)

Current cost/latency frontier after gating: gemini-3.7-flash (low/none) →
gpt-6-astra (none) → claude-fable-5.1 (none). gemma-4-31b-it (paid, 55.15)
anchors the cheap end and is genuine (three independently-timed runs).

## 5j. Aramaic transcription key corrected; clean suite rebuilt (2026-12-23)

The key of `trans-aramaic-4q530-f2ii` gave 4Q530 col. ii lines 6-9. The image is frg. 6, which preserves lines 1-4 (DJD 31). Ken ruled the key wrong and the DJD readings correct, and ruled that omitting an uncertain letter is not an error. Key: 45 certain letters, 5 optional.

| Figure (83 included configurations) | Old | New | Status |
|---|---|---|---|
| Aramaic CER, median of 79 | 0.859 | 0.822 | CORRECTED |
| Aramaic CER, best | 0.625 | 0.600 | CORRECTED |
| V: Aramaic, judge mean of 80 | 7.09 | 6.61 | CORRECTED |
| Visual transcription, phase mean | 21.18 | 21.02 | CORRECTED |
| "Aramaic leader: Fable 5.1 (87.2-91.3)" | quoted | average of 3 of 4 tasks | WITHDRAWN |

Method: 78 of 79 stored answers re-judged with the suite's own panel (`scripts/rejudge_transcription_20261223.py`). The exception is Ternary Bonsai 2 9b: a judge reply was unusable, so its old score of 0 stands. Folded by `scripts/apply_transcription_scaling_20261223.py`; sweep backup `.bak-20261223`.
The means of 18 retired models no longer include the stale Latin collation score that section 5h says is unscored.
Costs quoted from this date are answer cost only (`answer_cost_usd`); `total_cost_usd` is kept. Six included configurations record $0 and are omitted from cost charts. Gemini 2.5 Flash (low) and Gemini 2.5 Pro (none) are slightly understated: 1 and 3 of their answers record $0.
Frontiers are now computed among included configurations only.
Sources: `resac2026/clean_suite_visual_cer.csv`, `resac2026/clean_suite_master.csv`, `editio-bench/results/rejudge20261223/`.
Paper Tables 1-6 and the related text were revised from these files on 2026-12-23 (approved by Ken). Collation runner-up corrected from GPT-6 Astra high (86.8, seventh) to Muse Spark 1.3 low (91.3). "Balanced" recommendation changed from GPT-6 Astra to GPT-6.1 Sol (82.27, $0.10, 244 s).

## 5k. Missing judge scores filled in v2.1 and v2.2; GPT-6 Luna and GPT-6.1 Terra added to v2.2 (2026-12-23)

The retired judge slug `meta/muse-spark-1.3-contributor` failed silently from mid-December, leaving 426 answers (v2.1: 124 in 39 files; v2.2: 302 in 12 files) with one judge. The missing judge was run with the current panel (gpt-6.1-terra + muse-ember-1.1, gemini-helium tiebreak); two failed tiebreaks were also run. Existing judge scores were kept. $1.01, no failures. Script: `scripts/fill_missing_judges_20261223.py`; every old and new score: `editio-bench/results/fill_judges_20261223_summary.json`.
Caveat: rows completed on 2026-12-23 use Muse Ember 1.1 as second judge; most others in v2.1 used Muse Spark 1.3.

| Figure | Old | New | Status |
|---|---|---|---|
| v2.1 Gemini Helium (none), editorial 25 | 88.62 | 87.82 | CORRECTED (supersedes 5i) |
| v2.1 frontier | 5 configs | adds Gemini 4 Carbon (none), 88.54 | CORRECTED |
| v2.2 GPT-6.3 Astra (minimal) | 84.0 | 82.9 | CORRECTED |
| v2.2 GPT-6.2 Sol (minimal; was labelled none) | 83.28 | 82.83 | CORRECTED |
| v2.2 Gemini Helium (low) | 81.9 | 81.1 | CORRECTED |
| v2.2 Gemini Helium (minimal; was labelled none) | 80.53 | 79.82 | CORRECTED |
| v2.2 Gemini 4 Argon (minimal; was labelled none) | 80.3 | 79.8 | CORRECTED |
| v2.2 Muse Ember 1.1 (minimal) | 69.36 | 71.50 | CORRECTED |
| v2.2 GPT-6.1 Terra (none) | - | 71.7, $0.306, 381 s | VERIFIED (it is also one of the judges) |
| v2.2 GPT-6 Luna (none) | - | 60.3, $0.032, 213 s | VERIFIED |

Current v2.1 and v2.2 frontiers: `resac2026/v2_1_pareto_quality_vs_loss_frontier.csv`, `resac2026/v2_2_pareto_quality_vs_loss_frontier.csv`.

## 5l. v2.2 put on one judge panel (2026-12-23)

377 v2.2 answers in 21 runs had been scored by the earlier panel (second judge Muse Spark 1.3, tiebreak Claude Sonnet 5.5). They were re-judged with Muse Ember 1.1, and Gemini Helium where Ember and GPT-6.1 Terra differed by more than 10 points. Stored Terra scores were kept. $1.04, no failures. Every v2.2 score now rests on Terra + Ember, with Helium as tiebreak. Earlier scores are kept in `superseded_score::` columns. Script: `scripts/rejudge_v2_2_one_panel_20261223.py`; every old and new score: `editio-bench/results/rejudge_v2_2_one_panel_20261223_summary.json`.

On the same answers, Ember averaged 0.9 points below Spark (377 answers, median difference 0). Helium averaged 14.5 above Sonnet 5.5 (28 answers that went to tiebreak under both panels). Scores rose 0.8 on average; 26 answers moved by more than 10 points.

| v2.2 editorial score | Old | New | Status |
|---|---|---|---|
| Claude Opus 5.6 (minimal) | 85.10 | 84.66 | CORRECTED |
| GPT-6.3 Astra (minimal) | 82.88 | 82.91 | CORRECTED |
| GPT-6.2 Sol (minimal) | 82.83 | 82.83 | unchanged |
| Claude Sonnet 5.6 (minimal) | 80.07 (7th) | 81.87 (4th) | CORRECTED |
| Gemini 4 Neon (minimal) | 80.78 | 81.39 | CORRECTED |
| Gemini 4 Carbon (minimal) | 79.19 | 80.69 | CORRECTED |
| Nex IC (none) | 57.68 | 60.88 | CORRECTED |
| Muse Glimmer 1.5 (minimal) | 62.28 | 60.85 | CORRECTED |

The frontier has the same six configurations. For v2.1, see 5m.

## 5m. v2.1 put on one judge panel; collation matcher fixed (2026-12-23)

**One panel.** 1,955 v2.1 answers in 81 files, scored by GPT-6.1 Terra + Muse Spark 1.3 (tiebreak Claude Sonnet 5.5), were re-judged with Muse Ember 1.1 and Gemini Helium, as in 5l. Stored Terra scores were kept. $2.73. One reply without a score was asked again at medium effort. On the same answers, Ember averaged 0.3 below Spark (median difference 0) and Helium 10.8 above Sonnet 5.5 (42 answers). Script: `scripts/rejudge_v2_1_one_panel_20261223.py`; scores: `editio-bench/results/rejudge_v2_1_one_panel_20261223_summary.json`.

**Matcher fault.** The judges are shown metrics computed by `editio-bench/scripts/score_v2.py`. Its collation matcher could not read Greek typed as LaTeX (Muse models), so it reported 0 of 13 units for nearly complete collations, and it misread sigla where readings are separated by " : ". Both are fixed (tests: `tests/test_latex_greek.py`). The 23 answers whose metrics changed (16 in v2.1, 7 in v2.2; 18 of the 23 are collations) were re-judged by the whole panel. $0.16. Script: `scripts/rejudge_collation_matcher_fix_20261223.py`; metrics and scores before and after: `editio-bench/results/rejudge_collation_matcher_fix_20261223_summary.json`. The older v2 suite needs no re-judging: the metrics of 8 of its answers change, but its judges were never shown them (`_scorer_messages` adds them only for v2.1-type items). Stored `_det.csv` files for v2 were not regenerated.

| Editorial score | Old | New | Status |
|---|---|---|---|
| v2.1 Claude Opus 5.6 (minimal) | 90.58 | 90.20 | CORRECTED |
| v2.1 GPT-6.3 Astra (minimal) | 89.52 | 90.04 | CORRECTED |
| v2.1 Gemini 4 Neon (none) | 89.44 | 89.38 | CORRECTED |
| v2.1 Claude Fable 5.2 (none) | 89.90 | 89.16 | CORRECTED |
| v2.1 GPT-6.2 Astra (none) | 88.20 | 88.98 | CORRECTED |
| v2.1 Claude Sonnet 5.6 (minimal) | 88.18 | 88.58 | CORRECTED |
| v2.1 Gemini 4 Carbon (none) | 88.54 | 88.56 | CORRECTED |
| v2.1 Gemini 4 Argon (none) | 88.90 | 88.52 | CORRECTED |
| v2.1 GPT-6.2 Sol (none) | 87.52 | 88.18 | CORRECTED |
| v2.1 Gemini Helium (none) | 87.82 | 87.86 | CORRECTED |
| v2.1 Muse Spark 1.3 (low) | 81.90 | 84.94 | CORRECTED |
| v2.1 Muse Ember 1.1 (minimal) | 82.78 | 82.58 | CORRECTED |
| v2.2 Muse Ember 1.1 (low) | 71.88 | 72.33 | CORRECTED (matcher) |
| v2.2 Muse Ember 1.1 (minimal) | 71.56 | 71.68 | CORRECTED (matcher) |
| v2.2 Muse Glimmer 1.5 (minimal) | 60.85 | 62.88 | CORRECTED (matcher; supersedes 5l) |

v2.1 frontier: adds GPT-6.2 Sol, GPT-6.2 Astra, Claude Sonnet 5.6 and Gemini 3.8 Flash; drops Gemini Helium and Gemini 4 Argon. Eight configurations.

## 5n. v2.2 Hebrew transcription: closing notes no longer counted (2026-12-25)

**Scorer fault.** `editio-bench/scripts/score_s32.py` counted Hebrew quoted in a model's closing notes, and code fences, as part of the V32 f. 52v transcription. The judges are shown this CER, and it scales the final score. Fixed (tests: `editio-bench/tests/test_s32_notes.py`). 8 of 27 stored CERs change. `s32-transcribe-r` was re-judged in six runs by the current panel, $0.044, no tiebreaks; two runs at about zero (Hy4, GLM-5.4) were left. Script: `editio-bench/scripts/rejudge_one_task.py`; originals: `editio-bench/results/pre_s32_notes_backup_20261225/`.

| v2.2 | CER, s32-transcribe-r | Editorial score, old | New | Status |
|---|---|---|---|---|
| Claude Opus 5.6 (minimal) | 0.0248 -> 0.0045 | 84.66 | 84.72 | CORRECTED |
| GPT-6.3 Astra (minimal) | 0.0256 -> 0.0234 | 82.91 | 82.90 | CORRECTED |
| GPT-6.2 Sol (minimal) | 0.0159 -> 0.0137 | 82.83 | 82.89 | CORRECTED |
| GPT-6.2 Sol (low) | 0.0162 -> 0.0139 | 80.55 | 80.52 | CORRECTED |
| Juice 1 (none) | 0.1491 -> 0.0672 | 65.65 | 65.89 | CORRECTED |

Claude Opus 5.6 (low) was also re-judged (CER 0.0220 -> 0.0045) but is not charted (32 of 36 tasks scored). The frontier has the same six configurations. The public v2.2 page was updated on 25 December.

## 5o. v2.2 Hebrew transcription key corrected (2026-12-26)

Ken checked three readings in Vat. ebr. 32 f. 52v against the image: line 2 המקדש (key had המיקדש), line 42 מוטל (מושל), line 46 אחד (אחר). BiblIA's file has the first and third right; our key had wrongly changed them on 14 December. The line 42 slip is BiblIA's own. `s32-transcribe-r` was corrected and all 27 stored answers re-judged with the current panel ($0.24, no tiebreaks, no failures; originals in `editio-bench/results/pre_f52v_key_backup_20261226/`).

| Frontier configuration | Editorial mean before | after | Status |
|---|---|---|---|
| Claude Opus 5.6 (minimal) | 84.72 | 84.72 | VERIFIED |
| GPT-6.2 Sol (minimal) | 82.89 | 82.84 | CORRECTED |
| Gemini Helium (minimal) | 79.85 | 79.89 | CORRECTED |
| Muse Ember 1.1 (high) | 73.79 | 73.74 | CORRECTED |
| Muse Ember 1.1 (low) | 72.33 | 72.29 | CORRECTED |
| Muse Ember 1.1 (minimal) | 71.68 | 71.68 | VERIFIED |

Source: `resac2026/v2_2_pareto_quality_vs_loss_frontier.csv`. The frontier has the same six configurations. Task scores moved by up to 3.5 points where the error rate hardly moved; that is variation between judge runs, not the key. The `s32-layout-r` key was corrected next (5p). The old text quoted in the collate, translate and reception prompts was left as the models saw it.

## 5p. v2.2 Hebrew layout key corrected (2026-12-26)

The layout task asks for the page's last words; its key still had אחר for אחד (5o). Corrected, and all 28 stored `s32-layout-r` answers re-judged with the current panel ($0.07, 8 tiebreaks, no failures; originals in `editio-bench/results/pre_f52v_layout_key_backup_20261226/`). Changes below are for 5o and 5p together, against the figures published on 25 December.

| v2.2 | Editorial score, old | New | Status |
|---|---|---|---|
| Claude Opus 5.6 (minimal) | 84.72 | 85.58 | CORRECTED |
| GPT-6.3 Astra (minimal) | 82.90 | 82.79 | CORRECTED |
| Claude Sonnet 5.6 (minimal) | 81.87 | 82.28 | CORRECTED |
| GPT-6.2 Sol (minimal) | 82.89 | 81.99 | CORRECTED |
| Gemini Helium (minimal) | 79.85 | 80.56 | CORRECTED |
| Muse Ember 1.1 (high) | 73.79 | 73.04 | CORRECTED |
| Muse Ember 1.1 (low) | 72.33 | 71.96 | CORRECTED |
| Muse Ember 1.1 (minimal) | 71.68 | 70.98 | CORRECTED |

Largest change: Gemini 4 Carbon 80.69 -> 79.37. Frontier now seven configurations: Claude Sonnet 5.6 (minimal) added. The judges were not consistent on this task: for the same single wrong word, Gemini Helium (low) got 85 and GPT-6.2 Sol (minimal) 67. Several score changes are therefore judge variation as well as the key. This replaces the "after" figures in 5o.

## 5q. Kimi K3.2 Flash and Hy4.1 Flash added to v2.1 and v2.2 (2026-12-26)

New runs, current panel, corrected Hebrew key (5p); 27/27 and 36/36 tasks scored in each, no judge errors.

| Run | v2.1 score | Answer cost | Latency | L | v2.2 score | Answer cost | Latency | L | Status |
|---|---|---|---|---|---|---|---|---|---|
| Kimi K3.2 Flash (minimal) | 79.04 | $0.0782 | 333 s | 6.91 | 64.72 | $0.0855 | 415 s | 19.36 | VERIFIED |
| Hy4.1 Flash (none) | 77.32 | $0.0111 | 531 s | 1.73 | 62.97 | $0.0136 | 682 s | 5.45 | VERIFIED |

Source: `editio-bench/results/v2_{1,2}_{moonshotai__kimi-k3.2-flash_minimal,tencent__hy4.1-flash_none}_20261226.csv`. Kimi refuses effort `none`. Hy4.1 Flash declined three v2.2 transcriptions (Hebrew, 4Q530, papyrus; 0 each). Both frontiers are unchanged. The public v2.1 and v2.2 pages were updated on 26 December.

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

## 5i. editio-bench v2.1 current runs of record (2026-12-21)

Updated 2026-12-21 after the apparatus-k key fix (Isa 1:16 γένεσθαι and 1:20
εἰσακούσηται Q* units added; extra differences shown to judges; that task
re-judged in every run). Every run plotted on `v2_1_pareto_quality_vs_loss.png` as built on 2026-12-21
(67 configs). This table supersedes the costs and frontier statements in
5e–5g; those sections stay as the dated record.

Basis: quality is the mean of the 25 editorial tasks; cost is the **tested
model's answer cost only** (judging excluded), so it is not comparable with the
pipeline costs in 5e–5g. Loss = ((1−q)/q) × cost × latency. Where several result
files share a config, the most recent is used. `minimal` and `none` effort are
treated as comparable. Panel: gpt-6.1-terra + muse-spark-1.3 (older runs used the
retired -contributor slug of the same model), sonnet-5.5 tiebreak. SubQ and
Cerebras answer costs are estimated from cached tokens at each provider's list
rates (Cerebras: inkling-2-small $0.19/$1.50, qwen-3.8-27b $0.99/$1.49 per M;
corrected later on 2026-12-21, the first figures used SubQ rates). Models that can
no longer be called (tinsel-alpha) take no part in the frontier. `meta/muse-spark-1.3_low` was rerun on the
paid slug and replaces the -contributor run.

| Config | Editorial (25) | Answer cost | Latency | Loss | Frontier | Source (`editio-bench/results/`) |
|---|---:|---:|---:|---:|---|---|
| anthropic/claude-opus-5.6_minimal | 90.58 | $2.1196 | 760.6s | 167.653 | yes | `v2_1_anthropic__claude-opus-5.6_minimal_20261221.csv` |
| anthropic/claude-fable-5.2_none | 89.90 | $3.8453 | 718.8s | 310.544 |  | `v2_1_anthropic__claude-fable-5.2_none_20261110.csv` |
| openai/gpt-6.3-astra_minimal | 89.52 | $3.5700 | 939.9s | 392.801 |  | `v2_1_openai__gpt-6.3-astra_minimal_20261211.csv` |
| google/gemini-4-neon_none | 89.44 | $1.5032 | 797.4s | 141.526 | yes | `v2_1_google__gemini-4-neon_none_20261118.csv` |
| google/gemini-4-argon_none | 88.90 | $0.5482 | 767.9s | 52.560 | yes | `v2_1_google__gemini-4-argon_none_20261112.csv` |
| google/gemini-helium_none | 88.62 | $0.3817 | 271.8s | 13.324 | yes | `v2_1_google__gemini-helium_none_20261218.csv` |
| anthropic/claude-opus-5.5_none | 88.52 | $1.9360 | 715.8s | 179.731 |  | `v2_1_anthropic__claude-opus-5.5_none_20261112.csv` |
| google/gemini-4-carbon_none | 88.54 | $0.5626 | 714.2s | 52.011 |  | `v2_1_google__gemini-4-carbon_none_20261112.csv` |
| anthropic/claude-sonnet-5.6_minimal | 88.18 | $0.9758 | 497.6s | 65.089 |  | `v2_1_anthropic__claude-sonnet-5.6_minimal_20261221.csv` |
| openai/gpt-6.2-astra_none | 88.20 | $2.4862 | 266.9s | 88.763 |  | `v2_1_openai__gpt-6.2-astra_none_20261117.csv` |
| openai/gpt-6.2-sol-pro_low | 88.08 | $1.2158 | 572.2s | 94.154 |  | `v2_1_openai__gpt-6.2-sol-pro_low_20261130.csv` |
| google/gemini-4-hydrogen_none | 87.64 | $0.6564 | 591.0s | 54.713 |  | `v2_1_google__gemini-4-hydrogen_none_20261112.csv` |
| openai/gpt-6.2-sol_none | 87.52 | $0.5325 | 200.7s | 15.240 |  | `v2_1_openai__gpt-6.2-sol_none_20261117.csv` |
| google/gemini-3.1-pro-preview_none | 86.02 | $1.0311 | 701.6s | 117.578 |  | `v2_1_google__gemini-3.1-pro-preview_none_20261208.csv` |
| openai/gpt-6.1-terra_none | 85.08 | $0.3048 | 456.9s | 24.425 |  | `v2_1_openai__gpt-6.1-terra_none_20261126.csv` |
| moonshotai/kimi-k3.1-pro_none | 84.54 | $3.8571 | 1642.9s | 1158.850 |  | `v2_1_moonshotai__kimi-k3.1-pro_none_20261126.csv` |
| thinkingmachines/inkling-2-small_minimal | 84.52 | $0.1128 | 814.9s | 16.832 |  | `v2_1_thinkingmachines__inkling-2-small_minimal_20261202.csv` |
| stealth/tinsel-alpha_minimal | 83.06 | $0.0122 | 3017.9s | 7.509 | withdrawn | `v2_1_stealth__tinsel-alpha_minimal_20261205.csv` |
| cerebras/inkling-2-small_minimal | 82.94 | $0.1328 | 1634.4s | 44.646 |  | `v2_1_cerebras__inkling-2-small_minimal_20261212.csv` |
| gemini-3.7-flash_none | 82.84 | $0.2231 | 376.4s | 17.395 |  | `v2_gemini-3.7-flash_none_20261013.csv` |
| gemini-3.8-flash_none | 82.72 | $0.1991 | 350.4s | 14.573 |  | `v2_gemini-3.8-flash_none_20261013.csv` |
| meta/muse-ember-1.1_free_minimal | 82.78 | $0.0232 | 142.4s | 0.688 | yes | `v2_1_meta__muse-ember-1.1_free_minimal_20261208.csv` |
| meta/muse-spark-1.3_low | 81.90 | $0.4841 | 425.6s | 45.531 |  | `v2_1_meta__muse-spark-1.3_low_20261221.csv` |
| nex-agi/nex-n2.6_none | 81.93 | $0.1957 | 5910.5s | 255.082 |  | `v2_1_nex-agi__nex-n2.6_none_20261110.csv` |
| subq/savant-1_4_none | 81.08 | $0.0386 | 1551.5s | 13.975 |  | `v2_1_subq__savant-1_4_none_20261205.csv` |
| anthropic/claude-sonnet-5.5_none | 81.04 | $0.7926 | 421.2s | 78.107 |  | `v2_1_anthropic__claude-sonnet-5.5_none_20261126.csv` |
| mistralai/mistral-5-flash_minimal | 80.84 | $0.0665 | 774.6s | 12.209 |  | `v2_1_mistralai__mistral-5-flash_minimal_20261217.csv` |
| subq/savant-1.5_minimal | 80.98 | $0.0514 | 2407.4s | 29.063 |  | `v2_1_subq__savant-1.5_minimal_20261221.csv` |
| qwen/qwen4-max_none | 79.76 | $0.3652 | 806.8s | 74.773 |  | `v2_1_qwen__qwen4-max_none_20261117.csv` |
| minimax/minimax-m4_minimal | 79.56 | $1.3155 | 3827.0s | 1293.421 |  | `v2_1_minimax__minimax-m4_minimal_20261221.csv` |
| meta/muse-wonder_none | 79.64 | $1.7817 | 559.1s | 254.652 |  | `v2_1_meta__muse-wonder_none_20261126.csv` |
| tencent/hy4_none | 79.24 | $0.2103 | 571.4s | 31.480 |  | `v2_1_tencent__hy4_none_20261130.csv` |
| meta/muse-ember_none | 79.08 | $0.0499 | 176.2s | 2.326 |  | `v2_1_meta__muse-ember_none_20261110.csv` |
| google/gemini-omni-1.1-flash_minimal | 77.04 | $1.3134 | 1847.5s | 723.172 |  | `v2_1_google__gemini-omni-1.1-flash_minimal_20261201.csv` |
| anthropic/claude-haiku-5.5_low | 77.10 | $0.0648 | 464.9s | 8.948 |  | `v2_1_anthropic__claude-haiku-5.5_low_20261126.csv` |
| tencent/hy4-flash_none | 76.66 | $0.0181 | 495.4s | 2.730 |  | `v2_1_tencent__hy4-flash_none_20261117.csv` |
| deepseek/deepseek-v4.1-flash-1017_none | 76.60 | $0.1308 | 143.9s | 5.751 |  | `v2_1_deepseek__deepseek-v4.1-flash-1017_none_20261201.csv` |
| deepseek/deepseek-v4.1-flash-1214_none | 76.54 | $0.0324 | 214.4s | 2.129 |  | `v2_1_deepseek__deepseek-v4.1-flash-1214_none_20261221.csv` |
| mistralai/mistral-5-nano_minimal | 76.28 | $0.0358 | 685.1s | 7.627 |  | `v2_1_mistralai__mistral-5-nano_minimal_20261217.csv` |
| particle-ai/particle-1:free_none | 76.10 | $0.0292 | 472.4s | 4.332 |  | `v2_1_particle-ai__particle-1:free_none_20261119.csv` |
| nex-agi/nex-ic_none | 75.66 | $0.2988 | 3549.9s | 341.237 |  | `v2_1_nex-agi__nex-ic_none_20261221.csv` |
| z-ai/glm-5.3-flashx-legal_minimal | 75.33 | $0.0929 | 906.5s | 27.575 |  | `v2_1_z-ai__glm-5.3-flashx-legal_minimal_20261201.csv` |
| z-ai/glm-5.4_minimal | 74.36 | $0.3000 | 143.6s | 14.851 |  | `v2_1_z-ai__glm-5.4_minimal_20261221.csv` |
| meta/muse-glimmer-1.5_minimal | 74.22 | $0.0799 | 171.7s | 4.764 |  | `v2_1_meta__muse-glimmer-1.5_minimal_20261221.csv` |
| google/gemini-3.5-flash-lite_none | 73.88 | $0.1184 | 127.1s | 5.320 |  | `v2_1_google__gemini-3.5-flash-lite_none_20261126.csv` |
| stepfun/step-3.7-flash_none | 73.48 | $0.2789 | 1847.5s | 185.946 |  | `v2_1_stepfun__step-3.7-flash_none_20261119.csv` |
| openai/gpt-6-luna_none | 73.00 | $0.0294 | 209.0s | 2.272 |  | `v2_1_openai__gpt-6-luna_none_20261126.csv` |
| google/gemma-4-31b-it_none | 72.08 | $0.0152 | 161.8s | 0.953 |  | `v2_1_google__gemma-4-31b-it_none_20261213.csv` |
| inclusionai/ling-3.2-flash:free_none | 71.24 | $0.0171 | 854.2s | 5.897 |  | `v2_1_inclusionai__ling-3.2-flash:free_none_20261117.csv` |
| google/gemini-omni-1.2-flash_low | 70.50 | $1.0893 | 4732.2s | 2156.976 |  | `v2_1_google__gemini-omni-1.2-flash_low_20261130.csv` |
| radixark/daisyrose-27b_none | 70.16 | $0.1155 | 2422.3s | 118.993 |  | `v2_1_radixark__daisyrose-27b_none_20261123.csv` |
| cerebras/qwen-3.8-27b_none | 69.72 | $0.1454 | 35.1s | 2.215 |  | `v2_1_cerebras__qwen-3.8-27b_none_20261212.csv` |
| nvidia/nemotron-3.5-super-vl:free_none | 69.10 | $0.0177 | 372.6s | 2.949 |  | `v2_1_nvidia__nemotron-3.5-super-vl:free_none_20261216.csv` |
| stepfun/step-5_low | 68.96 | $0.1530 | 607.8s | 41.853 |  | `v2_1_stepfun__step-5_low_20261130.csv` |
| qwen/qwen4-35b-a3b_none | 68.54 | $0.0288 | 307.1s | 4.060 |  | `v2_1_qwen__qwen4-35b-a3b_none_20261204.csv` |
| qwen/qwen4-35b-a3b_low | 67.94 | $0.0773 | 1506.0s | 54.933 |  | `v2_1_qwen__qwen4-35b-a3b_low_20261211.csv` |
| openai/gpt-4o_none | 67.86 | $0.4365 | 246.0s | 50.857 |  | `v2_1_openai__gpt-4o_none_20261208.csv` |
| dots-studio/dots-3-note-preview:free_none | 65.42 | $0.0379 | 2582.0s | 51.744 |  | `v2_1_dots-studio__dots-3-note-preview:free_none_20261119.csv` |
| juice/juice-1_none | 65.04 | $14.6575 | 2882.9s | 22713.543 |  | `v2_1_juice__juice-1_none_20261221.csv` |
| nex-agi/nex-n2.5-mini_none | 64.16 | $0.0127 | 540.7s | 3.836 |  | `v2_1_nex-agi__nex-n2.5-mini_none_20261117.csv` |
| thinkingmachines/inkling-2-mini_none | 64.02 | $0.0741 | 208.1s | 8.665 |  | `v2_1_thinkingmachines__inkling-2-mini_none_20261123.csv` |
| mistralai/pixtral-large-2502_none | 63.74 | $0.4466 | 737.1s | 187.256 |  | `v2_1_mistralai__pixtral-large-2502_none_20261123.csv` |
| openai/gpt-4o-mini_none | 58.22 | $0.0481 | 480.5s | 16.586 |  | `v2_1_openai__gpt-4o-mini_none_20261208.csv` |
| cerebras/inkling-2-small_none | 51.24 | $0.5077 | 2080.7s | 1005.234 |  | `v2_1_cerebras__inkling-2-small_none_20261211.csv` |
| inclusionai/lingsante-3.1-air-vl_none | 49.04 | $0.0188 | 543.2s | 10.611 |  | `v2_1_inclusionai__lingsante-3.1-air-vl_none_20261126.csv` |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free_none | 44.40 | $0.0206 | 581.3s | 14.995 |  | `v2_1_nvidia__nemotron-3-nano-omni-30b-a3b-reasoning:free_none_20261119.csv` |
| inclusionai/ling-3.2-air_none | 24.40 | $0.5524 | 5411.6s | 9262.191 |  | `v2_1_inclusionai__ling-3.2-air_none_20261201.csv` |
