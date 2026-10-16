## Imported Claude Cowork project instructions

## Dead Sea Scrolls (DJD) Transcription Sigla Conventions

When transcribing, parsing, or encoding Dead Sea Scrolls texts (following DJD conventions such as DJD I, pp. 46–48 and DJD 31, p. xviii):

| Siglum / Character | French (DJD) | Meaning | TEI / EpiDoc Encoding |
| :--- | :--- | :--- | :--- |
| **Circle above (`א֯` / U+05AF / `°`)** | *Lecture très vraisemblable* | **Very probable reading** | `<unclear cert="high">א</unclear>` |
| **Dot above (`א̇` / U+0307 / `•`)** | *Lecture incertaine* | **Uncertain reading** | `<unclear cert="low">א</unclear>` (or `<unclear>א</unclear>`) |
| **Dotted circle / dot (`◌` / U+25CC / `·` / `ooo`)** | *Traces de lettres* | **Traces of letters** (unidentifiable ink remnants) | `<gap reason="illegible" quantity="1" unit="character"/>` or `<unclear>◌</unclear>` |
| **Square brackets (`[ ]`)** | *Lacune* | **Lacuna** (lost on parchment) | `<supplied reason="lost">...</supplied>` (or `<gap reason="lost"/>`) |
| **Curly braces (`{ }` / `{{ }}`)** | *Lettre superflue* | **Superfluous letter** (scribal erasure/deletion) | `<del>...</del>` |
| **Angle brackets / carets (`< >` / `^ ^`)** | *Correction du scribe* | **Scribal correction / supralinear addition** | `<add place="above">...</add>` |
| **Double white brackets (`〚 〛`)** | *Vacat* | **Scribal blank space** | `<space type="vacat"/>` |
| **Parentheses `( )` in translation** | *Mots ajoutés* | Words added for clarity | |
| **Parentheses `(...)` in transcription** | *Lettres manquantes* | Estimated number of missing letters | |

## Work Ledger (`LEDGER.md`) & Governance (TRACER Protocol)

- This repository maintains a living **[`LEDGER.md`](file:///home/kmpenner/projects/Research/SSHRC/IDG/LEDGER.md)** defining source authority, settled baselines, active constraints, and open rulings.
- **Read First**: Always read `LEDGER.md` before drafting conference text, running scripts, or modifying data.
- **Respect Settled Baselines**: Ground truth decisions, allograph foldings, and evaluation frameworks recorded in `## 2. Settled Decisions` must not be reopened without explicit user instruction.
- **Open Questions**: Do not unilaterally resolve items marked `[OPEN - BLOCKED ON USER RULING]`.
- **Numbers of Record**: All citations, metrics, and tables must be cross-verified against `resac2026/PROVENANCE.md`.
- **Session Commits**: Record verified research decisions, score updates, or milestone changes into `LEDGER.md` when committing.

## Email Policy & Outgoing Communications

- **Draft First Policy**: When composing or preparing any email on Ken's behalf, always stage it in the **Drafts** folder.
- **Explicit Approval Required**: Never send an email immediately or autonomously. Always wait for Ken's explicit approval to send after he has reviewed the staged draft, text, recipients, and attachments.

## StFX Expense Claim Workflow

- **Direct Routing to Dean's Office**: Always submit completed expense claims directly to Greg Barry (`gbarry@stfx.ca`), Assistant to the Dean of Arts. Do not copy Dean Wojciech Tokarz or Accounts Payable on the initial submission. Greg fills in internal accounting/approval codes, obtains the Dean's signature, and forwards directly to Accounts Payable.
- **Submission Formats**: Always provide the updated official StFX General Expense form in Excel format (`.xlsx`), accompanied by a separate PDF package containing only the relevant itemized receipts and foreign currency exchange schedules.
- **Official Template on File**: The canonical blank template provided by the Dean's Office is archived at [`grant/budget/StFX_General_Expense_Form_TEMPLATE.xlsx`](file:///home/kmpenner/projects/Research/SSHRC/IDG/grant/budget/StFX_General_Expense_Form_TEMPLATE.xlsx) (and mirrored in [`Receipts/StFX_General_Expense_Form_TEMPLATE.xlsx`](file:///home/kmpenner/projects/Research/SSHRC/IDG/Receipts/StFX_General_Expense_Form_TEMPLATE.xlsx)). Always copy from this template and edit using `openpyxl` to preserve valid OpenXML schemas.

## Benchmark Efficiency Metric (Unified Loss)

When evaluating, comparing, or ranking model performance across scholarly benchmarks (such as `editio-bench` or OCR/HTR suites):
- **Do not use raw linear ratios** ($\text{pts}/\text{time}$ or $\text{pts}/\text{cost}$): they reward fast, cheap mediocrity and suffer from the "Fast Failure Trap".
- **Standard Metric**: Use the **Unified Efficiency Loss Metric** ($\mathcal{L}_{\text{unified}}$), where lower is strictly better:
  $$\mathcal{L}_{\text{unified}} = \left(\frac{1 - \text{pts}}{\text{pts}}\right) \times (\text{Cost} \times \text{Latency})$$
  - Points are normalized: $\text{pts} = \text{score} / 100 \in [0.0, 1.0]$.
  - $\left(\frac{1 - \text{pts}}{\text{pts}}\right)$ is the Odds of Error (error-to-success deficit).
  - $(\text{Cost} \times \text{Latency})$ is the Cost-Delay Product (CDP, in $\$ \cdot \text{s}$).
  - **Ties at 100.0% score** ($\mathcal{L} = 0.000$) are broken by lowest $\text{Cost} \times \text{Latency}$.
  - **Zero-score failures** ($0.0\%$) are assigned $\mathcal{L} = \infty$.

## Critical Edition Pipeline Routing (The "Google Duo" Policy)

When configuring or executing automated critical edition pipelines (e.g. Codex Marchalianus, Dead Sea Scrolls):
- **Vision & Diplomatic Transcription**: Always route to **Gemini 3.8 Flash** (or frontier multimodal models like Claude Fable / GPT-6 Astra). Never route manuscript images to Gemma 4 or lightweight text models (which score 0.0).
- **Collation & Critical Apparatus**: Route to **Gemini 3.8 Flash** for high-efficiency batch runs (98.5 score, 5.3s, $0.004) or **GPT-6 Astra** for 100.0 recall.
- **Linguistics & Translation**: Route to **Gemini 3.8 Flash** or **GPT-6 Luna**.
- **Fast TEI XML Scaffolding & NER**: Route basic TEI document templates (`catalogue-s`, `layout-s`, `transcribe-s`, `ner-s`, `apparatus-s`, `translate-s`) and NER tagging to **Gemma 4 31B (none)** (100% schema validity in 1.6–4.3s at ~$0.001/call) or **Claude Haiku 5.5 (none)**.
- **Complex Multi-Witness & Multi-Page TEI XML**: Route complex schema alignment (`normalize-s`, `reconcile-s`, `collate-s`, `commentary-s`) and master multi-page TEI XML compilation strictly to **Gemini 3.8 Flash** to avoid morphological hallucination and schema truncation.
- **Folio-to-Book Pipeline Architecture**: Always decouple the per-folio loop (Layout $\to$ Diplomatic $\to$ Reconciliation $\to$ Normalization) from book-level synthesis (Stitching $\to$ Collation $\to$ Translation $\to$ Patristic Commentary $\to$ Master TEI).
- **Scholarly Authority Triad & Corpus Modality**:
  - Critical editions must ground collation and commentary in external ground truth: Hebrew MT with morphology (Logos CDP), Greek base text and CATSS morphology (CCAT/Rahlfs), and patristic reception history (BiblIndex CDP).
  - *Deuterocanonical & Apocryphal Corpus Guard*: For compositions without an extant Hebrew Masoretic Text (e.g. Epistula Ieremiae, Wisdom, Baruch), pipelines must explicitly declare the absence of MT and forbid LLMs from inventing retroverted Hebrew or citing non-extant uncial witnesses (such as Codex Sinaiticus where lacunose or omitted).
- **Single Unified Monograph Output Policy**: Automated critical edition pipelines must culminate in a single, unified publication-grade academic monograph PDF rather than fragmented split documents (e.g. separating text/translation from commentary). The monograph must integrate Frontmatter, Codicological Introduction, Facing-Page Critical Edition, Continuous Text & Translation, Apparatus & Collation, Philological Commentary, Patristic Reception Index, and Bibliography.
- **Academic Typesetting & Bidirectional Font Invariants**:
  - **Engine**: Always use **LuaLaTeX with HarfBuzz font fallback** (`luaotfload.add_fallback`) over XeLaTeX for mixed polytonic Greek (`Gentium Book Plus`) and Hebrew (`Noto Serif Hebrew`) to prevent `map_char_to_glyph` DVI translation crashes.
  - **Geometry**: Typeset in Crown Octavo ($450 \times 666\text{ pt}$ / $6.25 \times 9.25\text{ in}$, inner margin 50 pt, outer 40 pt).
  - **Facing-Page Spread Parity**: Facing-page critical editions must strictly begin on an **even page (Verso)** (enforced via dynamic parity checks `\checkoddpage \ifoddpage \mbox{} \clearpage \fi`), placing the original diplomatic Greek on the left (Verso) and translation/notes on the right (Recto).
- **Palaeographical Titulus & Numeral Verification Gate**:
  - Critical codicological anchors (manuscript tituli, running headers, book numerals, and subscriptiones) must be rigorously cross-verified against high-resolution physical scans before downstream collation, apparatus, or commentary generation commences.
  - *Beware LLM Confabulation Cascades*: Downstream LLMs will actively invent false philological, phonological, or canonical theories to rationalize an uncorrected transcription error (e.g., inventing a Hebrew guttural theory for a misread initial letter). Never rely on downstream models to catch transcription errors.
- **Critical Edition Typesetting & Anti-Verbatim Standards**:
  - *No Generic Markdown/Pandoc Passthrough*: Continuous reading texts, critical apparatuses, and commentaries must be compiled via dedicated LaTeX generators rather than unvetted markdown-to-latex passthrough.
  - *Zero Verbatim in Apparatus*: Fenced code blocks (`\begin{verbatim}`) are strictly prohibited in the Critical Apparatus and Commentary. The apparatus must be typeset with hanging indents (`\hangindent`), bold lemmata, small-caps witness sigla (`\textsc{...}`), and native bidirectional Hebrew fonts (`\hb{...}`).
  - *Strict Ban on Math-Mode Greek*: Greek text must never be encoded using LaTeX math accents (`\dot{\alpha}\kappa\text{o}\dots`); all Greek must be native polytonic Unicode typeset in `Gentium Book Plus`.
  - *Book-Grade Synoptic Tables*: Parallel biblical texts (e.g. Septuagint vs. Jeremiah / Synoptic parallels) must be typeset in dual-column LaTeX `tabular` environments with `booktabs` rules, never as monospace terminal code blocks.
  - *Sanitized Reading Texts*: Continuous texts must be formatted in clean pericopes with bold inline verse numbers, free of chat preambles, page break banners, or stray notes.
  - *Strict Ban on \usepackage{hanging} (The Active Prime Invariant)*:
    Never use `\usepackage{hanging}` in critical edition monographs. The package makes the single quote `'` an active character for smart-quote testing, triggering an infinite recursive macro loop (`TeX capacity exceeded [input stack size=10000]`) whenever apparatus or commentary text contains primes (e.g. hexaplaric $\alpha', \theta'$), apostrophes, or Hebrew accents. Hanging indents must strictly be defined via native TeX primitives:
    ```latex
    \newenvironment{hangparas}[2]{%
      \par
      \everypar{\hangindent=#1\hangafter=#2}%
    }{%
      \par
    }
    ```
  - *Automated Sub-Document Sanitization & Preamble Shims*:
    Master monograph compilers must strip standalone `\documentclass`, `\usepackage`, `\begin{document}...\end{document}`, `\maketitle`, and `\begin{abstract}...\end{abstract}` wrappers from LLM-generated chapter files before inclusion. Because `abstract` is undefined in the standard LaTeX `book` class, preambles must provide universal shims for common manuscript sigla (`\msQ`, `\msB`, `\msA`, `\msS`, `\msMT`), font wrappers (`\textgk`, `\gk`, `\unc`, `\lat`), and book-class missing environments:
    ```latex
    \newcommand{\textgk}[1]{#1}
    \newcommand{\textgreek}[1]{#1}
    \newcommand{\gk}[1]{#1}
    \newcommand{\unc}[1]{\textsc{#1}}
    \newcommand{\lat}[1]{\textit{#1}}
    \providecommand{\textbar}{|}
    \newenvironment{abstract}{\begin{center}\bfseries\small Abstract\end{center}\begin{quote}\small}{\end{quote}}
    ```
  - *Dynamic Base-Witness Collation Invariance*:
    Collation and apparatus generators must dynamically assign the base witness ($S$ for Codex Sinaiticus, $Q$ for Codex Marchalianus, etc.) rather than hardcoding $Q$. The subject manuscript must anchor the collation unit lemma, while variants record agreements and divergences against external witnesses ($B, A, Q, S, MT$).


