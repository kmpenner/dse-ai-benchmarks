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
| Greek (Vat.gr.2125 p. 11) | `transcription/XML Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml`, `<div subtype="diplomatic">` | `greek_q_transcriptions.json` | 1,290 chars | **CANONICITY PENDING KEN'S RULING** — see `resac2026/greek_gt_decision_memo.md`. Staged text is byte-identical to the frozen XML (verified by stream diff). Two readings (ΕΠΕΜΕΛΩΣ L130; overlined ΔΑΔ/ΘΣ) flagged for spot-check. |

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

**All Greek figures are PENDING the ground-truth ruling**
(`resac2026/greek_gt_decision_memo.md`). The table below is the re-scored state of
record (2026-08-29), against the **state C** GT (= frozen XML, 1,290 chars), run
`greek_q_transcriptions_results_1787590116_scored.json`:

| Model | CER | WER (gt-normalized) | note |
|---|---:|---:|---|
| google/gemini-3.1-pro-preview | 0.0388 | 0.117 | |
| google/gemini-3.7-flash | 0.0798 | 0.154 | blocked in the Aug 21 run; transcribes under state C staging |
| anthropic/claude-opus-4.8 | 0.1101 | 0.244 | |
| x-ai/grok-4.6 | 0.1225 | 0.293 | |
| openai/gpt-5.5 | 0.1310 | 0.301 | |
| openai/gpt-4o | 1.262 | 1.635 | degenerate loop, rep 0.984 |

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
