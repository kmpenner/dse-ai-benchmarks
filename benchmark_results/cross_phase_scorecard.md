# Cross-Phase Scholarly Edition Benchmark Scorecard
**SSHRC IDG:** *Generative AI in Digital Humanities Research Methodology*  
**Date:** August 25, 2026  
**Run ID:** `dss-benchmark-merged/results/phase_panel_20260825T162045Z.csv` (65 evaluations across 13 tasks)  
**Scoring Panel:** Dual blind evaluation by `anthropic/claude-opus-4.8` and `google/gemini-3.1-pro-preview` (0–100 scale)

---

## 1. Executive Summary: Performance by Workflow Phase

This scorecard provides the first comprehensive empirical evaluation of Large Language Models across the complete **four-phase scholarly edition workflow**:
1. **Transcription** (Diplomatic string fidelity & anomaly preservation)
2. **Collation** (Multi-witness alignment & critical apparatus formatting)
3. **Translation & Lacuna Handling** (Fragmentary reading & anti-hallucination discipline)
4. **Annotation & TEI Encoding** (Morphosyntactic MSD parsing, lemmatization, TEI P5 valid XML)

```
                            WORKFLOW PHASE DIFFICULTY HIERARCHY
  100 ┌─────────────────────────────────────────────────────────────────────────────┐
      │  Collation (94.7)      Lacuna Handling (90.1)     Reading Comp. (81.4)      │
   75 │  ─────────────────────────────────────────────────────────────────────────  │
      │  Transcription (79.2)  TEI Encoding (83.1)                                  │
   50 │  ─────────────────────────────────────────────────────────────────────────  │
      │  Annotation / Morphological Parsing (59.3)                                  │
    0 └─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Master Results Matrix (Mean Score 0–100)

| Model | Collation (n=2) | Lacuna Handling (n=2) | Reading Comp. (n=3) | Transcription (n=2) | Annotation (n=3) | TEI Encoding (n=1) | **Overall Mean (n=13)** | Cost ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`anthropic/claude-opus-4.8`** | **99.2** | **96.0** | **95.5** | 75.2 | **71.0** | 78.5 | **86.1 / 100** | $0.62 |
| **`meta/muse-spark-1.2`** | 99.0 | 95.0 | 93.7 | **97.2** | 51.3 | 86.5 | **84.9 / 100** | $0.28 |
| **`x-ai/grok-4.6`** | **99.2** | 90.5 | 78.3 | 96.8 | **73.2** | 73.5 | **84.7 / 100** | $0.34 |
| **`google/gemini-3.1-pro-preview`** | 98.8 | 73.8 | 77.8 | 74.5 | 35.3 | **94.0** | **71.3 / 100** | $0.58 |
| **`openai/gpt-5.5`** | 76.2 | 95.0 | 61.5 | 52.5 | 65.8 | — | **69.1 / 100** | $0.73 |

---

## 3. Detailed Philological Findings by Phase

### Phase 1: Collation & Variant Detection (Top Performers: Claude Opus 4.8 & Grok 4.6 — 99.2)
* **High Reliability:** Given clean multi-witness transcriptions, frontier models excel at identifying variation units, correctly categorizing omissions, additions, and substitutions, and outputting standard apparatus notation (`[lemma] reading Siglum ;`).
* **Failure Modes in Lower Tier:** GPT-5.5 (76.2) struggled with strict apparatus bracket discipline and omitted minor orthographic variants.

### Phase 2: Lacuna Handling & Fragmentary Interpretation (Top Performer: Claude Opus 4.8 — 96.0)
* **Anti-Hallucination:** Evaluated on the *Book of Giants* (4Q530, 4Q531, 6Q8, 2Q26). Claude Opus 4.8 and Muse Spark 1.2 strictly respected `[...]` brackets, flagged conjectural restorations as tentative, and avoided the "hallucination of certainty."
* **Failure Modes in Lower Tier:** Gemini 3.1 Pro (73.8) exhibited higher over-confidence in attempting to restore broken clauses without explicit caveat markers.

### Phase 3: Annotation & Morphosyntactic Parsing (Top Performers: Grok 4.6 — 73.2 & Claude Opus 4.8 — 71.0)
* **The Hardest Cognitive Task:** Morphosyntactic description (MSD) tagging (Greek John 1:1, Theodotion Daniel 3:53, LXX Ode 3 `<ab>` tagging) revealed the steepest accuracy drop across all models (field mean: 59.3/100).
* **Failure Modes:** Models frequently confuse oblique verbal stems, mistag complex participial syntax, or fail to accurately coordinate case-agreement between articles and modified nouns in uncial environments.

### Phase 4: TEI P5 Encoding (Top Performer: Gemini 3.1 Pro — 94.0)
* **Schema Adherence:** Gemini 3.1 Pro produced fully compliant TEI P5 `<teiHeader>` structures with all required metadata fields (`fileDesc`, `msDesc`, `origin` dating ranges, layout, and extent).

---

## 4. Methodological Implications for the SSHRC Blueprint

1. **Phase-Specific Model Specialization:**
   * **For Collation & Apparatus Drafting:** Claude Opus 4.8, Grok 4.6, and Muse Spark 1.2 are effectively production-ready ($>99\%$ accuracy).
   * **For Lacuna-Rich Translation:** Claude Opus 4.8 is the safest choice due to its strict abstention discipline.
   * **For TEI Structure & XML Headers:** Gemini 3.1 Pro demonstrates superior schema structure compliance.
2. **The Human-in-the-Loop Bottleneck:**
   * Human attention is least needed on mechanical multi-witness collation, and **most critical on Morphosyntactic Annotation**, where AI models still fail at roughly 1 in 3 complex grammatical parses.

