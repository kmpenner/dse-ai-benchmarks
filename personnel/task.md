# Project Task List: Phase 1 & Y1 Q1 Milestones
**SSHRC IDG:** *Generative AI in Digital Humanities Research Methodology*  
**Supervising PI:** Dr. Ken Penner  
**Lead URA:** Demarquis Moss  
**Last Updated:** 2026-08-29 (Ground Truth Frozen & RESAC 2026 Paper/Slides Drafted)

---

## 1. Project Milestone & Corpus Setup Tracker

### Administrative & Setup
- `[x]` Open research account fund code at StFX Research Office (`R0253025`)
- `[x]` Finalize budget allocations for Year 1 student salaries and LLM API credits
- `[x]` Set up project repository on GitHub: `dse-ai-benchmarks`
- `[x]` Configure OpenRouter API unified gateway (`.env` credentials & routing)

### Personnel & Onboarding (Y1 Q1)
- `[x]` Adjust hiring plan: Replace PhD RA role with URA position for Demarquis + reallocate budget to LLM API credits
- `[x]` Recruit Undergraduate Research Assistants (URAs)
  - `[x]` Draft job posting ([`hiring_undergrad_ra.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/hiring_undergrad_ra.md))
  - `[x]` Hire Demarquis Moss as Lead URA
  - `[x]` Finalize contract and onboarding (HR confirmed 2026-08-04)
  - `[x]` Publish RA manual ([`demarquis_instruction_manual.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/demarquis_instruction_manual.md))

### Ground Truth Data & Manuscript Corpus Setup (ALL FROZEN)
- `[x]` **Aramaic Corpus (4Q530 - *Book of Giants*): [FROZEN]**
  - `[x]` Two-Tier TEI XML transcription with `<respStmt>` & `<revisionDesc>` ([`transcription/XML Transcription/4Q530-1.xml`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/transcription/XML%20Transcription/4Q530-1.xml))
  - `[x]` Synchronize master XML with `transcription/data/raw_xml/4Q530-1.xml`
  - `[x]` Corrected morphemic tokenization in col. ii lines 7–8 (`[גנת]ה` and `גנת-ה` for `גנתה`)
  - `[x]` Verified English translation & morphological alignment CSV ([`4Q530-MSD.csv`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/4Q530-MSD.csv))
  - `[x]` Standardized benchmark parser with 14 units / 692 benchmarkable words ([`parse_tei_4q530.py`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/parse_tei_4q530.py))
  - `[x]` Executed colour and infrared multi-model benchmarks ([`resac2026/findings_aramaic_4q530.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/findings_aramaic_4q530.md))
- `[x]` **Greek Corpus (Codex Marchalianus Vat. gr. 2125 / Q, p. 11): [FROZEN]**
  - `[x]` Native Vatican IIIF master scan retrieved ([`transcription/Vat.gr.2125_0029_pa_0011_m.jpg`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/transcription/Vat.gr.2125_0029_pa_0011_m.jpg))
  - `[x]` Canonical Two-Tier TEI XML ground truth (diplomatic with 40 `<lb/>` + normalized edition) ([`transcription/XML Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/transcription/XML%20Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml))
  - `[x]` Synchronize master Greek XML with `transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m_correct.xml`
  - `[x]` Standardized benchmark JSON datasets generated ([`greek_q_correct.json`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/greek_q_correct.json), [`greek_q_transcriptions.json`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/greek_q_transcriptions.json))
  - `[x]` 30 consensus collation loci resolved and closed ([`resac2026/collation_worksheet_Q11.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/collation_worksheet_Q11.md))
  - `[x]` Quantitative CER / WER scored against diplomatic layer ([`score_greek_q.py`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/score_greek_q.py))
- `[x]` **Latin Corpus (Isidore *De Ortu et Obitu Patrum*, Vat.lat.629 f. 3v): [FROZEN]**
  - `[x]` Target manuscript and Chaparro Gómez (1985) critical edition verified
  - `[x]` Master facsimile retrieved ([`transcription/Vat.lat.629_0016_fa_0003v.jpg`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/transcription/Vat.lat.629_0016_fa_0003v.jpg))
  - `[x]` Master TEI XML transcription completed with long-s (`ſ`), `<choice>`, `<respStmt>`, `<revisionDesc>` ([`transcription/XML Transcription/Vat.lat.629_0016_fa_0003v.xml`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/transcription/XML%20Transcription/Vat.lat.629_0016_fa_0003v.xml))
  - `[x]` Synchronize master Latin XML with `transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml`
  - `[x]` Scored and analyzed across 3 benchmark runs ([`resac2026/findings_latin_isidore.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/findings_latin_isidore.md))

---

## 2. Demarquis Moss — Active Assignment: Scholarly HITL Quality Auditor

### 🎯 Primary Responsibility: System-Wide Validation of the Unified 16-Task Benchmark Suite
Demarquis acts as the scholarly human validation gate for the unified digital editing benchmark suite (`editio-bench/data/benchmarks.json` / `resac2026/dss_benchmark_35models_16tasks.csv`). His mission is to guarantee that the automated evaluation system is academically sound, diagnostic, and trustworthy.

#### Gate 1: Diagnostic Verification of Tasks & Provided Data
*Audit the test prompts and reference data across the 16 tasks in `editio-bench/data/benchmarks.json` to confirm they test genuine philological competence rather than trivial recall:*
- `[ ]` **Phase 1 Tasks (Transcription: Greek, Latin, Aramaic)**: Verify that provided crops (`crop_greek_marchalianus_p11_lines1_4.jpg`, `crop_latin_vatlat629_f3v_lines1_4.jpg`, `crop_aramaic_4q530_frag6.jpg`) and text prompts present real epigraphic challenges (uncials, ligatures, suspensions like `p̄phe`/`ierl̄m`, damaged leather margins).
- `[ ]` **Phase 2 Tasks (Collation: Greek Vitae, Latin Isidore, Aramaic Giants Parallels)**: Verify that apparatus prompts and base-text alignments correctly isolate authentic textual variants (additions, omissions, substitutions).
- `[ ]` **Phase 3 Tasks (Translation & Lacunae: Siloam Miracle, Seraphim Vision, 4Q530 Tree Vision)**: Confirm ground-truth translations reflect current critical editions (Schermann 1907, Chaparro Gómez 1985, DJD 31) and properly bracket conjectural restorations.
- `[ ]` **Phase 4 Tasks (Annotation & TEI Encoding: Greek MSD/lemma, Latin abbreviations, Greek `<teiHeader>`)**: Verify that grammatical parses and XML schemas comply with TEI P5 standards.

#### Gate 2: Efficacy Verification of Scoring Judges' Prompts & Rubrics
*Audit the scoring prompts and rubrics in `benchmarks.json` used by the LLM judges (Minimax M3, Grok 4.6, Gemini 3.8 Flash):*
- `[ ]` Verify that rubrics enforce heavy penalties for **Formal Stuckness** (silently modernizing historical allographs or spelling anomalies into standard modern forms).
- `[ ]` Verify that rubrics heavily penalize **Hallucination of Certainty** over text gaps and lacunae (`[...]`).
- `[ ]` Verify that rubrics award full credit for **Epigraphic Restraint** (refusing to hallucinate text that is physically cropped off or eroded).
- `[ ]` Ensure scoring instructions produce parseable 0–100 integer scores without ambiguous intermediate formatting.

#### Gate 3: Score Accuracy & Calibration Auditing (Sampling the 35 Models)
*Sample and verify model outputs across the benchmark to establish human-judge inter-rater reliability:*
- `[x]` **Task 1 (Visual Greek Q11)**: Scored 17 models on 4 scholarly criteria; identified leaders (Gemini 3.1 Pro, Flash 3.7) and failure modes (Grok 4.6 stuckness, GPT-4o loops, GPT-5.6 truncation) ([`resac2026/hitl_evaluations_q11.csv`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/hitl_evaluations_q11.csv)).
- `[ ]` **Task 6 / 15 (Latin Isidore Transcription & Annotation)**: Audit judge scores on high-performing (Gemini 3.1 Pro, Claude Opus 4.8) vs struggling models; check whether the judge correctly penalizes unexpanded abbreviations or modern `f` substitutions for long-s (`ſ`).
- `[ ]` **Task 10 / 16 (Aramaic 4Q530 Transcription & Vision)**: Verify that judges give low scores to models hallucinating unpreserved Enochic text and reward honest abstention (`[...]`).
- `[ ]` **Downstream Philology Tasks (Collation, Translation, TEI Encoding)**: Sample 5 diverse models (e.g. Gemini 3.1 Pro, GPT-5.5, Claude Opus 4.8, Qwen 3.8 Max, Gemma 4 31B); assign human audit score (0–100); record agreement/discrepancies in `resac2026/hitl_comprehensive_audit.csv`.

---

## 3. Computational & Conference Deliverables Tracker (AI Assisted)

### 🎯 Multi-Run Benchmark Replication & Scorecard Synthesis
- `[x]` Execute multi-run vision benchmarks across Latin, Greek, and Aramaic.
- `[x]` Enforce **Length Ratio Rule** ($< 0.80$ flagged as incomplete capture).
- `[x]` Synthesize cross-corpus comparative scorecard ([`monday_debrief_deliverables.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/monday_debrief_deliverables.md)).

### 🎯 RESAC 2026 Conference Materials
- `[x]` Conference schedule audited: **Saturday, Sept 26, 2026 (1:30 PM – 3:00 PM)**, Panel 4 (*Teaching, Technology, and the Future of Religious Studies*).
- `[x]` Conference paper restructured around **The Script & Damage Gradient** and condensed for 12–15 min spoken delivery (~1,850 words) ([`resac2026/RESAC_2026_paper.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/RESAC_2026_paper.md)).
- `[x]` 14-slide conference presentation deck and speaker notes generated ([`resac2026/RESAC_2026_slides.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/resac2026/RESAC_2026_slides.md)).
- `[x]` Institutional acknowledgments and open-access facsimile citations formatted (SSHRC IDG `R0253025`, BAV IIIF, IAA).
