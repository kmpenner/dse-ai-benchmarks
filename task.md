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

## 2. Demarquis Moss — Active Assignment (Human-Only)

### 🎯 Primary Task: Blind Qualitative HITL Rubric Evaluation
*Evaluate model qualitative behaviour blindly following Section 3 of [`demarquis_instruction_manual.md`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/demarquis_instruction_manual.md):*
- `[ ]` Open scored benchmark results: [`benchmark_results/greek_q_results_1787071894_scored.json`](file:///home/kmpenner/Cloud/gdrive/Research/SSHRC/IDG/benchmark_results/greek_q_results_1787071894_scored.json) and Latin Isidore scored runs.
- `[ ]` Score each anonymized model output across the 4 core scholarly criteria (1–5 scale):
  1. *Philological & Palaeographical Precision* (handling of uncials, ligatures, lunate sigmas, Nomina Sacra)
  2. *Gap & Lacuna Discipline* (abstention with `[...]` vs hallucination)
  3. *Orthographic Fidelity vs. Stuckness* (preservation of historical forms vs silent modernizing)
  4. *Output Integrity* (absence of loops, conversational padding, or corrupted markup)
- `[ ]` Record scores and qualitative evaluation notes in `resac2026/hitl_evaluations_q11.csv`.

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

