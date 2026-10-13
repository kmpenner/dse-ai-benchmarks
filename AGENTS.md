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
- **Collation & Critical Apparatus**: Route to **Gemini 3.8 Flash** for high-efficiency batch runs (98.5 score, 5.3s, \$0.004) or **GPT-6 Astra** for 100.0 recall.
- **Linguistics & Translation**: Route to **Gemini 3.8 Flash** or **GPT-6 Luna**.
- **Fast TEI XML Scaffolding & NER**: Route basic TEI document templates (`catalogue-s`, `layout-s`, `transcribe-s`, `ner-s`, `apparatus-s`, `translate-s`) and NER tagging to **Gemma 4 31B (none)** (100% schema validity in 1.6–4.3s at $\sim$\$0.001/call).
- **Complex Multi-Witness TEI XML**: Route complex schema alignment (`normalize-s`, `reconcile-s`, `collate-s`, `commentary-s`) to **Gemini 3.8 Flash** to avoid schema truncation.

