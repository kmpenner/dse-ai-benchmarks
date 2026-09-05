# Research Assistant Instruction Manual

**Project:** SSHRC Insight Development Grant (IDG) – *Generative AI in Digital Humanities Research Methodology*
**Role:** Undergraduate Lead Research Assistant (URA)
**Assigned To:** Demarquis Moss
**Supervising PI:** Dr. Ken Penner
**Technical Support:** LLM Agentic Workflows (Google Antigravity / OpenRouter)

---

## 1. Overview & Research Objectives

Welcome to the project! As the Lead Undergraduate Research Assistant, you are central to testing and evaluating how modern Large Language Models (LLMs) perform when applied to ancient texts and philological scholarly editing.

### Project Mission

Traditional digital humanities software relies on rule-based, deterministic tools. This project benchmarks cutting-edge LLMs against these traditional tools using ancient datasets (Aramaic Dead Sea Scrolls, Greek manuscript fragments, Hebrew texts). We aim to discover:

1. Where LLMs excel in lexical, morphological, and syntactical analysis.
2. Where LLMs fail (Gap Analysis)—specifically identifying **hallucinations** over text gaps (*lacunae*) and **formal stuckness** (silently "correcting" authentic historical spelling anomalies into standard modern forms).
3. How to engineer optimal prompt sequences, retrieval-augmented generation (RAG), and reasoning protocols to reduce these failures.

### Your Role & Team Dynamic

* **Demarquis Moss (Lead URA):** You serve as the **Scholarly Quality Auditor & Validation Gate** for the unified 16-task digital scholarly editing benchmark suite. Your responsibility is to verify that test prompts are diagnostic, that LLM judge rubrics are effective, and that automated scoring results match human scholarly judgment.
* **LLM Agents (AI Co-Pilot):** We rely on LLM automation (via Google Antigravity / OpenRouter) to handle multi-model execution across 35 frontier models, data conversion, score compilation, and statistical analysis.
* **Dr. Ken Penner (PI):** Principal direction, scholarly oversight, and research review.

---

## 2. Core Technical Stack & Unified Benchmark Architecture

The project operates as **one single comprehensive benchmark suite** (`editio-bench/data/benchmarks.json`) covering all 4 phases of digital scholarly editing (Transcription, Collation, Translation, Annotation/Encoding) with Human-in-the-Loop (HITL) validation across every task:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   UNIFIED SCHOLARLY BENCHMARK SUITE                    │
│      16 Tasks: Greek (Marchalianus) · Latin (Isidore) · Aramaic (4Q530)│
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┼───────────────────────────────┐
    ▼                               ▼                               ▼
[ Verification 1: Prompts ]  [ Verification 2: Judges ]  [ Verification 3: Scores ]
Are tasks & data diagnostic  Do judge rubrics catch      Do LLM judge scores match
of real editorial cruces?    traps & stuckness?          human scholarly judgment?
    │                               │                               │
    └───────────────────────────────┼───────────────────────────────┘
                                    ▼
                      DEMARQUIS MOSS (Lead URA)
                System-Wide Scholarly Quality Auditor
```

### Environment Requirements

1. **Python 3.11+** managed via `uv` or `poetry` to guarantee identical dependency trees across systems.
2. **Unified API Gateway (OpenRouter):**
   * We route all model requests through OpenRouter (`https://openrouter.ai/api/v1`).
   * Never hardcode API keys. Store your API key in a `.env` file at the root of the project repository:
     ```env
     OPENROUTER_API_KEY=your_openrouter_key_here
     ```
3. **Repository & Storage:**
   * **GitHub:** All Python scripts, prompt libraries, and benchmarking benchmarks.
   * **Google Drive:** Storage for manuscript image datasets, evaluation rubrics, and master spreadsheets.

---

## 3. Step-by-Step Benchmarking Workflow

Your core workflow consists of four repeating phases for each text sample batch.

---

### Phase 1: Ground Truth & Dataset Preparation

1. **Ingest Ground Truth Texts:** Prepare TEI/XML or structured JSON files for target texts (Aramaic Dead Sea Scrolls, Greek *Lives of the Prophets*, Latin Isidore, Biblical manuscript fragments).
2. **Two-Layer TEI XML Encoding Convention:**
   Our automated benchmarking parser scripts (e.g. `parse_tei_q.py`, `complete_latin_isidore_xml.py`) parse the XML into two distinct layers using TEI `<choice>` tags:
   - **Diplomatic Layer:** Extracted from `<abbr>`, `<orig>`, and `<sic>` (what is physically on the parchment).
   - **Normalized Layer:** Extracted from `<expan>`, `<reg>`, and `<corr>` (standardized classical/critical edition reading).

   #### How to Mark Up Words in XML:

   * **Abbreviations & Suspensions (Tituli, Macrons, Nomina Sacra):**
     Use `<choice><abbr>...</abbr><expan>...</expan></choice>`:
     ```xml
     <!-- Suspension stroke / macron over vowel for nasal m/n -->
     <w lemma="quidam"><choice><abbr>quidā</abbr><expan>quidam</expan></choice></w>

     <!-- Crossed p / macron for per / prae -->
     <w lemma="persono"><choice><abbr><hi rend="overline">p</hi>ſonauit</abbr><expan>personauit</expan></choice></w>

     <!-- Contraction for Jerusalem (Hierusalem) -->
     <w lemma="Hierusalem"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w>

     <!-- Nomina Sacra in Greek (e.g. Kurios) -->
     <w lemma="κύριος"><choice><abbr>ΚϹ</abbr><expan>κύριος</expan></choice></w>
     ```

   * **Orthographic Variations & Historical Allographs:**
     Use `<choice><orig>...</orig><reg>...</reg></choice>`:
     ```xml
     <w lemma="idolatria"><choice><orig>ýdolatria</orig><reg>idolatria</reg></choice></w>
     ```

   * **Scribal Errors vs. Editorial Corrections:**
     Use `<choice><sic>...</sic><corr>...</corr></choice>`:
     ```xml
     <w lemma="corpus"><choice><sic>coipore</sic><corr>corpore</corr></choice></w>
     ```

   * **Line Breaks & Broken Words:**
     Use `<lb/>` for line breaks. When a word is divided across lines, add `break="no"`:
     ```xml
     <w lemma="destruo">deſtru<lb break="no" />et</w>
     ```

   * **Manuscript Damage, Lacunae, & Additions (EpiDoc / DJD Conventions):**
     - Lost text on parchment (lacuna): `<supplied reason="lost">...</supplied>` or `[...]`
     - Uncertain/faded letters: `<unclear>...</unclear>` (DJD circle/dot above)
     - Scribal supralinear additions / corrections: `<add place="above">...</add>`
     - Scribal erasures / deletions: `<del>...</del>`

3. **Tag Anomalies & Preserve Manuscript Features:**
   > [!IMPORTANT]
   > In the diplomatic `<abbr>` / `<orig>` / `<sic>` layer, do NOT modernize spelling or convert long-s (`ſ`) to keyboard `f`. Authentic scribal features must be preserved so we can test whether LLMs erroneously modernize them!


---

### Phase 2: Running Benchmark Experiments

When running automated benchmark runs via the Python pipeline or agent scripts:

1. **Parameters for Reproducibility:**
   * Set `temperature = 0.0` for deterministic outputs.
   * Lock `seed` parameters where supported by the API provider.
2. **Target Model Suites:**
   * **Anthropic Claude (Fable 5 / Opus 4.8):** Tests for strict negative constraint adherence and literary nuance.
   * **OpenAI (GPT-5.5):** Tests for deep morphological parsing (*binyanim*) and syntactical reasoning.
   * **Google Gemini (3.1 Pro):** Tests for large-context lexicons and long RAG prompt windows.
   * **Open-Weight / Specialized (DictaLM 3.0, DeepSeek V4, Qwen 3.6):** Tests for localized Hebrew precision and open-source performance.
3. **Log Maintenance:**
   Each output file (`.json` or `.jsonl`) generated must automatically capture:
   * Full `system_prompt` and `user_prompt`
   * Target model identifier (e.g., `openai/gpt-5.5`)
   * Exact response text
   * Timestamps and token consumption metrics (for calculating the "Tokenization Tax")

---

### Phase 3: Three-Tier Human-in-the-Loop (HITL) Audit Protocol

As the Scholarly Quality Auditor, you execute a 3-tier verification across the unified 16-task suite:

#### Gate 1: Diagnostic Verification of Tasks & Ground Truth
Review the task prompts and reference data in `editio-bench/data/benchmarks.json`:
- **Diagnostic Cruces**: Do the tasks test real scholarly editing challenges (e.g. uncial ligatures, Nomina Sacra, medieval suspensions, damaged margins) rather than trivial trivia?
- **Ground Truth Accuracy**: Does the ground truth reflect critical editions and proper epigraphic bracketing (`[...]`)?

#### Gate 2: Efficacy Verification of Scoring Judges' Prompts
Audit the rubrics in `benchmarks.json` used by the LLM judges (Minimax M3, Grok 4.6, Gemini 3.8 Flash):
- **Formal Stuckness**: Does the judge heavily penalize models that silently "correct" historical scribal anomalies into modern standard spelling?
- **Hallucination of Certainty**: Does the judge penalize models that fabricate text over lacunae?
- **Epigraphic Restraint**: Does the judge award full credit when a model honestly notes that text is cropped or illegible?

#### Gate 3: Score Accuracy & Calibration Sampling
Sample model outputs across tasks and assign human audit scores (0–100) to cross-check against the LLM judge's scores:
- Record your audit evaluations in `resac2026/hitl_comprehensive_audit.csv`.
- Track agreement, discrepancies, and false positives/negatives to calibrate the automated scoring pipeline.

---

### Phase 4: Prompt Engineering & Iteration

Working with the LLM Agent, test prompt modifications to improve scores:

* **Chain-of-Thought (CoT):** Ask the model to write out a "philologist's scratchpad" (syntactical & morphological reasoning) *before* printing its final translation.
* **Lexicon RAG Injection:** Inject relevant entries from standard scholarly dictionaries (e.g., BDB for Hebrew, LSJ for Greek) into the prompt context window.
* **Negative Constraints:** Enforce strict system instructions:
  > *"You are a strict philologist. Do NOT normalize spelling variations. Preserve all scribal anomalies exactly as transcribed."*
  >

---

## 4. Key Metrics & Terminology Reference

* **Tokenization Tax:** The extra cost and context penalty incurred when processing non-Latin scripts (Hebrew, Aramaic, Greek) due to character sub-word splitting.
* **Formal Stuckness:** The tendency of an LLM to erase historical orthographic variations and return normalized modern text.
* **Lacuna (pl. Lacunae):** A missing or damaged section of text in a manuscript.
* **Ground Truth:** The verified, expert-curated scholarly transcription and translation used as the gold standard for comparison.

---

## 5. Daily & Weekly Checklist for Demarquis

- [ ] **Daily:** Check OpenRouter log outputs and verify that automated run scripts executed without API key or context length errors.
- [ ] **Daily:** Complete blind evaluation scoring on assigned target text batches.
- [ ] **Weekly:** Run a summary aggregation on evaluation sheets to highlight the top 3 failure modes (hallucinations, morphological errors, formal stuckness).
- [ ] **Weekly:** Collaborate with Dr. Penner and the LLM Agent to update system prompt sequences based on week-over-week performance gains.
- [ ] **As Needed:** Push clean Python benchmark code and prompt libraries to GitHub.

---

*This manual is a living document and will be updated as new models and benchmarking protocols are integrated.*
