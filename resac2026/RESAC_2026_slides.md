# Digitizing Ancient Religious Texts in the Age of Artificial Intelligence
## Empirical Realities, Methodological Traps, and the Human-in-the-Loop Text Critic

**Conference:** RESAC 2026 (*Teaching, Technology, and the Future of Religious Studies*)  
**Session:** Saturday, September 26, 2026 · 1:30–3:00 PM · Panel 4, Memorial University  
**Format:** 12 Slides · 16 Minutes Delivery (+ 2–4 Min Q&A)  
**Principal Investigator:** Dr. Ken M. Penner (St. Francis Xavier University)  
**Lead Research Assistant & Auditor:** Demarquis Moss  
**Project:** SSHRC Insight Development Grant (`R0253025`)  

---

### Slide 1: Title & The Fluency Trap

* **Slide Timing:** 0:00 – 1:15 (1 min 15 sec)
* **Visual Layout:**
  * **Title:** Digitizing Ancient Religious Texts in the Age of Artificial Intelligence
  * **Subtitle:** Empirical Realities, Methodological Traps, and the Human-in-the-Loop Text Critic
  * **Split-Screen Graphic:**
    * *Left:* High-resolution macro image of Dead Sea Scroll fragment **4Q530** (abraded carbon on cracked leather; blank voids and fractures).
    * *Right:* A commercial multimodal LLM’s output window displaying a beautifully vocalized, grammatically flawless narrative dialogue in Classical Hebrew/Aramaic that does not exist anywhere on the artifact.
  * **Callout Banner:** *"In generative AI, fluency is not fidelity—fluency is the disguise of confabulation."*
* **Speaker Script:**
  > "Thank you, and good afternoon. 
  >
  > On the left side of your screen is a 2,000-year-old fragment of the Dead Sea Scrolls—specifically 4Q530, the *Book of Giants*, written in carbon ink on decaying leather. When a human palaeographer encounters a hole or an abrasion on this parchment, they exercise disciplined restraint: they record square brackets, `[...]`, denoting missing text, and they stop.
  >
  > On the right side is what happened when we fed that exact image to a modern frontier vision-language model. The model did not stop. It suffered what can only be described as an existential panic over the empty space: it hallucinated a grammatically perfect, theological speech filling the void from whole cloth.
  >
  > In biblical studies and textual criticism, we have been trained to associate grammatical fluency with scholarly competence. But in generative AI, **fluency is not the measure of success; fluency is the disguise of confabulation**. Today, I want to present the empirical findings of our SSHRC-funded project evaluating over 30 contemporary frontier and open-weight models across three ancient language corpora, and demonstrate how our Human-in-the-Loop framework transforms the scholar and the student from passive keystroke transcribers into forensic text critics."

---

### Slide 2: The Digitization Crisis & The Four Methodological Traps

* **Slide Timing:** 1:15 – 2:45 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** The Promise vs. The Reality: Why General-Purpose AI Fails Ancient Texts
  * **Left Column — The Scale of the Backlog:**
    * 25,000+ Dead Sea Scrolls fragments (IAA)
    * 400,000+ Cairo Genizah fragments
    * 500,000+ Oxyrhynchus papyri & monastic codices
    * *The Bottleneck:* Decades of specialized training; months of manual labor per folio.
  * **Right Column — The Four Hidden Traps in Prior AI Work:**
    1. **The Benchmark Deception:** Testing "transcription" without attaching manuscript images (models merely recite memorized 19th-century printed editions).
    2. **Formal Stuckness:** Models compulsively normalize archaic scribal spellings (itacisms, defective orthography) into modern standardized lexicons.
    3. **Lacuna Blindness:** RLHF conditioning forces models to be conversational and "complete," penalizing epistemic restraint.
    4. **Safety Filter Interference:** Commercial platforms false-flagging ancient texts (e.g. Gemini 3.7 Flash 100% blocked on Greek Isaiah; Claude Opus 5 blocking 12/12 Aramaic units as 'violent content').
* **Speaker Script:**
  > "Every digital humanist is acutely aware of the heritage crisis: hundreds of thousands of fragmented religious texts remain locked in library vaults because traditional diplomatic editing requires immense, painstaking manual labor. 
  >
  > When generative vision models arrived, the digital humanities divided into two camps: speculative tech evangelism claiming AI could 'read ancient scrolls autonomously,' and philological nihilism dismissing AI as an untrustworthy toy.
  >
  > In auditing the early scholarship, we discovered four fatal methodological traps blocking a real solution. First: early AI benchmarks claimed 95% transcription accuracy, but our forensic audit revealed the researchers never actually attached the manuscript images to their API calls! The models weren't reading parchment; they were reciting 19th-century critical editions memorized during pre-training.
  >
  > Second: 'Formal Stuckness'—RLHF training aggressively forces models to output standard dictionary forms, silently erasing the dialectal anomalies that textual critics use to date scribal hands. 
  >
  > Third: naive error metrics perversely reward models that wildly guess missing letters over honest models that record lacunae.
  >
  > And fourth: commercial safety classifiers routinely misinterpret apocalyptic judgment and ancient sacrifice, censoring scholarly queries without warning."

---

### Slide 3: The Multi-Corpus Script & Damage Gradient

* **Slide Timing:** 2:45 – 4:15 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Corpus Architecture: The Empirical Script & Damage Gradient
  * **Three-Tier Progression Graphic:**
    ```
    [TIER 1: LOW DIFFICULTY]        [TIER 2: MODERATE DIFFICULTY]        [TIER 3: PHYSICAL LIMIT]
    Latin Isidore (§36–40)          Greek Codex Marchalianus             Aramaic 4Q530 (Giants)
    • Vat.lat.629, f. 3v            • Vat. gr. 2125, p. 11               • IAA Multispectral Plates
    • Caroline Minuscule (clean)    • 6th c. Uncial Majuscule            • Fragmented, delaminated
    • 2-Column, high contrast       • Scriptio continua, Nomina Sacra    • Carbon ink on dark leather
    • Best CER: 0.041 (Gemini 3.1)  • Best CER: 0.036 (Gemini 3.1)       • Best CER: 0.754 (Physical limit)
    ```
  * **Key Discovery Highlight Box:**
    * *The State C Ruling:* Proved that early Greek error rates (12–15% CER) were artifacts of flawed ground truth staging. When audited against canonical diplomatic uncials (1,287 chars), Greek error dropped to 3.65%.
* **Speaker Script:**
  > "To build a valid scientific baseline, we rejected the idea that 'ancient manuscripts' constitute a single problem. We designed an empirical gradient across three distinct palaeographical and preservation environments.
  >
  > At the low-difficulty tier, we have Latin Caroline minuscule on clean 12th-century parchment from *Vat.lat.629*. Here, top models achieve exceptional fidelity: Gemini 3.1 Pro scores a Character Error Rate of 4.1%, and Claude Opus scores 5.3% once allographs like long-s and r-rotunda are accounted for.
  >
  > In the middle tier, we have 6th-century Greek uncial majuscule from Codex Marchalianus (*Vat. gr. 2125*). Here there are no word spaces (*scriptio continua*), words wrap across lines without hyphens, and divine names are abbreviated as *nomina sacra*. When we audited the ground truth and locked our canonical 'State C' diplomatic baseline, top vision models achieved 3.65% CER.
  >
  > Finally, at the extreme tier, we confront the Dead Sea Scrolls: 4Q530. Carbon ink on shredded, oxidized, warped leather. Here, character error rates collapse to over 75%, and word error rates hover at or above 1.0 for every model tested. This is the physical boundary of unassisted visual AI."

---

### Slide 4: Beyond Transcription: The 16-Task Editorial Suite (`editio-bench`)

* **Slide Timing:** 4:15 – 5:45 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Digital Scholarly Editing as a Multi-Phase Pipeline
  * **Workflow Lifecycle Diagram:**
    ```
    ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
    │ 1. TRANSCRIPTION│ ──► │  2. COLLATION   │ ──► │  3. TRANSLATION │
    │ Direct pixel    │     │ Parallel witness│     │ Semantic &      │
    │ diplomatic uncial│    │ apparatus build │     │ syntactic fidelity│
    └─────────────────┘     └─────────────────┘     └─────────────────┘
             │                                               │
             ▼                                               ▼
    ┌─────────────────┐                             ┌─────────────────┐
    │4. LACUNA CONTROL│                             │ 5. TEI ENCODING │
    │ Epistemic honest│                             │ Morphological & │
    │ [...] discipline│                             │ metadata headers│
    └─────────────────┘                             └─────────────────┘
    ```
  * **Scoring Panel:** Automated consensus scoring (MiniMax-M3 + Gemini 3.8 Flash + DeepSeek-V4 Flash tiebreak) on a 0–100 calibrated rubric.
* **Speaker Script:**
  > "Our second breakthrough was recognizing that digital scholarly editing is not just OCR. A critical edition is a five-phase intellectual pipeline.
  >
  > To evaluate this, we engineered an open-source evaluation suite: `editio-bench`. It tests models across 13 core textual tasks and 3 multimodal visual tasks:
  >
  > Phase 1 is Visual Transcription: transcribing raw pixels without modernized spaces or silent expansions.
  > Phase 2 is Collation: constructing a critical apparatus across divergent witnesses—comparing the Aramaic *Book of Giants* fragments across 4Q530, 4Q531, and 6Q8, or comparing Greek recensions in the *Lives of the Prophets*.
  > Phase 3 is Translation: evaluating syntactic fidelity, waw-consecutive handling, and construct chains.
  > Phase 4 is Lacuna Handling: testing whether a model admits what is lost or hallucinates through physical breaks.
  > And Phase 5 is Annotation and TEI-XML Encoding: producing valid header metadata and morphological analysis.
  >
  > Each task is graded on an objective 0-to-100 rubric against human-established ground truth, scored by an independent consensus panel."

---

### Slide 5: The Three-Tier Human-in-the-Loop (HITL) Architecture

* **Slide Timing:** 5:45 – 7:15 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Human-in-the-Loop Governance: The Scholarly Quality Auditor
  * **The Three Verification Gates:**
    ```
    ┌─────────────────────────────────────────────────────────────────────────┐
    │ GATE 1: DIAGNOSTIC VALIDITY                                             │
    │ Audit task prompts to ensure they test genuine palaeography, not trivia.│
    ├─────────────────────────────────────────────────────────────────────────┤
    │ GATE 2: JUDGE PROMPT EFFICACY                                           │
    │ Verify automated judges strictly enforce lacuna & normalization rules.  │
    ├─────────────────────────────────────────────────────────────────────────┤
    │ GATE 3: SCORE CALIBRATION & INTER-ANNOTATOR RELIABILITY                 │
    │ Calibrate automated consensus grades against human blind evaluations.   │
    └─────────────────────────────────────────────────────────────────────────┘
    ```
  * **Scholarly Principle:** The Human-in-the-Loop is not an emergency brake; the Human-in-the-Loop is the architect, auditor, and final arbiter of truth.
* **Speaker Script:**
  > "Under our governance framework established this September, we settled a crucial principle: this research is not about demonstrating that AI can replace human text critics. Humans establish ground truth; AI proposes hypotheses.
  >
  > Our Lead Research Assistant, Demarquis Moss, operates as the system-wide Scholarly Quality Auditor across three mandatory verification gates.
  >
  > In Gate 1—Diagnostic Validity—Demarquis audits our benchmark tasks to guarantee that the prompts genuinely test authentic philological challenges rather than superficial knowledge.
  >
  > In Gate 2—Judge Efficacy—we verify that our automated LLM judges cannot be fooled by formatting tricks, ensuring that silent modernization and unflagged lacuna-filling receive heavy point deductions.
  >
  > And in Gate 3—Calibration—we audit automated scores directly against human blind grading, establishing inter-annotator reliability between human scholarship and machine judgment. This ensures that every published score represents real scholarly validity."

---

### Slide 6: Forensic Anatomy of AI Hallucinations

* **Slide Timing:** 7:15 – 9:15 (2 min 00 sec)
* **Visual Layout:**
  * **Header:** Forensic Error Taxonomy: Unmasking Confabulations
  * **Panel A: "Crack Confabulation" (4Q530 Frg. 1):**
    * Manuscript crop showing a diagonal crack.
    * Model reading the crack as ink strokes, generating `ויעלו מן את`.
  * **Panel B: The Blank-Leather Control (Hallucination Index):**
    * 9 blank, uninscribed leather fragments from Qumran fed to 7 vision models.
    * *Prolific Hallucinators (e.g. Gemini 3.1 Pro):* Generated text for 9 out of 9 blank patches!
    * *Disciplined Abstainers (Claude Opus 4.8 & GPT-4o):* Produced 0 out of 9 text runs, honestly stating no ink was present.
  * **Panel C: Uncial & Minuscule Glyph Confusion:**
    * Narrow ovals: `Ε` $\leftrightarrow$ `Θ` $\leftrightarrow$ `Ο` $\leftrightarrow$ `Ϲ` (e.g. `ΕΙϹΟΛΟΝ` for `ΕΙϹΟΔΟΝ`).
    * Caroline minims: Long-s `ſ` misread as keyboard `f` (`Terribiliſ` $\rightarrow$ `Terribilif`).
* **Speaker Script:**
  > "Let us look at the forensic evidence. Our benchmarks revealed that AI hallucination on ancient artifacts is not random noise; it falls into distinct, reproducible failure modes.
  >
  > The first is 'Crack Confabulation.' Look at Panel A. Because vision models are trained on high-contrast documents, they interpret the dark shadow of a 2,000-year-old parchment fracture as a stroke of carbon ink. Here, the crack is read as a sequence of vertical characters, spinning out an entirely fabricated phrase.
  >
  > To prove this scientifically, we ran a blank-leather control experiment: we fed 9 completely blank, uninscribed fragments of Qumran leather to seven leading models. The results were startling: eager models generated transcriptions on all nine blank fragments, hallucinating entire biblical verses! Meanwhile, disciplined models like Claude Opus 4.8 and GPT-4o inspected the leather, recognized the absence of ink, and generated zero lines of text. 
  >
  > Finally, in Greek and Latin, models suffer from glyph shape confusion. In Egyptian uncial majuscule, they confuse narrow oval characters—epsilon, theta, omicron, and lunate sigma. In Latin, they confuse the medieval long-s (`ſ`) with the letter `f`, and break down completely on complex ligature contractions."

---

### Slide 7: Quality, Cost, and Latency: The Pareto Frontiers

* **Slide Timing:** 9:15 – 10:45 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Empirical Suite Leaderboard & The Pareto Efficiency Frontiers
  * **Embedded Chart:** `clean_chart_pareto_cost.png` (Quality vs. Cost on logarithmic scale)
  * **Authoritative Leaderboard Table (13/13 Scored Tasks):**
    | Model Configuration | Quality (0–100) | Run Cost (USD) | Latency | Status / Frontier |
    | :--- | :---: | :---: | :---: | :--- |
    | **Claude Fable 5.1** (none) | **90.33** | $1.72 | 503s | Quality Frontier Peak |
    | **GPT-6 Astra** (none) | **83.54** | $0.60 | 291s | Balanced Frontier |
    | **Gemini 3.1 Pro** (none) | **83.15** | $0.69 | 318s | High-tier Classical |
    | **Gemini 3.7 Flash** (low) | **80.38** | **$0.1376** | **87s** | **Efficiency Anchor** |
    | **DeepSeek V4.1 Flash** (low)| **70.50** | $0.2192 | 568s | Mid-tier Open Frontier |
    | *Nex-N2.5-Pro:free* (low) | 60.73 | $0.57* | 12,436s | Free Queue Bottleneck |
    | *Ling-3.0-Flash-VL:free* (none)| 39.38 | $0.05* | 122s | Coptic Script Collapse |
  * *Note: Free model run costs reflect judge panel fees.*
* **Speaker Script:**
  > "When we plot all 62 model configurations across our verified suite, clear Pareto frontiers emerge.
  >
  > At the absolute frontier of quality, Anthropic's Claude Fable 5.1 anchors the peak at 90.3 out of 100, demonstrating remarkable philological discipline, though costing $1.72 per full suite run.
  >
  > In the balanced tier, OpenAI's GPT-6 Astra achieves 83.5 at roughly one-third the cost ($0.60).
  >
  > But the single most compelling finding for grant-funded digital humanities projects is Google's Gemini 3.7 Flash at low reasoning effort: it delivers a quality score of 80.4 at a staggering cost of just fourteen cents ($0.1376) and an average task latency under 7 seconds. 
  >
  > Conversely, our audit of free-tier endpoints exposes major operational hazards. Nex-Pro achieved a respectable 60.7 quality score, but required over 3.5 hours of queue latency. And when we tested InclusionAI's Ling-3.0-Flash-VL, it scored zero on Greek uncial transcription because its visual tokenizer suffered catastrophic script drift, transcribing Greek majuscules into Coptic Unicode characters!"

---

### Slide 8: The Workflow Phase Heatmap

* **Slide Timing:** 10:45 – 12:15 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Workflow Phase Heatmap: Where AI Excels and Where It Collapses
  * **Embedded Heatmap Graphic:** `clean_chart_heatmap.png`
  * **Summary Score Bar by Phase (Suite Averages):**
    * **Translation:** 88.4 / 100 — High fluency and syntactic fidelity across Latin & Greek.
    * **Collation:** 74.2 / 100 — Excellent at identifying textual variants across witnesses.
    * **Lacuna Handling:** 68.5 / 100 — Disciplined models bracket gaps; weaker models confabulate.
    * **TEI Encoding:** 64.0 / 100 — Well-structured XML, but prone to omitting bibliographic attributes.
    * **Annotation:** 58.1 / 100 — Struggles with non-standard Latin contractions & Semitic morphology.
    * **Visual Transcription:** **38.6 / 100** — The fundamental bottleneck of digital editing.
* **Speaker Script:**
  > "This heatmap illustrates the core insight of our project: an LLM’s competence depends entirely on which phase of the editorial workflow you assign to it.
  >
  > In downstream semantic tasks—Translation and Collation—frontier models perform at near-expert levels, scoring in the mid-80s to upper-90s. If you supply an accurate diplomatic text, models can collate variants across parallel fragments and construct a critical apparatus in seconds.
  >
  > But as you move upstream toward the physical artifact, performance plummets. In Annotation, models struggle to expand non-standard scribal abbreviations in medieval Latin. 
  >
  > And in Visual Transcription, the average suite score drops to 38.6 out of 100. Why? Because general-purpose vision encoders are optimized for reading highway signs, menus, and receipts—not 6th-century uncial majuscules or fragmented Aramaic leather. Visual transcription remains the indispensable domain of the human palaeographer."

---

### Slide 9: Technical Mitigations: Taming the Model

* **Slide Timing:** 12:15 – 13:45 (1 min 30 sec)
* **Visual Layout:**
  * **Header:** Technical Mitigations: Dual-Image Ingestion & Prompt Engineering
  * **Mitigation 1: Dual-Image Multispectral Feeding (Visible + Infrared):**
    * Diagram showing simultaneous ingestion of Visible Colour (showing surface topography and cracks) alongside Infrared (IAA 924nm, showing carbon ink absorption).
    * Result: Cut crack confabulation by over 40% in Claude Opus.
  * **Mitigation 2: Negative Constraint Personas:**
    * Callout Box with Prompt Syntax:
      > *"You are a strict philologist. Do NOT normalize spelling variations. Preserve all scribal anomalies exactly as transcribed. Never convert `ΥΠΠΕΑΝΑϹ` to `ὑπὲρ ἄναξ`. When text is broken, output brackets `[...]`."*
  * **Mitigation 3: Epistemic Abstention Scoring:**
    * Modifying evaluation algorithms so that declaring an image illegible is rewarded rather than penalized with a 0-score.
* **Speaker Script:**
  > "How do we overcome these failures? We developed three empirical mitigations.
  >
  > First, for the Dead Sea Scrolls, we implemented Dual-Image Multispectral Ingestion. By passing both the visible colour photograph and the 924-nanometer infrared capture to the model simultaneously, the vision encoder can cross-reference the two layers. If a dark line is present on the colour scan but disappears under infrared, the model learns that it is a physical shadow or fissure, not carbon ink.
  >
  > Second, we engineered negative constraint system prompts. By explicitly instructing the model that it is a strict philologist and warning it that normalizing scribal spelling slips is an error, we suppressed the formal stuckness impulse.
  >
  > Third, we reformed our scoring architecture: we separated abstention from error. When an ancient fragment is genuinely abraded beyond human legibility, an AI model that says 'this text cannot be read' is demonstrating scholarly wisdom, and our scoring must reward that epistemic restraint."

---

### Slide 10: Implications for Scholarship: Inverting the Workflow

* **Slide Timing:** 13:45 – 15:00 (1 min 15 sec)
* **Visual Layout:**
  * **Header:** The Digital Text Critic: Inverting the Scholarly Workflow
  * **Workflow Inversion Comparison:**
    * **Traditional Workflow:**
      ```
      90% of Time: Mechanical keystroke transcription & decipherment
      10% of Time: Critical analysis, collation, and historical commentary
      ```
    * **AI-Assisted HITL Workflow:**
      ```
      10% of Time: AI drafts diplomatic layers & apparatus candidates
      90% of Time: Scholar acts as forensic auditor, critical evaluator, and curator
      ```
  * **Multi-Model Consensus Voting:**
    * Triangulating three distinct model families (Anthropic + Google + OpenAI) to immediately flag ambiguous loci where the models disagree.
* **Speaker Script:**
  > "The scholarly implication of our research is not that the philologist is obsolete. Rather, generative AI completely inverts the editorial workflow.
  >
  > Traditionally, an editor spends 90% of their project timeline hunched over light tables or magnification screens doing the mechanical keystroke transcription of legible letters, leaving only 10% for deep historical and theological analysis.
  >
  > In our Human-in-the-Loop workflow, the AI generates candidate diplomatic transcriptions, preliminary collations, and morphological tags in seconds. The scholar’s role is inverted: they spend 90% of their time acting as a forensic auditor, cross-examining candidate readings, interrogating ambiguous loci, and curating the critical text. 
  >
  > By utilizing multi-model consensus—running three competing model families in parallel—the computer highlights exactly where the models diverge, directing the scholar’s expert attention immediately to the most textually significant problems."

---

### Slide 11: Implications for Teaching: The Student as Forensic Auditor

* **Slide Timing:** 15:00 – 16:15 (1 min 15 sec)
* **Visual Layout:**
  * **Header:** AI in the Religious Studies Classroom: From Passive Consumer to Forensic Auditor
  * **The Pedagogical Dilemma:**
    * Students are already using ChatGPT to translate biblical Greek and Hebrew, treating smooth output as gospel truth.
  * **The Pedagogical Solution: The 4-Criterion Forensic Audit Exercise:**
    ```
    ┌────────────────────────────────────────────────────────────────────────┐
    │ 1. CRACK DETECTION: Did the AI transcribe leather damage as letters?  │
    ├────────────────────────────────────────────────────────────────────────┤
    │ 2. STUCKNESS CHECK: Did the AI erase authentic historical itacisms?    │
    ├────────────────────────────────────────────────────────────────────────┤
    │ 3. LACUNA INTEGRITY: Did the AI respect physical holes with `[...]`?   │
    ├────────────────────────────────────────────────────────────────────────┤
    │ 4. NOMINA SACRA: Did the AI expand scribal abbreviations silently?     │
    └────────────────────────────────────────────────────────────────────────┘
    ```
  * **Pedagogical Outcome:** Deep palaeographical vigilance, critical thinking, and technical literacy.
* **Speaker Script:**
  > "This brings us directly to the theme of RESAC: *Teaching, Technology, and the Future of Religious Studies*.
  >
  > Every professor in this room knows that our students are already using generative AI to translate Hebrew, Greek, and Latin texts for their coursework. Banning these tools is futile; accepting their output uncritically is disastrous.
  >
  > Our project offers an actionable pedagogical alternative: **we turn students into forensic manuscript auditors**.
  >
  > In our advanced textual criticism and language courses, we do not ask students to transcribe a clean manuscript from scratch. Instead, we provide them with high-resolution digital facsimiles alongside raw, unedited AI transcriptions, and we task them with grading the machine:
  > *Where did the model transcribe a leather crack as an ink stroke?*
  > *Where did the model erase a genuine 6th-century itacism to match standard textbook Greek?*
  > *Where did it invent text across a tear in the parchment?*
  >
  > In completing this forensic audit, students engage in far deeper palaeographical scrutiny and textual criticism than they ever did through passive rote translation. They learn that in religious studies, our sacred texts are physical, material artifacts—and that true literacy means learning to interrogate the machine."

---

### Slide 12: Conclusion & Deliverables

* **Slide Timing:** 16:15 – 17:00 (45 sec)
* **Visual Layout:**
  * **Header:** Summary & Open Research Deliverables
  * **Three Core Takeaways:**
    1. **Fluency $\neq$ Fidelity:** Generative fluency masks hallucination; epistemic restraint is the true mark of scholarship.
    2. **The Damage Gradient:** AI excels on clean Caroline minuscule (CER 4%), achieves solid results on uncial Greek (CER 3.6%), but reaches a hard physical limit on fragmented leather.
    3. **Human-in-the-Loop Supremacy:** AI is not the author; it is a hypothesis generator governed by the scholarly auditor.
  * **Project Deliverables & Repository QR Code:**
    * Open-Source Suite: `editio-bench`
    * Data Provenance Registry: `PROVENANCE.md`
    * Project URL: `github.com/kmpenner/IDG`
  * **Contact:** Dr. Ken M. Penner (`kpenner@stfx.ca`) · Demarquis Moss
* **Speaker Script:**
  > "To conclude: artificial intelligence will not autonomously digitize the ancient world. But properly governed by a Human-in-the-Loop framework, it will allow human scholars and students to digitize, collate, and understand ancient religious texts faster and more rigorously than ever before.
  >
  > All of our benchmarks, code, rubrics, and data provenance registries are open-source and freely accessible. 
  >
  > Thank you very much, and I look forward to your questions."

---

## Technical Q&A Cheat Sheet (For Panel Discussion)

* **Q1: Why not fine-tune an open-source model on Dead Sea Scrolls imagery?**
  * *Answer:* The entire surviving Dead Sea Scrolls corpus contains fewer than 30,000 fully legible words across thousands of fragmented hands. Deep vision transformers require millions of tokens to avoid overfitting; fine-tuning on tiny manuscript corpora leads to severe memorization and exacerbated confabulation.
* **Q2: What is the practical cost of digitizing a full manuscript codex with this workflow?**
  * *Answer:* Using our efficiency frontier anchor (`google/gemini-3.7-flash` at $0.0137/task), drafting a complete 5-phase critical edition of a 300-page ancient codex costs under $45 in API fees, making this methodology viable for underfunded humanities departments.
* **Q3: How do you handle intellectual property and library image rights?**
  * *Answer:* All images (Vatican DigiVatLib, IAA Leon Levy) are ingested under academic fair dealing / research exceptions at calibrated resolutions, with raw high-resolution facsimiles remaining under institutional ownership.
