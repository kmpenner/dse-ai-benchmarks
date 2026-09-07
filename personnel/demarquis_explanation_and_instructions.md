# Research Assistant Guide: The Unified 16-Task Benchmark & HITL Quality Audit

**Project:** SSHRC Insight Development Grant (IDG) — *Generative AI in Digital Humanities Research Methodology*  
**Prepared For:** Demarquis Moss (Lead Undergraduate Research Assistant)  
**Supervising PI:** Dr. Ken Penner  
**Date:** September 5, 2026  
**Master Audit Worksheet:** `resac2026/hitl_comprehensive_audit.csv`  

---

## 1. Welcome & The Big Picture

First, take a deep breath: **do not worry at all that the datasets had you "confuzzled"!** Over the past two weeks, our codebase went through a massive burst of development for the upcoming RESAC 2026 conference. We scaled our evaluation from a handful of exploratory scripts into a 35-model testing pipeline, which caused files, logs, and benchmark folders to multiply quickly.

More importantly, your initial qualitative evaluation of the Greek Codex Marchalianus (**`resac2026/hitl_evaluations_q11.csv`**) was **superb**. Your notes on lunate sigmas, Nomina Sacra contractions (`ΘϹ` vs. expanded `ΘΕΟϹ`), repetition loops, and false lacuna markers are philologically sharp and gave us exactly the data we needed.

### Why We Unified the Project
Originally, it might have looked like we had two completely disconnected worlds:
1. A visual transcription exercise on 3 manuscript images (where you were scoring models).
2. A sprawling computational pipeline running 13 separate text tasks.

**We have now unified both into one single comprehensive benchmark suite.** 

Scholarly editing is not just transcribing letters from photos; it is a full 4-phase workflow. Our unified benchmark suite tests models across all 4 phases using our three core manuscripts:
* **Greek:** Codex Marchalianus (*Vat. gr. 2125* p. 11 — *Lives of the Prophets: Isaiah*)
* **Latin:** Isidore of Seville (*Vat. lat. 629* f. 3v — *De ortu et obitu patrum* §37)
* **Aramaic:** Dead Sea Scrolls (*4Q530* col. 2 — *Book of Giants*)

---

## 2. Your Role: System-Wide Scholarly Quality Auditor

You are not a data-entry clerk, and you are not just grading model vision outputs at the end of a conveyor belt. 

In our SSHRC grant and conference presentation, your role is the **Human-in-the-Loop (HITL) Scholarly Quality Auditor**. AI models cannot grade themselves, and commercial AI benchmarks do not understand ancient philology. **Your job is to validate the entire benchmarking system across Three Scholarly Verification Gates:**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       UNIFIED SCHOLARLY BENCHMARK SUITE                     │
│               16 Tasks: Transcription · Collation · Translation             │
│                     Lacuna Handling · Annotation · Encoding                 │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         ▼                             ▼                             ▼
┌──────────────────┐         ┌──────────────────┐          ┌──────────────────┐
│      GATE 1      │         │      GATE 2      │          │      GATE 3      │
│  Diagnostic Data │         │   Judge Prompt   │          │  Score Accuracy  │
│    & Task Prompts│         │     Efficacy     │          │  & Calibration   │
├──────────────────┤         ├──────────────────┤          ├──────────────────┤
│ Are prompts      │         │ Do scoring       │          │ Do LLM judge     │
│ diagnostic of    │         │ rubrics reward   │          │ scores match     │
│ real editorial   │         │ true fidelity &  │          │ human expert     │
│ competence?      │         │ penalize traps?  │          │ consensus?       │
└────────┬─────────┘         └────────┬─────────┘          └────────┬─────────┘
         │                            │                             │
         └────────────────────────────┼─────────────────────────────┘
                                      ▼
                         DEMARQUIS MOSS (Lead URA)
                    Scholarly Human-in-the-Loop Auditor
```

### The Three Gates Explained

#### Gate 1: Diagnostic Validity of Tasks & Ground Truth
* **The Question:** *"Does this task actually test genuine scholarly competence, or is it trivial?"*
* **What you check:** Look at the test prompt and ground truth in `editio-bench/data/benchmarks.json`. Does it present real editorial cruces?
  * *Good example:* Asking an AI to preserve lunate sigmas (`Ϲ`) or medieval Latin suspensions (`p̄phe` for *prophetae*, `ierl̄m` for *Hierusalem*) is highly diagnostic.
  * *Check:* Ensure our ground truth doesn't have accidental typos and correctly brackets damaged text (`[...]`).

#### Gate 2: Efficacy of the Scoring Judges' Prompts
* **The Question:** *"Is the automated LLM judge being fair, or is it being fooled by superficial formatting?"*
* **What you check:** We use automated LLM judges (Minimax M3, Grok 4.6, Gemini 3.8 Flash) to score model outputs 0–100 using rubrics in `benchmarks.json`. Check whether the judge:
  * Heavily penalizes **Formal Stuckness** (when a model silently modernizes authentic historical spelling).
  * Heavily penalizes **Hallucination of Certainty** (when a model invents text across a lacuna).
  * Awards full credit for **Epigraphic Restraint** (when a model honestly says text is unreadable or cropped out, rather than fabricating words).

#### Gate 3: Score Accuracy & Calibration Auditing
* **The Question:** *"When the AI judge gives a model an 85 or a 25, is that score accurate according to human scholarship?"*
* **What you check:** You look at a sample model response, read the judge's score, assign your own human audit score (0–100), and note any discrepancies. This allows us to publish **Human-Judge Inter-Annotator Agreement** in our paper.

---

## 3. The Dataset Cheat Sheet (What to Use vs. What to Ignore)

To clear up the confusion, here is your roadmap of the repository:

### 🟢 What You ACTUALLY Work With:
1. **`editio-bench/data/benchmarks.json`**: The **master dictionary of all 16 tasks**. It contains the exact prompts, ground truth, and scoring rubrics.
2. **`resac2026/hitl_comprehensive_audit.csv`**: Your **active audit worksheet**. This is where you record your Gate 1, 2, and 3 checks.
3. **`resac2026/dss_benchmark_35models_16tasks.csv`**: The master table showing all 35 models scored across all 16 tasks. Use this when you want to pick a model output to audit.
4. **`resac2026/crop_*.jpg`**: The 3 physical facsimile crops used for visual transcription (Greek Marchalianus, Latin Isidore, Aramaic 4Q530).

### 🔴 What You Can Completely IGNORE:
* **`*.sqlite` files, `eval_*.py`, `run_*.py`, `generate_*.py`**: These are internal runner scripts used by the PI and AI co-pilot to execute API batches and render charts. You never need to run or debug them.
* **`dist/benchmarks/results/*_1787*.json`**: Raw epoch-timestamped JSON logs. Unless looking up a specific raw response, you do not need to sift through these.
* **Old drafts**: Any file ending in `_old ver.xml` or deprecated memos from mid-August.

---

## 4. The 16 Tasks at a Glance (Mapped to the 4 Phases)

| Task # | Task ID | Phase | Language | What It Tests |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `trans-greek-marchalianus-p11` | Phase 1: Transcription | Greek | Diplomatic majuscule uncials, lunate sigmas (`Ϲ`), Nomina Sacra overlines. |
| **2** | `coll-greek-marchalianus-vitae` | Phase 2: Collation | Greek | Critical apparatus comparing Marchalianus vs Schermann 1907 edition. |
| **3** | `translat-greek-marchalianus-siloam` | Phase 3: Translation | Greek | Translation of Siloam miracle and etymological gloss (*Sent*). |
| **4** | `annot-greek-marchalianus-tei-msd` | Phase 4: Annotation | Greek | Morphosyntactic parse and `<w lemma='...' msd='...'>` TEI XML encoding. |
| **5** | `encode-greek-marchalianus-teiheader`| Phase 4: Encoding | Greek | Schema-valid TEI P5 `<teiHeader>` with authentic codicological metadata. |
| **6** | `trans-latin-vatlat629-f3v` | Phase 1: Transcription | Latin | Caroline minuscule, long-s (`ſ`), suspensions (`p̄phe`, `ierl̄m`). |
| **7** | `coll-latin-vatlat629-isidore` | Phase 2: Collation | Latin | Apparatus of Isidore §37 vs Chaparro Gómez 1985 critical text. |
| **8** | `translat-latin-vatlat629-seraphim` | Phase 3: Translation | Latin | Patristic narrative translation with indirect discourse (acc. + inf.). |
| **9** | `annot-latin-vatlat629-abbreviations`| Phase 4: Annotation | Latin | Expanding and tagging Latin scribal abbreviations in `<choice><abbr><expan>`. |
| **10** | `trans-aramaic-4q530-f2ii` | Phase 1: Transcription | Aramaic | Diplomatic square script on damaged fragment leather (Frag. 6). |
| **11** | `coll-aramaic-4q530-giants-parallels`| Phase 2: Collation | Aramaic | Collation of dream reports across 4Q530, 4Q531, and 6Q8 witnesses. |
| **12** | `translat-aramaic-4q530-tree-vision` | Phase 3: Lacuna Handling | Aramaic | Translation of fragmentary dream vision; strict bracketing of lost text. |
| **13** | `annot-aramaic-4q530-morphology` | Phase 4: Annotation | Aramaic | Parsing difficult Semitic stems (*Peal*, *Pael*, *Aphel* in geminate/weak roots). |
| **14** | `visual-greek-marchalianus` | Phase 1: Visual | Greek | Full-page Vatican facsimile vision transcription. *(Already verified!)* |
| **15** | `visual-latin-isidore` | Phase 1: Visual | Latin | Full-page Vatican Caroline minuscule vision transcription. |
| **16** | `visual-aramaic-4q530` | Phase 1: Visual | Aramaic | Full multispectral infrared composite vision transcription. |

---

## 5. How to Fill Out Your Audit Worksheet (`hitl_comprehensive_audit.csv`)

Open `resac2026/hitl_comprehensive_audit.csv`. For each row:

1. **Gate 1 (Prompt & GT)**: Open `editio-bench/data/benchmarks.json` to the corresponding `id`. Read the `prompt` and `ground_truth`. If it’s accurate and genuinely tests editorial competence, set `prompt_diagnostic` and `ground_truth_valid` to **Yes**.
2. **Gate 2 (Judge Rubric)**: Read the corresponding rubric instructions in `benchmarks.json`. If it properly instructs the judge to penalize modernizing and hallucinations, set `judge_rubric_effective` to **Yes**.
3. **Gate 3 (Score Calibration)**:
   * Pick one model output (e.g. from `dss_benchmark_35models_16tasks.csv`).
   * Enter the model name in `sample_model_audited` and its score in `llm_judge_score`.
   * Read the model's actual answer and write your own score (0–100) in `human_audit_score`.
   * If your score is within $\pm 10$ points of the judge, mark `score_calibrated` as **Yes**; if the judge missed a major error or was too harsh, mark **Discrepancy** and explain why in `auditor_notes`.

---

## 6. What to Focus On for Tomorrow's Meeting

1. Look over this document and have `resac2026/hitl_comprehensive_audit.csv` open.
2. Notice that **Tasks 1 and 14 (Greek Visual & Text Transcription) are already completed** based on your great work last week!
3. In our meeting tomorrow, we will walk through **Latin Tasks 6 through 9** together so you can see firsthand how fast and intuitive the 3-gate audit is.

We are building something truly pioneering here: not just testing models, but establishing the first rigorous, human-verified benchmark for digital scholarly editing. See you tomorrow!
