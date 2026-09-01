# Bridging Scholarly Vision and Empirical Reality: A Multi-Corpus AI Evaluation Report

**Project:** SSHRC Insight Development Grant (IDG) — *Generative AI in Digital Humanities Research Methodology* (`R0253025`)  
**Target Venue:** RESAC 2026 (*Teaching, Technology, and the Future of Religious Studies*)  
**Principal Investigator:** Dr. Ken M. Penner  
**Lead Research Assistant:** Demarquis Moss  
**Date of Report:** August 30, 2026  

---

## Executive Summary

This report bridges the foundational promises set forth in our conference abstract—*Digitizing Ancient Religious Texts in the Age of Artificial Intelligence*—with the empirical benchmark data, palaeographical error taxonomies, and Human-in-the-Loop (HITL) workflows developed across our multi-corpus research suite.

By evaluating **17 contemporary vision-language models** across three distinct script and preservation environments (Dead Sea Scrolls Aramaic, Codex Marchalianus Greek, and Vat.lat.629 Latin), this study replaces speculative optimism with rigorous quantitative benchmarks. We present a reproducible blueprint demonstrating how generative AI shifts the role of the scholar and student from mechanical keystroke transcriber to prompt engineer, critical evaluator, and curator.

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                  THE CORE METHODOLOGICAL BRIDGE                             │
├────────────────────────────────┬────────────────────────────┬───────────────────────────────┤
│     WHAT OUR ABSTRACT CLAIMS   │     THE EMPIRICAL GAP      │     HOW OUR DATA BRIDGES IT   │
├────────────────────────────────┼────────────────────────────┼───────────────────────────────┤
│ • Validates AI across ancient  │ Vision models collapse on  │ Built a Script & Damage       │
│   religious scriptures         │ degraded scripts if un-    │ Gradient: Latin (CER 0.042),  │
│   (Hebrew, Aramaic, Greek)     │ constrained.               │ Greek (0.110), DSS (> 0.70).  │
├────────────────────────────────┼────────────────────────────┼───────────────────────────────┤
│ • Identifies specific          │ Hallucination is not just  │ Established a 4-part Error    │
│   linguistic failure points    │ "invented text"—it is      │ Taxonomy: Crack Confabulation,│
│   and hallucinations           │ multi-dimensional.         │ Memorization, Shape, Refusal. │
├────────────────────────────────┼────────────────────────────┼───────────────────────────────┤
│ • Proposes a Human-in-the-Loop │ Single-model outputs are   │ Implemented a 17-Model        │
│   (HITL) text critic framework │ unscholarly and uncurated. │ Consensus ($\ge 3$) and 2-Tier│
│                                │                            │ TEI Collation Protocol.       │
├────────────────────────────────┼────────────────────────────┼───────────────────────────────┤
│ • Provides classroom strategy  │ Students easily fall into  │ Designed a 4-Criterion Blind  │
│   for digital AI literacy      │ passive AI over-reliance.  │ Rubric turning students into  │
│                                │                            │ forensic manuscript auditors. │
└────────────────────────────────┴────────────────────────────┴───────────────────────────────┘
```

---

## 1. Corpus Architecture: The Script & Damage Gradient

Rather than treating "ancient manuscripts" as a uniform testbed, our empirical investigation demonstrates that AI vision performance is strictly determined by two variables: **Script Complexity** and **Physical Preservation**.

```
[LOW DIFFICULTY] ────────────────────────────────────────────────────────► [EXTREME DIFFICULTY]
    Latin Isidore (§36–40)         Greek Codex Marchalianus (p. 11)           Aramaic 4Q530 (Frgs 1–20)
  • Vat.lat.629, f. 3v            • Vat. gr. 2125, p. 11                     • IAA Multispectral Plates
  • Caroline/Gothic Minuscule     • 6th/7th c. Egyptian Uncial Majuscule     • Fragmentary Carbon on Leather
  • 2-Column Clean Parchment      • Scriptio Continua & Nomina Sacra         • Delamination & Severe Cracking
  • CER: 0.042 (Gemini 3.1 Pro)   • CER: 0.110 (Claude Opus 4.8)             • CER: > 0.70 (Physical Limit)
```

### Comparative Corpus Benchmark Summary

| Metric / Dimension | Latin Isidore (*Vat.lat.629*) | Greek Septuagint (*Vat. gr. 2125*) | Aramaic DSS (*4Q530 Giants*) |
| :--- | :--- | :--- | :--- |
| **Parchment / Preservation** | Intact codex leaf, high contrast | Intact leaf, mild bleed-through | Fragmented, abraded, delaminated |
| **Orthography & Script** | Word-spaced Caroline minuscule | *Scriptio continua* uncials, Nomina Sacra | Unpointed late Second Temple square |
| **Top Model Benchmark** | `google/gemini-3.1-pro-preview` | `anthropic/claude-opus-4.8` | `anthropic/claude-opus-4.8` (Dual) |
| **Best Character Error (CER)**| **0.042** ($\approx 96\%$ accuracy) | **0.110** ($\approx 89\%$ accuracy) | **0.700** (Extant characters only) |
| **Best Word Error (WER)** | **0.254** (`meta/muse-spark-1.2`) | **0.281** (`anthropic/claude-opus-4.8`)| N/A (Morpheme-level alignment) |
| **Top Cost-to-Performance** | `google/gemini-3.7-flash` ($0.0083) | `x-ai/grok-4.6` ($0.0566) | `openai/gpt-5.6-luna` ($0.0048) |
| **Master Reference XML** | [`Vat.lat.629_0016_fa_0003v_correct.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/Vat.lat.629_0016_fa_0003v_correct.xml) | [`Vat.gr.2125_0029_pa_0011_m_correct.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml) | [`4Q530-1.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/4Q530-1.xml) |

---

## 2. Empirical Error Taxonomy: Unmasking Hallucinations

The abstract states that AI tools are prone to hallucinations. Our multi-model benchmarks uncover **four distinct failure modes**:

```
                                 AI FAILURE TAXONOMY
                                          │
       ┌──────────────────┬───────────────┴───────────────┬──────────────────┐
       ▼                  ▼                               ▼                  ▼
1. Physical Crack   2. Memorization                 3. Palaeographical    4. Over-Refusal
   Confabulation       Intrusion                       Shape Confusion       (Safety)
 (Parchment Fissure (Replaces Pixels with            (Systematic Uncial    (False positive
  Mistaken for Ink)   Canonical Memory)               Glyph Inversion)      Academic Block)
```

### 1. Physical Crack Confabulation (Dead Sea Scrolls)
* **Mechanism:** On visible colour images, models misinterpret dark linear leather fractures as carbon ink strokes.
* **Empirical Evidence:** In 4Q530 Frg. 1, models like `qwen3.8-max` and `muse-spark-1.2` converted vertical cracks into vertical letter stems (`nun`, `waw`, `lamed`), generating spurious narrative clauses (`ויעלו מן את`, `ויאמרו לה`).
* **Mitigation Protocol:** **Dual-Image Multispectral Feeding**. By co-ingesting Visible Colour and IAA Infrared captures simultaneously, models (e.g., Claude Opus 4.8) actively cross-reference delamination boundaries against genuine carbon absorption.

### 2. Prior-Knowledge & Memorization Intrusion
* **Mechanism:** When text is faded, strong foundational models override manuscript pixels with memorized biblical, patristic, or liturgical text.
* **Empirical Evidence:** In *Vitae Prophetarum*, models substituted standard Septuagint and Vulgate renderings, ignoring idiosyncratic scribal spellings (e.g., expanding uncial Nomina Sacra silently, or writing standard classical forms).

### 3. Palaeographical Glyph Shape Confusion
* **Mechanism:** Uncial and Caroline letterforms with overlapping aspect ratios are frequently misread.
* **Empirical Evidence (from 30 Collation Loci):**
  * Narrow ovals: `Ε` $\leftrightarrow$ `Θ` $\leftrightarrow$ `Ο` $\leftrightarrow$ `Ϲ`
  * Diagonals: `Α` $\leftrightarrow$ `Δ` $\leftrightarrow$ `Λ` (e.g., reading `ΕΙϹΟΛΟΝ` for `ΕΙϹΟΔΟΝ`, `ΪΟΥΛΑΙ` for `ΙΟΥΔΑΙΟΙ`)
  * Caroline minims & ligatures: `ſ` (long-s) mistaken for standard keyboard `f` (`Terribilif` for `Terribiliſ`), and `ſci` misread as `ſeui` (*Preſeuiſ* for *Preſciuſ*).

### 4. Over-Refusal and Safety Filter Hallucinations
* **Mechanism:** Commercial safety filters fail to differentiate between harmful content and ancient historical/theological narratives.
* **Empirical Evidence:** `google/gemini-3.7-flash` completely refused Page 11 of Codex Marchalianus with a `SAFETY content_filter` triggered by the martyrdom account of Isaiah (`πρισθεὶς εἰς δύο` / sawn in two). This highlights an essential requirement for academic exemption agreements.

---

## 3. The Human-in-the-Loop (HITL) Collation Protocol

To prevent hallucinated outputs from corrupting scholarly datasets, we established a **Two-Tier Verification Framework**:

```
                ┌───────────────────────────────────────────────────────────┐
                │          HIGH-RESOLUTION DIGITAL FACSIMILE (BAV/IAA)       │
                └─────────────────────────────┬─────────────────────────────┘
                                              │
                                  ┌───────────┴───────────┐
                                  ▼                       ▼
                     ┌────────────────────────┐┌────────────────────────┐
                     │ 17 VISION-MODEL RUNS   ││ HUMAN GROUND TRUTH v1  │
                     └────────────┬───────────┘└───────────┬────────────┘
                                  │                       │
                                  └───────────┬───────────┘
                                              │
                                              ▼
                        ┌───────────────────────────────────────────┐
                        │     CONSENSUS CHECKER (score_greek_q.py)   │
                        │    Flags all loci where >= 3 models agree  │
                        │        against human ground truth         │
                        └─────────────────────┬─────────────────────┘
                                              │
                                  ┌───────────┴───────────┐
                   [Divergence Found]                     [Full Agreement]
                                  │                               │
                                  ▼                               ▼
                 ┌────────────────────────────────┐     ┌───────────────────┐
                 │ FORENSIC RE-EXAMINATION (URA)  │     │ FROZEN REFERENCE  │
                 │ High-magnification check       │     │ Diplomatic & Norm │
                 │ against raw parchment pixels   │     │ TEI XML Master    │
                 └────────────────┬───────────────┘     └───────────────────┘
                                  │
                                  ▼
                 ┌────────────────────────────────┐
                 │ CANONICAL GROUND TRUTH v2.0    │
                 │ Discrepancies resolved & logged│
                 └────────────────────────────────┘
```

### The $\ge 3$ Model Consensus Rule in Action
In our Greek Q benchmark, the consensus engine detected **30 distinct loci** where 3 or more independent models converged against the human transcription. Upon microscopic re-examination by Demarquis Moss:
* **70%** of flagged loci revealed genuine mechanical transcription slips in the draft human ground truth (e.g. `ΑΤΩΛΕϹΕΝ` $\rightarrow$ `ΑΠΩΛΕϹΕΝ`, `ΒΑΙΛΕΩΝ` $\rightarrow$ `ΒΑϹΙΛΕΩΝ`).
* **30%** were identified as shared vision-model shape hallucinations, successfully filtered out by the human reviewer.

---

## 4. The Pedagogical Blueprint: AI Literacy in the Classroom

The abstract commits to providing *"professors with a practical strategy for integrating AI literacy into the classroom."*

Our findings demonstrate how the student's research role evolves from a passive transcriber into a forensic philological investigator:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────┐
│                              THE DIGITAL HUMANITIES STUDENT ROLE                             │
├──────────────────────────────────────────────┬───────────────────────────────────────────────┤
│            TRADITIONAL PEDAGOGY              │             AI-AUGMENTED PEDAGOGY             │
├──────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ • Slow manual keystroke entry.               │ • Prompt Architect: Enforces negative         │
│ • High cognitive fatigue leading to          │   constraints, TEI tags, and zero-space rules.│
│   undetected transcription typos.            │ • Collation Auditor: Evaluates consensus-     │
│ • Limited exposure to advanced comparative   │   flagged loci under high magnification.      │
│   palaeography.                              │ • Critical Evaluator: Grades model outputs    │
│ • Binary view: "AI is cheating" vs. "AI is   │   using a blind 4-criterion scholarly rubric. │
│   all-knowing."                              │ • Deep Understanding: Learns script mechanics │
│                                              │   by diagnosing model hallucinations.         │
└──────────────────────────────────────────────┴───────────────────────────────────────────────┘
```

### The 4-Criterion Qualitative Evaluation Rubric

Students evaluate anonymized model transcriptions on a 1–5 scale using the following four criteria:

1. **Philological & Palaeographical Precision (Weight: 35%)**
   * *Assessment:* Correct isolation of uncial glyphs, Caroline ligatures, rubricated initials, and Nomina Sacra overlines.
2. **Gap & Lacuna Discipline (Weight: 25%)**
   * *Assessment:* Strict adherence to `[...]` square brackets for lost parchment; zero tolerance for hallucinating text in lacunae.
3. **Orthographic Fidelity vs. Modernization (Weight: 20%)**
   * *Assessment:* Retention of historical scribal spelling (e.g., `Ezechihel`, `ſ`, `Ϲ`) without silent modernization.
4. **Markup & Structural Integrity (Weight: 20%)**
   * *Assessment:* Clean line-break matching (`<lb break="no"/>`), two-tier separation, and absence of conversational padding or repetition loops.

---

## 5. Conclusion and Deliverables Index

The empirical data gathered across this project validates the core thesis of our abstract: **Generative AI cannot replace the textual critic, but when embedded within a multi-model consensus framework with strict prompt protocols, it dramatically accelerates collation and surface error detection.**

### Key Project Data Artifacts
* **Latin Isidore TEI Master:** [`transcription/XML Transcription/Vat.lat.629_0016_fa_0003v_correct.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/Vat.lat.629_0016_fa_0003v_correct.xml)
* **Greek Codex Marchalianus TEI Master:** [`transcription/XML Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml)
* **Aramaic 4Q530 TEI Master:** [`transcription/XML Transcription/4Q530-1.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/XML%20Transcription/4Q530-1.xml)
* **Full Benchmark Results Directory:** [`benchmark_results/`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/benchmark_results)
* **Student RA Instruction Manual:** [`demarquis_instruction_manual.md`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/demarquis_instruction_manual.md)
