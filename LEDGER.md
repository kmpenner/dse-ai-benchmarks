# Work Ledger: SSHRC IDG — AI & Digital Scholarly Editing (RESAC 2026)

> **Governance Principle (AutomatED Work Ledger / TRACER Protocol):**
> Agents must read this file before acting. Do not reopen settled decisions without explicit user instruction. Do not unilaterally resolve open questions. Check changes against the verification gate before committing.

---

## 1. Source Hierarchy & Authority
*Defines which files govern this research project and which are ephemeral drafts.*

1. **Published Numbers of Record:** `resac2026/PROVENANCE.md` (The single authoritative registry mapping every published metric, CER, and WER to its exact benchmark run).
2. **Authoritative Benchmark Scores & Unified Suite:** `editio-bench/data/benchmarks.json` (the 13-task benchmark schema across Transcription, Collation, Translation, Lacuna Handling, Annotation, and Encoding) and scored runs (`_scored.json` / `resac2026/clean_suite_master.csv`, built by `scripts/build_clean_suite_report.py` from `editio-bench/resac2026_clean_sweep.json`). Supersedes `dss_benchmark_35models_16tasks.csv` (2026-09-07; archived under `archive/superseded_16task_master_suite/`, see its README for why: the transcription column never had a real image attached, cost/latency permanently excluded the visual tasks, and the judge panel changed three times without any row recording which).
3. **Manuscript Ground Truth:** 
   - Aramaic (4Q530): `raw/corpora/aramaic_4q530/4Q530.txt` (Word tokens) / `scripts/parse_tei_4q530.py` / DJD 31 Planche II composites (`raw/images/`).
   - Greek (Q / Codex Marchalianus): `raw/corpora/greek_q/Vat.gr.2125_0029_pa_0011_m_correct.xml` (State C diplomatic tier; 1,287 chars) / `editio-bench/data/benchmarks.json`.
   - Latin (Isidore): `raw/corpora/latin_isidore_isaiah/Vat.lat.629_0016_fa_0003v_correct.xml` / `prompts/latin_isidore.md`.
4. **Encoding & Sigla Rules:** `AGENTS.md` (DJD I / DJD 31 TEI/EpiDoc conventions).
5. **Drafts / Presentation (Non-authoritative):** Historical archives (`archive/`), legacy scratch scripts, unreferenced markdown memos.

---

## 2. Settled Decisions (Locked Baseline)
*Do NOT revisit or alter without explicit user directive.*

- **[2026-09-05] Unified 16-Task Benchmark Suite with Comprehensive HITL Architecture (Ken Ruling)**: Benchmarking is not divided into separate automated and human tracks. All 16 tasks (text philology and visual manuscript transcription) constitute a single unified benchmark suite. The Human-in-the-Loop (Lead URA: Demarquis Moss) operates as the system-wide Scholarly Quality Auditor across three mandatory verification gates:
  1. *Gate 1 (Diagnostic Validity)*: Verify that each test prompt and its provided ground truth/reference data are genuinely diagnostic of authentic philological competence rather than trivial or arbitrary knowledge.
  2. *Gate 2 (Judge Prompt Efficacy)*: Verify that the automated scoring judges' prompts and rubrics (0–100 scale, formal stuckness penalties, lacuna discipline) are effective, discerning, and robust against formatting tricks or confident hallucinations.
  3. *Gate 3 (Score Accuracy & Calibration)*: Audit and calibrate automated scoring results against human expert judgment, establishing inter-annotator reliability between human scholarship and LLM judges.
- **[2026-08-31] Greek Ground Truth Settled (Ken Ruling)**: State C adopted as canonical ground truth for Codex Marchalianus (*Vat. gr. 2125* p. 11), with heading verbatim `ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ` (omitting article `ΤΩΝ` in diplomatic tier; 1,287 chars). Master XML and benchmark packages synchronized; all runs re-scored (Gemini 3.1 Pro CER: 0.0365).
- **[2026-08-29] Benchmark Coherence Pass Complete**: All 20 benchmark runs re-scored with incomplete-capture gate (<0.8 length ratio) and normalized edition WER. Authoritative data registered in `resac2026/PROVENANCE.md`.
- **[2026-08-21] Core Research Framing**: The research is *not* about human failure in transcription. Humans establish ground truth; human error rates are recorded for audit posterity, not as the primary thesis.
- **[2026-08-21] Latin Allograph Folding**: `score_transcription.py`'s `LATIN_FOLD` (folding case, combining marks, dotless ı, and r rotunda ꝛ) is the locked evaluation standard.
- **[2026-08-21] 4Q530 Aramaic Pipeline**: Segmented reconstructed column units composite fragment photographs per `composite_layout.json` via `build_composite.py`. Colour exposure runs are retained strictly as a hallucination control (blank ink test).
- **[2026-08-21] 4Q530 Word Tokenization**: Word division is derived from `4Q530.txt` because TEI XML `<w>` elements represent morphemic units, not word tokens.
- **[2026-08-20] Scorer Gate Policies**: Content-policy filtered / blocked units are tallied separately and left unscored rather than penalizing CER/WER arbitrarily.

---

## 3. Active Constraints & Inviolable Policies
*Boundaries that all agent work must strictly preserve.*

- 🔒 **Unified Suite Integrity**: All tasks (1–13 philological, 14–16 multimodal visual) must be maintained and evaluated in the unified framework (`editio-bench/data/benchmarks.json`).
- 🔒 **HITL Three-Tier Verification Gate**: Every benchmark task and evaluation rubric must pass human verification for diagnostic validity, judge rubric efficacy, and score calibration before results are cited as authoritative in conference deliverables.
- 🔒 **Data Provenance**: Every statistic, table, or chart in conference drafts must cite its run ID and entry from `resac2026/PROVENANCE.md`.
- 🔒 **No Metric Tampering**: Never modify scoring parameters or fold rules in `score_transcription.py` without re-scoring and documenting the entire 20-run suite.
- 🔒 **DJD Sigla Standards**: Transcriptions and TEI encodings must follow the sigla mapping defined in `AGENTS.md`.

---

## 4. Open Questions & Unresolved Issues
*Items deliberately left open. Flag to leave alone rather than "helpfully" resolving.*

- [RESOLVED 2026-09-16]: RESAC 2026 conference paper (`resac2026/RESAC_2026_paper.md`) and 12-slide presentation script (`resac2026/RESAC_2026_slides.md`) drafted and synchronized against authoritative data in `resac2026/PROVENANCE.md` and `resac2026/clean_suite_master.csv`.
- ⚠️ **[OPEN - AWAITING AUDIT REVIEW]**: Human-in-the-Loop 3-gate audit sign-off with Demarquis Moss on the drafted conference paper and slide deck prior to panel rehearsal.

---

## 5. Active Milestone & Next Target
*The immediate focus of the next work session.*

- **Current Milestone**: Final human review pass with Demarquis on `RESAC_2026_paper.md` and rehearsal of the 16-minute slide deck (`RESAC_2026_slides.md`).
- **Verification Gate**: Ensure all drafted figures, tables, and CER/WER claims match `resac2026/PROVENANCE.md` exactly, backed by Demarquis's verified audit.
- **Target Deadline**: RESAC 2026 Conference (Sept 25–26, 2026; Presentation: Sat Sept 26, 1:30–3:00 PM, Panel 4).

---

## 6. Recent Workstream Ledger
- **[2026-09-22, late]**: The RESAC paper (`resac2026/RESAC_2026_paper.md`) is rewritten around the "from author to editor" outline in 11 sections: pace shift, method and audit, 90/10/1 cascade, damage gradient, per-task model choice, speed/cost/effort, shaping stages (with the HITL gates as their formal version; calibration covers 2 of 16 audit rows), role elevation, Digital Methods course, dated recommendations, and conclusion, plus references. The slide script is split between Ken and Demarquis, and a Slides artifact deck with speaker notes was published. Claims corrected everywhere they appeared (outline, script, deck, paper):
  - "Initial Greek CER 12–15%" is replaced by State A re-scored (best 0.095) → State C 0.0365.
  - "Higher reasoning effort scored lower" now applies only to the three leading models. Six of the eleven models with multiple settings gained 1–7 points at a higher setting (e.g. GPT-6 Luna 64.4 → 70.5), but none reached the leading group.
  - Gemini 3.7 Flash also ran with reasoning off (78.1), which scored below low (80.4).
  - `PROVENANCE.md` §5c recall caveat: no diplomatic transcription of either page is published; the editions are normalized (Ken).
- **[2026-09-22, night]**: No-image-claim gate (`PROVENANCE.md` §5d). mimo-v2.6-flash (none) answered the Aramaic image task with "no image file has actually been attached", and two of three text-only judges scored it 100 as "epigraphic restraint". The image was delivered: the cached call used 572 prompt tokens, matching three fresh re-sends with the image (all transcribed), versus 228 text-only. So the model made a false claim; the run is not invalid. `phase_bench.py` now marks such answers `declined: claims no image attached`, skips the judges and scores them **0**. The image is always sent, so denying it is a failed task (Ken; this was first applied as N/A). `scripts/regate_no_image_claims.py` applied this retroactively: that row → 0, and mimo-v2.6-flash (none) goes 60.88 → 53.19 (13/13). `score_visual_cer.py` now flags these rows as declined and adds a separate `claims_no_image` column, so blank-leather abstention stays distinct and creditable. It also catches "cannot perform this transcription". A scan of all 450 image-task answers found no other case. Charts and master CSV rebuilt; Aramaic visual mean 8.9 → 7.0; the frontier is unchanged. The judge rubric was left as is, so past and future runs are judged identically; the gate is applied in code.
- **[2026-09-22, evening]**: RESAC talk restructured from Ken's handwritten notes into `resac2026/RESAC_2026_outline.md` (11 slides, ~15:45). The thesis is "from author to editor": AI moves every team member up one rung (computer ← R.A. work, R.A. ← supervisor work), and human effort concentrates in the shaping stages at the start and end of a project. Ken's inputs: Demarquis took 4–5 h to transcribe a Greek page by hand vs. ~20 min to check the AI's draft; lemma/MSD checking is 5–10× faster; 90/10/1 (AI right / R.A. revises / escalated to supervisor) is presented as a rough impression; the teaching slide is the Digital Methods course (10 edition phases, each taught three ways: by hand, pre-AI tools, LLMs). Outline figures are recomputed on the 57-config suite. The outline lists paper/slide claims to drop, including phase means 38.6–88.4 (not in any results file) and the unsourced "40% less crack confabulation". **Bug (fixed later the same day, see next entry):** `mimo-v2.6-flash (none)` scored 100 on `trans-aramaic-4q530-f2ii` for answering "no image has actually been attached". **Greek GT (resolved, Ken):** the 2026-09-21 Drive edit had `ΘΑΝΕ<hi rend="ovelrine">Ι</hi>Ι` (commit 9064a5a). Corrected to `ΘΑΝΕ<hi rend="overline">Ι</hi>`, with a suspension overline on Ι for final Ν, parallel to `<hi rend="overline">ΤΩ</hi>`. The diplomatic layer is now 1,309 chars (whitespace-stripped XML text). The staged benchmark GT (`greek_q_transcriptions.json`, `benchmarks.json`) has not been regenerated from it.
- **[2026-09-22]**: Benchmarked `anthropic/claude-opus-5.5` (low) on the 13-task clean suite: 76.19 overall, 13/13 answered, $0.7808, 359.5 s total latency; tiebreak fired on 7/13 tasks. Registered it plus grok-4.7 (74.0), mimo-v2.6-pro (69.96, 12/13), mimo-v2.6-pro-ultraspeed (62.0, 12/13) and mimo-v2.6-flash (54.42) in `resac2026_clean_sweep.json` (full 2026-09-21 runs; the 2026-09-22 mimo files are 1–3-task partial reruns and are NOT merged). All `clean_chart_*.png` regenerated; none of the five is on a Pareto frontier. Added deterministic CER for the three image tasks (`scripts/score_visual_cer.py` → `resac2026/clean_suite_visual_cer.csv`, merged into `clean_suite_master.csv` as `CER: Greek/Latin/Aramaic`) after finding the judge panel spreads 70–96 over Latin answers with identical letters; Greek CER counts majuscule only (unlabelled minuscule normalized editions otherwise matched GT). Findings: Greek/Latin letter identification is near-saturated (top configs CER 0.00–0.03), Aramaic unsolved (best 0.66). `phase_bench.py` now prints per-task progress; `editio-bench/.venv` created. Pulled Drive edits (2026-09-21) to Greek GT XML, `RESAC_2026_slides.md`, and the Slides deck before mirroring.
- **[2026-09-22, later]**: Charts rebuilt after a parallel session registered seven more configs at 17:52 (gpt-6-sol none 73.0; gpt-6-luna none 64.38 / low 70.54; none-effort grok-4.7, mimo-v2.6-pro/-flash/-pro-ultraspeed). 75 configs, 57 charted; gpt-6-luna (none) joins the latency frontier; mimo-v2.6-pro (none) gated out (10/13 scored). CER scorer fixes: Coptic look-alike majuscule (U+2C80–2CB1) now folded to Greek (mimo-v2.6-pro none 1.0→0.128, claude-opus-4.7 none 0.864→0.016) and wider refusal detection (10 answers newly flagged `declined`). Greek transcription listing now built by `scripts/build_greek_transcriptions.py`.
- **[2026-09-22, later]**: `generate_interactive_dashboard.py` now reads `clean_suite_master.csv` (chart-eligible configs, one point per model × effort) instead of the frozen 31-model grok/minimax panel; its hard-coded "Key Takeaway" figures (Gemini 3.7 Flash 82.1 / 2.8 s; DeepSeek v4 Flash $0.0001/task) came from that panel and were removed. Legacy `chart_*.png`, `test_*_with_cost_time.png`, `interactive_3d_chart*.html` and `generate_benchmark_charts.py` moved to `archive/superseded_31model_panel_charts/` (README maps each to its clean-suite equivalent). `dss_benchmark_31models_13tasks.csv` stays in place (root rescore scripts read it).
- **[2026-09-21]**: Model-alias record (Ken): `stealth/ox-alpha` was the internal testing name for `z-ai/glm-5.3-flash` (GLM-5.3-Flash). No published deliverable cites the codename — `PROVENANCE.md`, `clean_suite_master.csv`, and the RESAC paper list the model only under its public slug. The codename remains in raw run JSONs under `benchmark_results/` (Aramaic 4Q530, Greek Q, Latin Isidore runs) and in the `run_greek_q_benchmark.py` model-config dicts; raw artifacts are left unedited to preserve the provenance chain.
- **[2026-09-17]**: Benchmarked `unbiased/pareto` (formerly `stealth/union-alpha`) across the unified 13-task suite (73.12 overall composite; #1 rank in pure text philology at 92.95 mean across 10 tasks, 7.00 mean on 3 visual transcription tasks due to unsuppressible autoregressive scratchpad leakage on multimodal payloads). Registered run into `resac2026_clean_sweep.json` and generated updated heatmaps (`clean_chart_heatmap.png`, `clean_chart_heatmap_cost_latency.png`), leaderboard (`clean_chart_leaderboard.png`), and Pareto latency chart (`clean_chart_pareto_latency.png`).
- **[2026-09-16]**: Full rewrite of RESAC 2026 conference deliverables completed: `resac2026/RESAC_2026_paper.md` (41 KB academic paper covering multi-corpus gradient, 16-task editorial pipeline, 3-tier HITL architecture, forensic error taxonomy, Pareto frontiers, and pedagogical strategies) and `resac2026/RESAC_2026_slides.md` (12 slides with 16-minute timed speaker script, on-slide layouts, manuscript crop references, and technical Q&A cheat sheet). Also benchmarked `inclusionai/ling-3.0-flash-vl:free` on the 13-task suite (overall 39.38; revealed Coptic Unicode script drift on Greek uncials).
- **[2026-09-10]**: Benchmark-integrity audit of the clean suite (Ken raised gemma latency + identical-effort scores): two root causes found and fixed in code — (1) free-tier 429s left gemma-4-31b-it:free scored on only 2/13 tasks yet ranked 70.5 (survivorship bias); (2) `phase_bench`'s reasoning-escalation retry stores answers under the escalated effort's cache key, so later sweeps replayed identical answers/costs/latencies (fable-5.1 low = none, gpt-6-astra low = none, etc.). Chart builders now gate configs at ≥90% task coverage and drop cache-replay duplicates; withdrawn figures registered in `PROVENANCE.md` §5b. New runs verified 13/13: deepseek-v4.1-flash 70.5 / nex-pro:free 60.7 / nex-mini:free 36.0. Per-task Pareto charts re-laid-out (Aramaic|Greek|Latin columns). New chart: `clean_chart_heatmap_cost_latency.png` (score grid + log-scaled cost/latency columns; run cost = answer + judging billing, so free-target runs still bill for judging — nex-pro:free's $0.57 is judge tokens on its 34k–123k-char verbose answers).
- **[2026-09-05]**: Established Unified 16-Task Benchmark Suite with Comprehensive HITL Architecture (Ken Ruling); defined Demarquis's role as 3-tier Scholarly Quality Auditor (Diagnostic Validity, Judge Efficacy, Score Accuracy).
- **[2026-08-31]**: Greek ground-truth baseline finalized with Ken ruling (`ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ`, 1,287 chars); TEI XML master and benchmark files updated; 15 Greek runs re-scored; `PROVENANCE.md` updated.
- **[2026-08-31]**: Standardized Work Ledger (`LEDGER.md`) deployed to govern data provenance and research decisions.
- **[2026-08-29]**: Benchmark coherence pass completed; 20 runs re-scored; `PROVENANCE.md` registry finalized.
- **[2026-08-21]**: Latin and Aramaic benchmarks completed and documented in `resac2026/findings_*.md`.
