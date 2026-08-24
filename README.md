# dse-ai-benchmarks

**Methodological Validation of Generative AI in Digital Scholarly Editing**  
*SSHRC Insight Development Grant (IDG) Project | St. Francis Xavier University (Account: R0253025)*  
**Principal Investigator:** Dr. Ken M. Penner  

---

## 📌 Project Overview

Scholarly editing in the humanities is a resource-intensive process traditionally relying on deterministic computational tools. The primary objective of this project is to validate and determine the efficacy of Large Language Models (LLMs) and Generative AI for analyzing, structuring, and preparing ancient texts for digital scholarly editions. 

Rather than producing a single digital edition, this project establishes a **Methodological Blueprint** for how AI can reliably augment scholarly editorial workflows while mitigating hallucinations and maintaining strict philological accuracy.

### Core Research Questions
1. **Workflow Efficacy:** Which stages of scholarly editing (transcription, collation, translation, annotation) benefit most from Generative AI vs. traditional deterministic tools?
2. **Language Benchmarking:** Which LLMs demonstrate the highest philological precision for low-resource ancient languages (Ancient Greek, Hebrew, Aramaic, Latin)?
3. **Prompt & Context Engineering:** What prompt engineering strategies effectively minimize errors and hallucinations in complex ancient language processing?

---

## 🛠️ Project Phases & Workflows

- **Phase 1: Tool Gathering & Environment Setup** — Aggregation of baseline tools, datasets, and ground-truth critical editions.
- **Phase 2: Baseline & Deterministic Tool Evaluation** — Evaluating traditional tools across target textual corpora.
- **Phase 3: Linguistic Gap Analysis** — Categorizing LLM failure modes in ancient language orthography, morphology, and syntax.
- **Phase 4: LLM Benchmarking & Prompt Engineering** — Iterative prompt testing across frontier models (OpenAI, Anthropic, Gemini, OpenRouter).
- **Phase 5: Methodological Blueprint & Rubrics** — Developing standardized scoring rubrics and workflow specifications.
- **Phase 6: Case Studies & Verification** — Final verification across target ancient text corpora (Aramaic *Book of Giants*, Greek *Lives of the Prophets*, Latin *Martyrdom and Ascension of Isaiah*).

---

## 📂 Repository Structure

```
dse-ai-benchmarks/
├── benchmarking_protocols.md       # Standardized evaluation procedures
├── demarquis_instruction_manual.md # Step-by-step workflow guide for URA
├── greek_transcription_q_plan.md   # Greek Q transcription benchmarking plan
├── transcription/                  # Transcription prompt benchmarks & scripts
├── collation/                      # Text collation evaluation scripts
├── translation/                    # Ancient language translation prompts & tests
├── annotation/                     # Philological annotation & TEI-XML tagging
├── personnel/                      # Task guides and workflow documentation
└── task.md                         # Milestone tracking & project log
```

---

## 📜 Ground Truth Corpora

1. **Aramaic:** *Book of Giants* (Dead Sea Scrolls)
2. **Greek:** *Lives of the Prophets* (Codex Marchalianus)
3. **Latin:** *Martyrdom and Ascension of Isaiah*

---

## 📄 License & Attribution

Research supported by the Social Sciences and Humanities Research Council of Canada (SSHRC) Insight Development Grant program.
