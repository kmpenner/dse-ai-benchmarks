# Monday Check-in Deliverables: Multi-Corpus Vision Benchmarking & Palaeographical Collation

> **[2026-08-29] Numeric tables superseded.** The Greek table in §2 predates the
> ground-truth correction (`greek_gt_decision_memo.md`) and the scorer fixes; the
> §4 gradient's Greek figure is withdrawn pending Ken's ruling. Numbers of record:
> `PROVENANCE.md`. The qualitative rubric protocol and the Latin GT rulings (§1)
> stand.

**Project:** SSHRC Insight Development Grant (IDG) – *Generative AI in Digital Humanities Research Methodology*  
**Authors/Researchers:** Demarquis Moss (Lead URA) & Dr. Ken Penner (PI)  
**Date:** August 24, 2026  
**Files Audited & Created:**
- Latin Ground Truth v2: [`transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml)
- Latin Reference XML v2: [`transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml)
- Latin Staging Dataset: [`latin_isidore_transcriptions.json`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/latin_isidore_transcriptions.json)
- Greek Q Scored Results: [`benchmark_results/greek_q_results_1787071894_scored.json`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/benchmark_results/greek_q_results_1787071894_scored.json)
- Aramaic Fragment 1 Results: [`benchmark_results/test_f1_dual_results_1787321980_scored.json`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/benchmark_results/test_f1_dual_results_1787321980_scored.json)

---

## 1. Task 1: Latin Isidore (Vat.lat.629 f. 3v) Ground Truth Re-Collation & Audit

### (a) Resolution of Flagged Consensus Loci
Following human-in-the-loop (HITL) palaeographical inspection against the high-resolution facsimile ([`transcription/Vat.lat.629_0016_fa_0003v.jpg`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/Vat.lat.629_0016_fa_0003v.jpg)) and the Chaparro Gómez (1985) critical edition (pp. 163–169), all flagged consensus loci have been verified and corrected in the master TEI XML:

| Flagged Draft Reading | Audited Manuscript Reading | TEI Markup Encoding | Philological & Palaeographical Justification |
| :--- | :--- | :--- | :--- |
| `iertin` | `ierlḿ` / `ierusalem` | `<choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice>` | Scribe's standard abbreviation for Jerusalem with suspension stroke over `m`. |
| `daniel de i ribu uida` | `Daniel de tribu iuda` | `<w lemma="tribus">tribu</w> <w lemma="Iuda">iuda</w>` | Corrects transcription slips where `t` was misread as `i` and `iu` inverted as `ui`. |
| `coipore` / `cojpore` | `corpore` | `<w lemma="corpus">corpore</w>` | Corrects typo to authentic reading *corpore castus*. |
| `baliloné` | `babilone` / `babilonē` | `<choice><orig>babilone</orig><reg>Babylone</reg></choice>` | Resolves transposed liquid `l` to authentic *in Babylone*. |
| `caeleſtui` | `caeleſtiū` / `caelestium` | `<choice><abbr>caeleſtiū</abbr><expan>caelestium</expan></choice>` | Resolves terminal ligature to nasal suspension stroke over `u` (`ū` = `um`). |
| `Preſeuiſ` | `Preſciuſ` / `praescius` | `<choice><orig>Preſciuſ</orig><reg>praescius</reg></choice>` | Scribe uses the standard Caroline `ſci` ligature; corrected from misread `ſeui`. |
| `ieiunuf*` | `ieiuniiſ` | `<choice><orig>ieiuniiſ</orig><reg>ieiuniis</reg></choice>` | Corrects mechanical `f` and terminal error to ablative plural *ieiuniis*. |
| `caſutatē` | `caſtitatē` | `<choice><abbr>caſtitatē</abbr><expan>castitatem</expan></choice>` | Scribe wrote standard `ſt` ligature with macron over `e` (*castitatem*); corrected from `ſu`. |
| `Sŕmulacrū` | `Simulacrū` | `<choice><abbr>Simulacrū</abbr><expan>simulacrum</expan></choice>` | Scribe wrote capital `S` + `i` + `mulacrū` (*simulacrum*). |
| `Oraconé` / `oracone` | `draconē` / `dracone` | `<choice><abbr>dra<lb break="no"/>conē</abbr><expan>draconem</expan></choice>` | Corrects initial uncial misread (`O` $\rightarrow$ `d` for *draconem*). |
| `ou afpectu` | `& aſpectu` | `<choice><orig>&amp;</orig><reg>et</reg></choice> <choice><orig>aſpectu</orig><reg>aspectu</reg></choice>` | Misread Tironian *et* / ampersand restored, long-s preserved in *aspectu*. |

### (b) Global Mechanical `f` vs. `ſ` (Long-s) Audit
A comprehensive global regex and token-level audit was executed across all five sections (§36–§40) in [`transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml). Standard keyboard `f` slips were systematically converted to authentic Caroline/Gothic long-s `ſ`:
- `Terribilif` $\rightarrow$ `Terribiliſ`
- `uirtutefum` / `fūm´` $\rightarrow$ `ſūm´` (*summus*)
- `afpectu` $\rightarrow$ `aſpectu`
- `belif` $\rightarrow$ `beliſ`
- `faẽmenta` / `fa<hi rend="overline">c</hi>menta` $\rightarrow$ `ſac̃menta` (*sacramenta*)
- `exoranf*` $\rightarrow$ `exoranſ`
- `caſpilliſ` $\rightarrow$ `capilliſ` (*capillis*)
- `pfapia` $\rightarrow$ `ꝑſapia` (*prosapia*)

### (c) Critical Edition Adjudications (Chaparro Gómez 1985)
- **`Ezechihel` vs. `ezechiel`:** The manuscript unambiguously preserves the rubricated and text spelling `Ezechihel` (with internal `h`), matching Chaparro's critical edition. Models reading `ezechiel` are penalised for silent normalization.
- **`conuerti` vs. `conuertit`:** The scribe wrote the infinitive `conuerti` (*retro conuerti aquas*), verified against Chaparro (p. 164). Models supplying finite `conuertit` modernize the syntax.
- **`famem` vs. `famen`:** The manuscript preserves `Famem` with terminal `m`, confirming the ground truth reading.

---

## 2. Task 2: Greek Codex Marchalianus (Q, p. 11) Qualitative Rubric Scoring & Error Classification

### (a) Blind / Qualitative Rubric Grading (1–5 Scale)
Evaluated according to the criteria defined in [`personnel/demarquis_instruction_manual.md`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/personnel/demarquis_instruction_manual.md) against the v2 corrected ground truth (1,365 characters):

| Model | Lexical Accuracy (1–5) | Scribal Anomalies & Scriptio Continua (1–5) | Nomina Sacra Fidelity (1–5) | Lacuna & Margin Handling (1–5) | Overall Qualitative Score | Quantitative CER (Diplomatic) | Quantitative WER (Normalized) | Cost ($) | Execution Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`anthropic/claude-opus-4.8`** | **4.8** | **5.0** (100% `ϲ`, 0.0 space) | **4.5** (Preserves `ΘϹ`, `ΚϹ`) | **4.5** (No phantom text) | **4.70 / 5.0** | **0.149** | **0.281** | $0.1505 | 137.8 s |
| **`x-ai/grok-4.6`** | **4.5** | **4.7** (97.9% `ϲ`, 0.0 space) | **4.0** (Clean uncial abbrev) | **4.2** (Clean edge control) | **4.35 / 5.0** | **0.170** | **0.310** | **$0.0566** | 125.8 s |
| **`openai/gpt-5.5`** | 4.0 | 4.5 (98.9% `ϲ`, 0.0 space) | 3.5 (Silent liturgical expan.) | 3.8 (Fills right margins) | 3.95 / 5.0 | 0.226 | 0.431 | $0.3431 | 105.8 s |
| **`qwen/qwen3-vl-235b-thinking`**| 2.5 | 2.5 (33.9% `ϲ`, mixed space) | 2.0 (Phonetic uncial garble) | 2.5 (Hallucinates uncials) | 2.38 / 5.0 | 0.392 | 0.865 | $0.1092 | 611.7 s |
| **`xiaomi/mimo-v2.5`** | 2.8 | 2.0 (0% `ϲ`, modern `C`/`Σ`) | 2.0 (Misses abbrev marks) | 3.0 (Truncated, len 0.72) | 2.45 / 5.0 | 0.398 | 0.601 | **$0.0052** | 205.2 s |
| **`google/gemini-3.7-flash`** | — | — | — | — | **FAILED** | — | — | — | **BLOCKED (Safety)** |

### (b) Top Two Models' Character Precision on Line-by-Line Uncial Forms
1. **`anthropic/claude-opus-4.8` (Gold Standard Leader):**
   - **Heading & Superscript Layout:** Accurately separates the rubricated superscript title (`ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ...`) and isolates the right-margin notation (`ϲαιαϲ` / `ἠϲαΐαϲ`).
   - **Difficult Glyph Disambiguation:** Near-flawless discrimination of narrow uncial forms (`Ε`, `Θ`, `Ο`, `Ϲ`) and angular diagonals (`Α`, `Δ`, `Λ`). Correctly captures `ΕΙϹΟΔΟΝ`, `ΠΟΛΕΜΙΟΙ`, and `ΙΟΥΔΑΙΟΙ` without confusion.
   - **Strict Negative Constraints:** Fully respects the prohibition against silent modernization, retaining authentic uncial orthography in both diplomatic and normalized tiers.
2. **`x-ai/grok-4.6` (Best Cost-to-Performance Tier-1 Performer):**
   - **Lineation & Structural Integrity:** Retains parchment line breaks with high precision. Achieves CER 0.170 and WER 0.310 at nearly 1/3 the cost of Claude Opus ($0.0566 vs $0.1505).
   - **Minor Failure Modes:** Occasionally merges the two-line heading into a continuous block; in 2 loci expanded Nomina Sacra in the normalized apparatus rather than retaining pure diplomatic uncials.

---

## 3. Task 3: Aramaic 4Q530 Multispectral (Colour vs. Infrared) Qualitative Inspection

### (a) Analysis of Target Models on Fragment 1 (`4Q530_f1i+f1ii`)
Evaluation of model outputs in [`benchmark_results/test_f1_dual_results_1787321980_scored.json`](file:///Users/lamar/Library/CloudStorage/GoogleDrive-demarquismoss@gmail.com/.shortcut-targets-by-id/11grLwdxvvW3M-BjiSnG8zCo6aAyoQH9X/IDG/benchmark_results/test_f1_dual_results_1787321980_scored.json) across paired Visible Colour and Infrared captures:

1. **`anthropic/claude-opus-4.8` (Conservative Physical Reasoning):**
   - **Ink vs. Crack Discrimination:** Claude Opus 4.8 explicitly compares the two modalities in its commentary:
     > *"The IR scan recovers ink far better than the colour image, but even in IR many strokes are broken by the cracks, and ink is faded to grey... delaminated leather patches are clearly visible in the colour scan as pale areas across the lower left."*
   - **Authentic Readings Recovered:** Successfully identifies carbon ink strokes for `אתקטלו` (line 2: tav-qof-tet-lamed-waw sequence), `שיזב` (line 4: root for rescue/deliver), and `די יד` (line 1), refusing to invent continuous text where surface cracks degrade the skin.
   - **Abstention Discipline:** Correctly outputs only extant fragments (`CER_extant = 0.70`), refusing to hallucinate missing words.
2. **`qwen/qwen3.8-max` (Partial Capture with Crack Vulnerability):**
   - **Palaeographical Awareness:** Explicitly notes that "the left portion is readable only in the IR capture" and isolates the central vertical crack.
   - **Failure Mode:** Misled by dark fissures on the visible colour scan, interpreting vertical crack boundaries as descending letter strokes (generating spurious `nun`/`waw`/`lamed` stems around `וקא` and `סדן`).
3. **`meta/muse-spark-1.2` (Narrative Hallucination):**
   - **Failure Mode:** While noting that "vertical dark lines visible in both captures are cracks/folds," it nevertheless hallucinates connected narrative clauses (`ויעלו מן את`, `ויאמרו לה`), generating plausible Aramaic phrases from background noise.

### (b) Monday Debrief Assessment: Is Dual-Image Feeding Sufficient for 4Q530?
1. **Necessity:** Dual-image feeding (Colour + IR) is strictly necessary for human and model discrimination of physical damage. Without the colour image, models cannot distinguish dark leather cracks from carbon ink strokes; without the IR image, no ink is visible on darkened parchment fragments (e.g. frg. 13).
2. **Sufficiency:** **Dual feeding alone is NOT sufficient to solve the Aramaic vision benchmark.** Even with paired multispectral inputs, average model CER remains between 0.70 and 0.75 across the corpus. Generative vision models either:
   - Hallucinate plausible reconstructed narratives (e.g. Gemini 3.1 Pro inventing the botanical dream metaphor from composition memory), or
   - Abstain almost entirely (Claude Opus 4.8 transcribing only 3% of characters).
3. **Strategic Protocol for Remaining Fragments:**
   - Standardize dual feeding across all multi-fragment runs.
   - Enforce explicit negative constraint system prompts ("transcribe only physically visible ink strokes; mark abraded surfaces as `[...]`").
   - Formally report **Abstention as an independent metric category** alongside CER in the RESAC 2026 paper, preventing hallucinating models from appearing superior to disciplined models that properly abstain on blank leather.

---

## 4. 1-Page Synthesis: Cross-Corpus Palaeographical Observations

Across our three benchmark corpora—**Latin Caroline/Gothic minuscule** (Vat.lat.629 f. 3v), **Greek uncial/majuscule** (Codex Marchalianus p. 11), and **Dead Sea Scroll Aramaic square script** (4Q530)—the experimental results reveal three decisive methodological conclusions for digital humanities AI research:

```
[ Latin Book Hand ]         ──> CER: 0.042  (Near-Production HITL Extraction)
[ Greek Majuscule / Uncial ] ──> CER: 0.149  (Scholarly Editing / Collation Layer)
[ Fragmentary DSS Aramaic ]  ──> CER: 0.754  (Failure / Abstention Boundary)
```

```
                                  SCRIPT & DAMAGE GRADIENT
  0.0 ────────────────────────────────────────────────────────────────────────► 1.0 CER
  Latin Minuscule (0.04)     Greek Majuscule (0.15)      Fragmentary Aramaic (0.75)
  • Intact parchment         • Faded ink, broken edges   • Lacunose, darkened, cracked
  • Clear word division      • Scriptio continua         • Carbon ink invisible in colour
  • High training volume     • Nomina Sacra contractions • Unseen fragmentary text
```

### 1. The Script & Damage Gradient
Model performance does not scale primarily with language or script family, but with **physical preservation and lacunosity**. 
- On intact, continuous Latin parchment, leading models (Gemini 3.1 Pro, Gemini 3.7 Flash, Grok 4.6) achieve CER $\le 0.05$, making automated diplomatic transcription an immediate practical reality for scholarly editing.
- On 6th-century Greek uncials with scriptio continua and Nomina Sacra, frontier models (Claude Opus 4.8, Grok 4.6) deliver CER $0.15–0.17$, operating effectively as primary drafting aids under human collation.
- On fragmentary, lacunose Dead Sea Scrolls, every model fails quantitatively (CER $0.70–0.98$). Generative AI is not yet at the "assisted transcription" stage for damaged epigraphic fragments.

### 2. The Metric as an Editorial Theory
- **Allograph Folding in Latin:** Standardising allographs (long-s `ſ` $\rightarrow$ `s`, r rotunda `ꝛ` $\rightarrow$ `r`, dotless `ı` $\rightarrow$ `i`) is essential. A benchmark that evaluates raw unicode strings penalises the scribe's most faithful transcribers while rewarding models that silently modernize.
- **The Abstention Inversion in Aramaic:** Standard CER actively rewards models that hallucinate text on blank leather (Gemini 3.1 Pro) and penalises models that correctly admit illegibility (Claude Opus 4.8). Reporting *Abstention Rate* and *Restoration Import Rate* alongside CER is mandatory for honest digital humanities benchmarking.

### 3. The Content Filtering Bottleneck on Primary Sources
The benchmark encountered catastrophic failure modes not from model vision capabilities, but from commercial safety guardrails:
- Gemini 3.7 Flash suffered a 100% safety block on the Greek martyrdom of Isaiah (`πρισθεὶς εἰς δύο`).
- Claude Opus 5 suffered a 100% safety block across all 12 Aramaic Book of Giants fragments.
Academic exemption agreements and local/open-weight model deployment are critical requirements if digital humanities pipelines are to benchmark ancient religious and historical literature reliably.

---
*Report prepared for Monday morning research debrief and RESAC 2026 paper integration.*
