# dss-bench (merged) — DSS / ancient-text LLM benchmarking

Case-study infrastructure for the **Penner SSHRC IDG**: *validating AI-driven
methods for scholarly editing of low-resource ancient languages* (Qumran
Hebrew/Aramaic, Septuagint Greek, Latin parabiblica), all via a single
[OpenRouter](https://openrouter.ai) key.

This is the **merge of two earlier prototypes** (`dss-bench` + `dss_benchmark`).
Where they overlapped, the stronger implementation was kept:

| Concern | Kept from | Why |
|---|---|---|
| OpenRouter client | `dss-bench` (`translate.py`) | retries + backoff, per-call USD cost, `usage.include` |
| Config | `dss-bench` (`config.yaml` + Prompt Library) | protocols as an experimental variable |
| Evaluation | `dss-bench` | chrF++/BLEU/sigla + 6-dim LLM judge + Bradley–Terry ELO w/ bootstrap CIs |
| Caching / cost | `dss-bench` (SQLite `cache.py`) | free reruns, resumable, cost accounting (portability bug fixed: no `unixepoch()`) |
| Tokenization tax | `dss-bench` (`tokentax.py`) | Phase-3 gap analysis, offline |
| Human validation | `dss-bench` (`human_review.py`) | multi-rater blind A/B, Cohen's/Fleiss' κ |
| **Four-phase task suite** | `dss_benchmark` (`data/benchmarks.json`, `phase_bench.py`) | transcription/collation/**translation**/annotation/encoding with per-task ground truth |
| **Single-slug runner** | `dss_benchmark` | benchmark any new model by its OpenRouter slug |
| **Real ground-truth content** | `dss_benchmark` | Book of Giants (Wise–Abegg–Cook), Greek Marchalianus gold answers |
| **Unit tests** | `dss_benchmark` | ported + expanded to cover the merged core |

## Two evaluation tracks, one engine

**A. Translation track** — `dss-bench run` / `pairwise` / `report` / `review`.
The unit of comparison is a **candidate = (model × prompt protocol)**; candidates
compete in rubric scoring and a pairwise ELO tournament validated against human
raters. Corpus: `data/passages.jsonl`. See "Workflow" below.

**B. Four-phase task track** — `dss-bench phase`.
Covers the workflow phases named in the proposal that aren't pure translation —
**transcription, collation, translation, annotation, encoding** — each task in
`data/benchmarks.json` carrying its own ground truth and rubric. A target model
answers; the scorer panel grades 0–100. Re-homed onto the same OpenRouter client
and SQLite cache as track A.

## Install
macOS/Linux:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-v1-...
```

Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:OPENROUTER_API_KEY="sk-or-v1-..."
```

## Dataset readiness / RA handoff
```bash
python -m dss_bench.cli readiness
python -m dss_bench.cli readiness --out readiness.md
```
This summarizes which translation references are still placeholders and which
phase-track benchmark tasks are runnable versus awaiting RA/ground-truth work.
Use it before production runs so placeholder references do not masquerade as
scholarly ground truth.

## Track B: benchmark a new model across every phase (single OpenRouter slug)
```bash
python -m dss_bench.cli phase --model openai/gpt-5.5            # whole suite
python -m dss_bench.cli phase --model x-ai/grok-5 --phase transcription --phase collation
python -m dss_bench.cli phase --dry-run                          # offline, lists tasks
python -m dss_bench.cli phase                                    # all candidate_models from config
```
Output: `results/phase_<slug>_<ts>.csv` + a score-by-(model × phase) summary.
Tasks whose ground truth still needs an RA (`NEEDS_ARAMAIC` / `NEEDS_GREEK` /
`NEEDS_GT`) are skipped until populated.
The CSV also preserves the model answer, scorer raw output, scorer errors, and
per-call costs so the Human-in-the-Loop validation trail remains auditable.

Phase coverage (`data/benchmarks.json`, rubric per phase):
transcription (Latin, Greek diplomatic; Aramaic HTR pending), collation (Greek,
Latin apparatus), translation/reading/lacuna (Book of Giants Aramaic), annotation
(Greek Jn 1:1, Theodotion Dan 3:53, TEI lemma/msd), encoding (Codex Marchalianus
TEI header).

## Track A: translation tournament
```bash
python -m dss_bench.cli tokentax --out tokentax.md            # 0. offline tax analysis
python -m dss_bench.cli run --out results/run1.jsonl          # 1. translate + rubric
python -m dss_bench.cli pairwise --results results/run1.jsonl --out results/comps1.jsonl \
    --judge google/gemini-2.5-pro --max-pairs-per-passage 40  # 2. ELO tournament
python -m dss_bench.cli report results/run1.jsonl --comparisons results/comps1.jsonl --out report.md
python -m dss_bench.cli review --comparisons results/comps1.jsonl --results results/run1.jsonl --out review.html
python -m dss_bench.cli agreement votes_*.json                # human κ
```

## Tests
```bash
python -m pytest tests/ -q
```

## Data provenance
English Book-of-Giants ground truth: Wise, Abegg & Cook, *The Dead Sea Scrolls:
A New Translation* (1996), pp. 246–250. Greek annotation/encoding gold answers:
the PI's `Benchmarks.ipynb` prototype. Aramaic consonantal transcriptions and any
`NEEDS_*` reference must be populated by the RA from a critical edition
(Stuckenbruck 1997; Puech DJD 31; Milik 1976) and the Leon Levy DSS Digital
Library before those tasks are scored. `passages.jsonl` QH/QA `reference` fields
marked PLACEHOLDER await the PI's preferred scholarly translations; the two DEMO
Greek/Latin passages are standard printed texts, not manuscript collations.
When a reference is marked as a placeholder, dss-bench suppresses reference-based
chrF++/BLEU/length-ratio metrics while retaining sigla-preservation metrics and
judge outputs.

**Verify model slugs** against OpenRouter's live list before a production run.
Avoid using the same model as both candidate and judge for production evidence;
the CLI warns when `judge_model` also appears in `candidate_models`.
