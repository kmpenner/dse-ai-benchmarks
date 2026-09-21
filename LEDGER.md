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
- **[2026-09-17]**: Benchmarked `unbiased/pareto` (formerly `stealth/union-alpha`) across the unified 13-task suite (73.12 overall composite; #1 rank in pure text philology at 92.95 mean across 10 tasks, 7.00 mean on 3 visual transcription tasks due to unsuppressible autoregressive scratchpad leakage on multimodal payloads). Registered run into `resac2026_clean_sweep.json` and generated updated heatmaps (`clean_chart_heatmap.png`, `clean_chart_heatmap_cost_latency.png`), leaderboard (`clean_chart_leaderboard.png`), and Pareto latency chart (`clean_chart_pareto_latency.png`).
- **[2026-09-16]**: Full rewrite of RESAC 2026 conference deliverables completed: `resac2026/RESAC_2026_paper.md` (41 KB academic paper covering multi-corpus gradient, 16-task editorial pipeline, 3-tier HITL architecture, forensic error taxonomy, Pareto frontiers, and pedagogical strategies) and `resac2026/RESAC_2026_slides.md` (12 slides with 16-minute timed speaker script, on-slide layouts, manuscript crop references, and technical Q&A cheat sheet). Also benchmarked `inclusionai/ling-3.0-flash-vl:free` on the 13-task suite (overall 39.38; revealed Coptic Unicode script drift on Greek uncials).
- **[2026-09-10]**: Benchmark-integrity audit of the clean suite (Ken raised gemma latency + identical-effort scores): two root causes found and fixed in code — (1) free-tier 429s left gemma-4-31b-it:free scored on only 2/13 tasks yet ranked 70.5 (survivorship bias); (2) `phase_bench`'s reasoning-escalation retry stores answers under the escalated effort's cache key, so later sweeps replayed identical answers/costs/latencies (fable-5.1 low = none, gpt-6-astra low = none, etc.). Chart builders now gate configs at ≥90% task coverage and drop cache-replay duplicates; withdrawn figures registered in `PROVENANCE.md` §5b. New runs verified 13/13: deepseek-v4.1-flash 70.5 / nex-pro:free 60.7 / nex-mini:free 36.0. Per-task Pareto charts re-laid-out (Aramaic|Greek|Latin columns). New chart: `clean_chart_heatmap_cost_latency.png` (score grid + log-scaled cost/latency columns; run cost = answer + judging billing, so free-target runs still bill for judging — nex-pro:free's $0.57 is judge tokens on its 34k–123k-char verbose answers).
- **[2026-09-05]**: Established Unified 16-Task Benchmark Suite with Comprehensive HITL Architecture (Ken Ruling); defined Demarquis's role as 3-tier Scholarly Quality Auditor (Diagnostic Validity, Judge Efficacy, Score Accuracy).
- **[2026-08-31]**: Greek ground-truth baseline finalized with Ken ruling (`ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ`, 1,287 chars); TEI XML master and benchmark files updated; 15 Greek runs re-scored; `PROVENANCE.md` updated.
- **[2026-08-31]**: Standardized Work Ledger (`LEDGER.md`) deployed to govern data provenance and research decisions.
- **[2026-08-29]**: Benchmark coherence pass completed; 20 runs re-scored; `PROVENANCE.md` registry finalized.
- **[2026-08-21]**: Latin and Aramaic benchmarks completed and documented in `resac2026/findings_*.md`.
