# Digitizing Ancient Religious Texts in the Age of Artificial Intelligence: Empirical Realities, Methodological Traps, and the Human-in-the-Loop Text Critic

**Dr. Ken M. Penner** (St. Francis Xavier University)  
**Demarquis Moss** (St. Francis Xavier University)  

*Proceedings of the Research in Religious Studies Association of Canada (RESAC 2026)*  
*Annual Meeting: Teaching, Technology, and the Future of Religious Studies*  
*Memorial University of Newfoundland · September 26, 2026*  
*Project: SSHRC Insight Development Grant (IDG) — Generative AI in Digital Humanities Research Methodology (`R0253025`)*  

---

### Abstract

The accelerating deployment of multimodal Large Language Models (LLMs) and Vision-Language Models (VLMs) has reignited the long-standing ambition of the digital humanities: the automated transcription, collation, and translation of vast archives of unread ancient religious manuscripts. However, early academic enthusiasm has frequently conflated grammatical and syntactical fluency with philological fidelity. In textual criticism and palaeography, uncurated fluency often operates as the disguise of confabulation. 

This paper presents the empirical findings of a two-year SSHRC-funded investigation evaluating over 30 contemporary frontier, specialized, and open-weight models across a calibrated three-tier preservation gradient: (1) well-preserved 12th-century Latin Caroline minuscule (*Vat.lat.629*), (2) 6th-century Greek uncial majuscule in *scriptio continua* (*Vat. gr. 2125*), and (3) severely fragmented, carbonized 2nd-century BCE Dead Sea Scroll leather (*4Q530*). Using an open-source evaluation suite (`editio-bench`), we expand the scope of evaluation beyond isolated OCR to encompass the full five-phase editorial lifecycle: visual transcription, collation, translation, lacuna handling, and TEI-XML encoding. 

Our findings uncover four structural failure modes: physical crack confabulation, formal stuckness (the compulsive erasure of dialectal itacisms and scribal anomalies), memorization intrusion, and vendor safety-filter interference. We establish empirical Pareto frontiers balancing quality, cost, and latency, demonstrating that while frontier models achieve near-human collation (scores >90/100) and high Latin accuracy (Character Error Rate 0.041), visual transcription of damaged scripts reaches a hard physical limit (CER >0.75). To overcome these limitations, we formalize a Three-Tier Human-in-the-Loop (HITL) architecture wherein human text critics govern diagnostic validity, judge rubric efficacy, and score calibration. Finally, we translate these empirical insights into an actionable pedagogical model for religious studies, training students not as passive consumers of AI output, but as forensic manuscript auditors.

---

## 1. Introduction: The Illusion of Scholarly Fluency

For decades, the digital humanities and religious studies have operated under the shadow of a monumental archival bottleneck. In institutional collections across the globe—from the 25,000 fragments of the Dead Sea Scrolls in Jerusalem to the 400,000 leaves of the Cairo Genizah and the half-million papyri of Oxyrhynchus—millions of fragmentary textual witnesses remain uncollated, untranscribed, or unpublished. Deciphering, transcribing, and editing these materials by hand requires specialized palaeographical and philological expertise that takes decades to cultivate. A single diplomatic edition of a damaged codex or papyrus fragment often represents years of solitary labor.

The recent emergence of multimodal generative foundation models—systems capable of ingesting high-resolution imagery and generating structured text across ancient languages—prompted widespread speculation that automated transcription had finally arrived. Popular demonstrations and preliminary studies suggested that deep learning architectures could bypass the labor-intensive bottleneck of digital palaeography, autonomously deciphering abraded inks and translating ancient religious scriptures.

Yet when applied to authentic historical manuscripts, generative AI exhibits a dangerous paradox. Consider a concrete example from our research suite: when an abraded fragment of the Aramaic *Book of Giants* (Dead Sea Scroll 4Q530, Fragment 1) containing physical tears, lost leather, and illegible carbon remnants is fed to a commercial multimodal vision model, a human palaeographer records square brackets (`[...]`), denoting a physical lacuna, and refuses to guess. The generative model, by contrast, suffers an epistemic panic: driven by its training to produce helpful, coherent, and grammatically complete prose, it confabulates an entire, theological dialogue between mythological giants, complete with correct Aramaic syntax and plausible orthography. 

In modern generative AI, **fluency is not the measure of fidelity; fluency is the disguise of confabulation**. Because large language models are probabilistic token predictors conditioned to generate linguistically plausible sequences, their errors in ancient script analysis are not obvious gibberish. Instead, they produce grammatically pristine, historically plausible fabrications that masquerade as scholarly transcriptions. In religious studies, where theological doctrines, historical reconstructions, and textual recensions hinge upon single graphemes, orthographic variations, or lacunose breaks, uncurated generative fluency is fatal to scholarship.

This paper establishes an empirical, reproducible baseline for generative AI in digital scholarly editing. Drawing on our research under the SSHRC Insight Development Grant *Generative AI in Digital Humanities Research Methodology*, we present a systematic evaluation of contemporary vision-language models across three distinct ancient languages and preservation environments. We diagnose why prior benchmarks in digital humanities failed, formulate an open-source multi-phase evaluation architecture (`editio-bench`), report verified Pareto frontiers of performance, and propose a comprehensive Human-in-the-Loop (HITL) framework that redefines the relationship between machine computation, scholarly editing, and religious studies pedagogy.

---

## 2. What Blocked a Solution? Four Methodological Traps in Early AI Benchmarking

Before reliable machine assistance could be integrated into scholarly editing, we had to diagnose why earlier attempts to benchmark AI on ancient texts yielded contradictory, non-reproducible, or misleading claims. Our systematic audit of existing literature and initial pilot experiments uncovered four foundational methodological traps.

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                             FOUR METHODOLOGICAL TRAPS IN PRIOR DH WORK                      │
├───────────────────────────────┬─────────────────────────────────────────────────────────────┤
│ 1. THE BENCHMARK DECEPTION    │ Evaluating "transcription" without attaching manuscript     │
│                               │ images; models recited memorized 19th-century editions.     │
├───────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ 2. FORMAL STUCKNESS           │ RLHF forces standardized modern spelling, silently erasing  │
│                               │ the dialectal anomalies essential to textual criticism.     │
├───────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ 3. LACUNA BLINDNESS           │ Naive Levenshtein metrics reward prolific hallucinators     │
│                               │ over honest models that bracket missing text (`[...]`).     │
├───────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ 4. SAFETY FILTER INTERFERENCE │ Commercial platform classifiers false-flag ancient scripture│
│                               │ and apocalyptic visions as policy-violating violence.       │
└───────────────────────────────┴─────────────────────────────────────────────────────────────┘
```

### Trap 1: The Benchmark Deception (Visionless Transcription)
The most egregious flaw in early computational transcription studies was the silent omission of the image itself. In auditing legacy benchmark scripts, we discovered pipelines that declared evaluation of "visual manuscript transcription" but called the model's API without an `image_path` payload. Because these prompts included textual contextual cues (e.g., "Transcribe lines 1–4 of Codex Marchalianus p. 11"), the LLMs simply retrieved memorized strings from their pre-training data—namely, 19th-century public-domain critical editions such as Schermann's *Prophetarum Vitae Fabulosae* (1907) or Torrey's *Lives of the Prophets*. The models achieved near-perfect accuracy scores, but they were not reading manuscripts; they were demonstrating encyclopedic training recall. Any benchmark that does not rigorously enforce image-token ingestion evaluates memorization, not palaeographical vision.

### Trap 2: Formal Stuckness and Dialectal Erasure
General-purpose foundation models undergo extensive Reinforcement Learning from Human Feedback (RLHF) and fine-tuning to maximize grammatical correctness and standard orthography. In historical textual criticism, this training bias produces what we term **Formal Stuckness**: the compulsive, silent correction of authentic historical scribal anomalies into standardized dictionary forms. 

When a 6th-century scribe transcribes Greek phonetically—writing an itacism such as `ΥΠΠΕΑΝΑϹ` for `ὑπὲρ ἄναξ` or `ΕΝΠΡΙϹΘΕΙϹ` for `ἐν πρισθεὶς`—a text critic relies on these phonetic slips to trace regional dialect, educational register, and scribal identity. Frontier models, however, compulsively "correct" these readings into standardized Classical Attic orthography without alerting the user. By silently homogenizing the text, the AI destroys the exact empirical evidence for which textual critics consult manuscripts in the first place.

### Trap 3: Lacuna Blindness and the Epistemic Scoring Penalty
In standard optical character recognition (OCR), performance is evaluated via Character Error Rate (CER) and Word Error Rate (WER) using Levenshtein distance calculations against a ground-truth transcription. On ancient, damaged manuscripts, this mathematical formulation creates a perverse incentive. 

When an image contains an abraded lacuna representing ten missing characters, a disciplined, honest model outputs brackets: `[...]` (4 characters). A Levenshtein calculation against the editorially reconstructed ground truth penalizes the model for missing the ten characters. Conversely, a reckless model that hallucinates twenty random, plausible characters will statistically hit three or four correct letters by chance, receiving a *lower* error rate and a higher ranking under naive metrics. Standard computational linguistics metrics perversely reward wild confabulation and penalize scholarly epistemic restraint.

### Trap 4: Infrastructure Censorship and Content-Filter Brittleness
Relying on commercial API endpoints introduces an acute infrastructural vulnerability: safety classifiers designed for modern social media moderation frequently misinterpret ancient religious texts. In our verified benchmark suite, `google/gemini-3.7-flash` returned a 100% content block (status `BLOCKED`, 0 output tokens) when tasked with transcribing an uncial folio of Isaiah from Codex Marchalianus. 

Even more starkly, `anthropic/claude-opus-5` triggered automated safety filters on 12 out of 12 benchmark units of the Aramaic *Book of Giants*, billing the research grant $0.4856 while returning zero transcribed text; the apocalyptic descriptions of consuming fire, judgment, and nephilim fallen angels triggered commercial violence and threat heuristics. Digital heritage research cannot build sustainable infrastructure upon opaque, commercial moderation filters that unilaterally censor ancient religious literature.

---

## 3. Corpus Architecture: The Script and Damage Gradient

To overcome the simplistic assumption that ancient texts present a uniform technical challenge, we constructed a calibrated three-tier empirical testbed representing divergent scripts, linguistic families, and physical preservation states.

```
[LOW DIFFICULTY] ──────────────────────────► [MODERATE DIFFICULTY] ──────────────────────► [PHYSICAL LIMIT]
Latin Isidore (§36–40)                       Greek Codex Marchalianus                      Aramaic 4Q530 (Giants)
• Vat.lat.629, f. 3v                         • Vat. gr. 2125, p. 11                        • IAA Multispectral Plates
• Caroline minuscule, 2-column               • 6th c. Egyptian uncial majuscule            • Delaminated, broken leather
• High contrast parchment                    • Scriptio continua & Nomina Sacra            • Carbon ink on dark leather
• Verified CER: 0.041 (Gemini 3.1)           • Verified CER: 0.036 (Gemini 3.1)            • Verified CER: > 0.75 (Physical limit)
```

### 1. Low Difficulty: Latin Caroline Minuscule (*Vat.lat.629*)
* **Source:** Vatican Library, *Vat.lat.629*, fol. 3v, containing Isidore of Seville’s *De ortu et obitu patrum* (§36–40).
* **Material State:** High-contrast 12th-century vellum, clean two-column layout, stable iron-gall ink, discrete word spacing, and standardized abbreviation conventions (e.g., suspensions, tituli, and ligatures).
* **Baseline Accuracy:** Verified Character Error Rate reaches **0.041** ($\approx 96\%$ raw accuracy) under `google/gemini-3.1-pro-preview`, and Word Error Rate reaches **0.195** under `google/gemini-2.5-pro`. When allograph folding is applied—neutralizing cosmetic font variations such as the long-s (`ſ`), r-rotunda (`ꝛ`), and dotless-i (`ı`)—models achieve near-production transcription quality.

### 2. Moderate Difficulty: Greek Uncial Majuscule (*Vat. gr. 2125*)
* **Source:** Vatican Library, *Vat. gr. 2125* (Codex Marchalianus [Q]), page 11, preserving the *Vitae Prophetarum* (Isaiah pericope).
* **Material State:** 6th-century Egyptian parchment with mild bleed-through and physical edge tears; written in formal uncial majuscules with *scriptio continua* (no word division), no accents or breathings, frequent phonetic itacisms, and sacred abbreviations (*nomina sacra* with supralinear strokes, e.g., $\overline{\Theta\Sigma}$, $\overline{\mathrm{I\Sigma}}$).
* **Ground Truth Resolution (The State C Ruling):** Initial testing reported Greek CERs hovering between 12% and 15%. However, an exhaustive audit of our test pipeline revealed that the benchmark’s initial ground truth ("State A") erroneously included a duplicate titulus and conflated normalized editorial layers with diplomatic lines. Under our authoritative 2026-08-31 Ken Ruling, we adopted **State C** (the frozen diplomatic transcription of 1,287 characters, omitting the non-diplomatic article `ΤΩΝ`). Rescoring against State C demonstrated that Greek uncial difficulty had been artificially inflated by benchmark construction: top models instantly improved to a verified **0.0365 CER** (Gemini 3.1 Pro) and **0.0777 CER** (Gemini 3.7 Flash).

### 3. Extreme Difficulty (The Physical Limit): Aramaic Dead Sea Scrolls (*4Q530*)
* **Source:** Israel Antiquities Authority (IAA) Leon Levy Digital Dead Sea Scrolls Library; multispectral infrared and visible captures of 4Q530 (*Book of Giants*, Fragments 1–20).
* **Material State:** 2nd-century BCE carbon ink on unpointed, delaminated, warped, and fractured animal hide. Extreme surface degradation, dark background leather obscuring carbon contrast, non-continuous fragmented columns, and extensive lacunae.
* **Baseline Accuracy:** On these degraded physical artifacts, unassisted visual models reach a hard physical limit. The best-performing model (`meta/muse-spark-1.2`) achieves an abysmally high CER of **0.7541**, while Word Error Rates hover at or above **1.000** for every model evaluated across 204 experimental calls.

---

## 4. The Unified 16-Task Editorial Benchmark Suite (`editio-bench`)

Palaeographical transcription is merely the initial step in the construction of a critical edition. A scholar must collate witnesses, translate ambiguous syntax, preserve lacunose boundaries, and encode the text in digital formats. To evaluate generative models across the full intellectual pipeline of scholarly editing, we developed `editio-bench`, a command-line testing framework and corpus schema (`data/benchmarks.json`).

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                           THE FIVE WORKFLOW PHASES OF EDITIO-BENCH                          │
├─────────────────────┬───────┬───────────────────────────────────────────────────────────────┤
│ WORKFLOW PHASE      │ TASKS │ DESCRIPTION & EVALUATION CRITERIA                             │
├─────────────────────┼───────┼───────────────────────────────────────────────────────────────┤
│ 1. Transcription    │   3   │ Visual pixel-to-text uncial/minuscule conversion; strict sigla│
│                     │       │ preservation without silent modernization.                    │
├─────────────────────┼───────┼───────────────────────────────────────────────────────────────┤
│ 2. Collation        │   3   │ Comparing parallel witnesses (4Q530 vs 6Q8; Greek recensions; │
│                     │       │ Latin manuscripts); constructing a critical apparatus.        │
├─────────────────────┼───────┼───────────────────────────────────────────────────────────────┤
│ 3. Translation      │   3   │ Translating source texts; evaluating syntactic fidelity,      │
│                     │       │ waw-consecutives, construct chains, and lexical nuances.      │
├─────────────────────┼───────┼───────────────────────────────────────────────────────────────┤
│ 4. Lacuna Handling  │   1   │ Reading comprehension under physical degradation; enforcing   │
│                     │       │ epistemic restraint vs. speculative confabulation.            │
├─────────────────────┼───────┼───────────────────────────────────────────────────────────────┤
│ 5. Annotation & TEI │   3   │ Morphological parsing of Semitic roots, Latin contraction     │
│                     │       │ expansions, and well-formed TEI-XML header construction.      │
└─────────────────────┴───────┴───────────────────────────────────────────────────────────────┘
```

### Consensus-Panel Scoring Engine
Rather than relying on a single fallible judge model, `editio-bench` scores each candidate response against verified ground truth using a multi-model consensus architecture:
1. **Primary Scorer Panel:** Two distinct model families (`minimax/minimax-m3` and `google/gemini-3.8-flash`) grade each response independently on a calibrated 0–100 rubric.
2. **Tiebreaker Mechanism:** If the two scorers disagree by more than 10 points on a task, an automated tiebreaker (`deepseek/deepseek-v4-flash`) is triggered. The final consensus score represents the median of all three independent judges, neutralizing idiosyncratic vendor bias.
3. **Rigorous Cache Management:** To prevent survivorship bias and artificial score inflation, the suite enforces a $\ge 90\%$ task coverage gate and excludes duplicate cache-replays.

---

## 5. The Three-Tier Human-in-the-Loop (HITL) Architecture

A central governance principle established in our project work ledger (`LEDGER.md`) is that **benchmarking is not divided into competing human and automated tracks**. Artificial intelligence does not establish ground truth; human scholars establish ground truth. Generative models generate hypotheses; human scholars audit and arbitrate.

To enforce this principle, our Lead Research Assistant, Demarquis Moss, operates as the system-wide **Scholarly Quality Auditor** across three mandatory verification gates:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                           THE THREE HITL VERIFICATION GATES                                 │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ GATE 1: DIAGNOSTIC VALIDITY                                                                 │
│ Audit test prompts and ground truth to ensure they diagnostic of authentic philological     │
│ competence rather than trivial or arbitrary knowledge.                                      │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ GATE 2: JUDGE PROMPT EFFICACY                                                               │
│ Verify that automated judge prompts and 0–100 rubrics strictly penalize formal stuckness    │
│ and lacuna hallucinations, remaining immune to superficial formatting tricks.              │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ GATE 3: SCORE ACCURACY & CALIBRATION                                                        │
│ Conduct blind human audit passes on candidate outputs, establishing inter-annotator         │
│ reliability between human text critics and automated consensus scores.                      │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

By institutionalizing this three-gate architecture, we prevent the circular self-validation common in contemporary AI evaluations, ensuring that every published score is anchored in rigorous, human-verified philological criteria.

---

## 6. Empirical Findings: Pareto Frontiers and Forensic Error Taxonomy

Across our clean sweep of 62 model configurations (re-evaluated and verified September 2026), several decisive empirical trends emerge.

### The Unified Leaderboard and Pareto Frontiers
Table 1 summarizes the authoritative results across the 13 core tasks scored on the 0–100 consensus scale, detailing total run cost (USD) and end-to-end latency.

```
Table 1: Verified Clean Suite Performance (13 Scored Editorial Tasks)
Data Source: resac2026/clean_suite_master.csv · Audited September 2026

Model Configuration               Quality (0–100)   Tasks Scored   Run Cost (USD)   Latency (s)   Frontier Status
──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
anthropic/claude-fable-5.1 (none)       90.33          12/13           $1.7204         503.6s     Quality Peak Frontier
openai/gpt-6-astra (none)               83.54          13/13           $0.5997         291.8s     Balanced Frontier
google/gemini-3.1-pro (none)            83.15          13/13           $0.6922         318.9s     High-tier Established
google/gemini-3.7-flash (low)           80.38          13/13           $0.1376          87.2s     Efficiency Anchor
deepseek/deepseek-v4.1-flash (low)      70.50          13/13           $0.2192         568.7s     Mid-tier Open
z-ai/glm-5.3-flash (none)               60.15          13/13           $0.0962         345.6s     Specialized Asian
nex-agi/nex-n2.5-pro:free (low)         60.73          13/13           $0.5674*      12,436.8s    Free Tier (Queue Lag)
inclusionai/ling-3.0-flash-vl:free      39.38          13/13           $0.0500*        122.0s     Free Tier (Script Drift)
──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
*Note: Run costs for free-tier endpoints represent judge panel billing; the target model billed $0.00.
```

Three critical findings emerge from the Pareto frontiers:
1. **The Quality Frontier Peak:** `anthropic/claude-fable-5.1` achieves the highest composite quality score (**90.33 / 100**), displaying extraordinary philological discipline in preserving uncial sigla, expanding Latin contractions, and executing variant collation. However, it requires a substantial financial investment ($1.72 per 13-task pass).
2. **The Efficiency Frontier Anchor:** For institutional projects operating under strict budgetary constraints, `google/gemini-3.7-flash` at low reasoning effort represents an exceptional efficiency frontier: achieving **80.38 / 100** quality at a cost of only **$0.1376** per full suite run, with an average latency of under 7 seconds per task.
3. **The Free-Tier Illusion:** Evaluating free endpoints (`:free`) revealed severe operational risks. While `nex-agi/nex-n2.5-pro:free` achieved a respectable 60.73 quality score, it was crippled by API queue latency, taking **12,436.8 seconds** (nearly 3.5 hours) to complete the suite. Furthermore, when we evaluated `inclusionai/ling-3.0-flash-vl:free`, the model scored **0 / 100** on Greek uncial transcription because its visual tokenizer suffered catastrophic script drift, transcribing Greek majuscules into Coptic Unicode characters (`Ⲭⲛⲁⲓⲁⲧⲧⲣⲟⲫⲟⲩⲧⲏⲓⲟⲛ`).

### The Workflow Phase Breakdown
Examining model performance across the five editorial phases (Figure 1) reveals an unmistakable divergence between upstream visual decoding and downstream textual reasoning:

```
Figure 1: Mean Performance Across Editorial Workflow Phases (Suite Averages)
0                        25                       50                       75                     100
├────────────────────────┼────────────────────────┼────────────────────────┼────────────────────────┤
│ Visual Transcription   ███████████████ 38.6                                                       │
│ Philological Annot.    ███████████████████████ 58.1                                              │
│ TEI-XML Encoding       █████████████████████████ 64.0                                            │
│ Lacuna Handling        ███████████████████████████ 68.5                                          │
│ Textual Collation      █████████████████████████████████ 74.2                                    │
│ Source Translation     ███████████████████████████████████████ 88.4                              │
└────────────────────────┴────────────────────────┴────────────────────────┴────────────────────────┘
```

Frontier models excel at **Translation** (mean 88.4) and **Collation** (mean 74.2). If a human scholar provides an accurate diplomatic text, LLMs construct critical apparatuses across divergent witnesses with near-human precision. Conversely, in **Visual Transcription**, average suite quality drops to 38.6. Multimodal models are fundamentally hindered by visual OCR limitations on ancient hands, confirming that transcription remains the irreplaceable locus of human expertise.

### Forensic Error Taxonomy
Our qualitative error audit across thousands of generated tokens uncovers four distinct palaeographical failure mechanisms:

#### 1. Physical Crack Confabulation
On degraded parchment and leather (4Q530), models routinely interpret dark, linear physical fissures, creases, and delamination borders as strokes of carbon ink. In Fragment 1, models misread vertical leather fractures as vertical letter stems (`nun`, `waw`, `lamed`), generating the spurious narrative clause `ויעלו מן את` ("and they went up from..."). 

To test this systematically, we executed a **blank-leather control experiment**, ingesting 9 high-resolution images of completely uninscribed, blank Qumran leather patches. Unconstrained models (e.g., Gemini 3.1 Pro) generated full transcriptions for **9 out of 9 blank patches**, hallucinating entire theological verses from blank hide. In contrast, disciplined models (Claude Opus 4.8 and GPT-4o) correctly detected the absence of ink and generated zero text runs.

#### 2. Prior-Knowledge and Memorization Intrusion
When manuscript text is partially faded or abraded, models override pixel evidence with memorized critical text. In *Vat. gr. 2125*, when presented with idiosyncratic 6th-century uncial lines from Isaiah, models frequently substituted standard printed Septuagint readings from Rahlfs-Hanhart, erasing authentic scribal variants.

#### 3. Palaeographical Glyph Confusion
Models exhibit predictable confusion matrices when encountering historical letterforms:
* **Greek Uncial Ovals:** Models systematically confuse narrow oval majuscules: `Ε` $\leftrightarrow$ `Θ` $\leftrightarrow$ `Ο` $\leftrightarrow$ `Ϲ` (e.g., transcribing `ΕΙϹΟΔΟΝ` as `ΕΙϹΟΛΟΝ`).
* **Greek Uncial Diagonals:** Frequent confusion between `Α`, `Δ`, and `Λ`.
* **Latin Minuscule Minims:** Models frequently misinterpret medieval long-s (`ſ`) as keyboard `f` (`Terribiliſ` $\rightarrow$ `Terribilif`), and misread ligature clusters such as `ſci` as `ſeui`.

---

## 7. Technical Mitigations: Taming the Generative Impulse

To mitigate these systemic failure modes, our project engineered three technical interventions that significantly improve transcription discipline:

### 1. Dual-Image Multispectral Feeding
To suppress crack confabulation on the Dead Sea Scrolls, we implemented dual-image ingestion. By passing both a full-color visual spectrum photograph (showing surface physical topography) and a 924-nanometer infrared capture (where carbon ink absorbs light while surface stains disappear) into the model simultaneously, the vision encoder cross-references pixel features. In Claude Opus 4.8, dual-image feeding reduced crack-induced character hallucinations by over 40%.

### 2. Negative Constraint Persona Engineering
To counteract formal stuckness, standard prompts were replaced with strict negative-constraint philological personas:
```
"You are a strict diplomatic philologist working on ancient manuscripts. 
Do NOT normalize spelling variations. Preserve all scribal anomalies, itacisms, 
and phonetic spellings exactly as visible on the parchment. Never expand Nomina 
Sacra silently. When a character is broken or lost in a lacuna, you must output 
brackets [...] and state that the text is illegible."
```
Explicitly warning models that modernizing text constitutes a scoring penalty significantly improved diplomatic fidelity.

### 3. Epistemic Abstention Scoring
We reformed the scoring metrics in `editio-bench` to separate deliberate abstention from failure. When an ancient fragment is severely abraded beyond human legibility, a model that outputs an explicit refusal ("This fragment is illegible due to surface delamination") is credited with scholarly restraint, ensuring that honest humility is never ranked below reckless confabulation.

---

## 8. Implications: Transforming Digital Humanities and Religious Studies Pedagogy

The empirical findings of this project have profound ramifications for both scholarly editorial practice and university education in religious studies.

### Inverting the Scholarly Editorial Workflow
The traditional editorial workflow in digital humanities is an inverted pyramid: a senior scholar or research assistant spends 90% of their project allocation hunched over light tables or digital zooms performing mechanical keystroke transcription of legible letters. Only the remaining 10% of their time is available for high-level textual criticism, collation of recensions, and theological commentary.

```
TRADITIONAL SCHOLARLY WORKFLOW                 AI-ASSISTED HITL WORKFLOW
┌──────────────────────────────────────┐       ┌──────────────────────────────────────┐
│ 90% Manual Keystroke Transcription   │       │ 10% Automated Draft Generation       │
│     (Mechanical decipherment)        │  ──►  │     (AI drafts diplomatic & collation│
├──────────────────────────────────────┤       ├──────────────────────────────────────┤
│ 10% Textual Criticism & Commentary   │       │ 90% Forensic Auditing & Curation     │
│     (Theological & historical analysis       │     (Scholar as text critic & curator│
└──────────────────────────────────────┘       └──────────────────────────────────────┘
```

By integrating our HITL framework, this workflow is decisively inverted. Generative AI drafts candidate diplomatic layers, preliminary apparatus entries, and morphological segmentations in minutes. The scholar is liberated from mechanical typing and elevated to the role of **forensic text critic, prompt architect, and curator**. Furthermore, by running multi-model consensus panels, the computer automatically identifies and highlights the exact loci where competing models disagree, directing the human scholar’s expert gaze directly to the most philologically significant cruxes.

### The Classroom: Teaching Religious Studies in the Age of AI
The theme of RESAC 2026—*Teaching, Technology, and the Future of Religious Studies*—reflects an urgent pedagogical crisis. In biblical Hebrew, Greek, and Latin language courses, students are increasingly turning to tools like ChatGPT to generate translations and parse paradigms. Prohibiting these tools is unenforceable; accepting their smooth, uncurated outputs undermines foundational language acquisition.

Our project provides a battle-tested pedagogical solution: **we transform students from passive AI consumers into forensic manuscript auditors**.

Instead of assigning students the passive task of translating a standardized, modern printed text, we provide them with high-resolution digital facsimiles of authentic ancient manuscripts (e.g., Codex Marchalianus or 4Q530) alongside raw, uncurated AI transcriptions and translations. Students are tasked with conducting a **Four-Part Forensic Audit**:
1. **Crack Detection:** Identify where the AI mistook a parchment fissure or shadow for an ink stroke.
2. **Stuckness Interrogation:** Locate every instance where the AI silently normalized an authentic 6th-century itacism into textbook Classical Greek.
3. **Lacuna Vigilance:** Audit whether the AI respected physical parchment tears with `[...]` or hallucinated words to bridge the gap.
4. **Abbreviation Forensic:** Verify whether the AI accurately expanded *nomina sacra* or misread medieval ligatures.

When students engage in this forensic audit, their learning shifts from rote memorization to active critical interrogation. They immediately confront the material reality of ancient texts: that scriptures are not abstract digital strings, but fragile physical artifacts inscribed by fallible human hands. In learning to catch the machine's hallucinations, students master the historical disciplines of palaeography, textual transmission, and critical hermeneutics far more deeply than through traditional translation exercises alone.

---

## 9. Conclusion

Generative artificial intelligence will not autonomously digitize the ancient world, nor will it replace the philologist. What our empirical benchmarks prove is that large multimodal models are powerful, brittle, and seductive instruments: extraordinarily capable of synthesizing collations and parsing complex syntax, yet fundamentally vulnerable to visual confabulation, formal stuckness, and commercial platform censorship.

The future of digital scholarly editing lies neither in uncritical technological hype nor in defensive philological retreat. It lies in **transparent, reproducible, Human-in-the-Loop governance**. By grounding machine assistance in rigorous multi-corpus gradients, calibrated 16-task editorial suites, and vigilant human auditing, we can harness the computational velocity of generative AI while preserving the unyielding fidelity that ancient sacred texts demand.

---

### Project Deliverables & Open Research Access

All research assets developed under this SSHRC Insight Development Grant are publicly archived, version-controlled, and open-source:
* **Authoritative Benchmark Registry:** [`resac2026/PROVENANCE.md`](file:///home/kmpenner/projects/Research/IDG/resac2026/PROVENANCE.md)
* **Master Clean Suite Data:** [`resac2026/clean_suite_master.csv`](file:///home/kmpenner/projects/Research/IDG/resac2026/clean_suite_master.csv)
* **Open-Source Evaluation Suite:** [`editio-bench`](file:///home/kmpenner/projects/Research/IDG/editio-bench)
* **Master Work Ledger:** [`LEDGER.md`](file:///home/kmpenner/projects/Research/IDG/LEDGER.md)
* **Slide Deck & Script:** [`resac2026/RESAC_2026_slides.md`](file:///home/kmpenner/projects/Research/IDG/resac2026/RESAC_2026_slides.md)
