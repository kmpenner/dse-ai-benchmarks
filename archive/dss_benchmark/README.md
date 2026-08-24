# DSS LLM Benchmarking Pipeline

Case-study infrastructure for the Penner SSHRC IDG: *validating AI-driven methods
for scholarly editing of low-resource ancient languages*. This pipeline implements
**Phases 1–4 and 6** of the methodology — it sends Book of Giants (Aramaic Dead Sea
Scrolls) reading/translation/lacuna tasks to a slate of LLMs and has evaluator models
score each answer 0–100 against ground truth, producing the data for the Gap Analysis.

Per `benchmarking_protocols.md`, every model is called through a **single OpenRouter
endpoint** (OpenAI-compatible), so one StFX-funded key covers all providers.

## Layout
```
config/models.json      target + scorer models, prices, reproducibility defaults
data/benchmarks.json    Book of Giants ground-truth tasks + rubrics
data/rubric.md          HITL scoring rubric for the URAs
src/pipeline.py         async httpx + asyncio pipeline
tests/test_pipeline.py  offline unit tests (no API calls)
results/                per-run JSONL logs + results CSV (gitignored)
.env.example            copy to .env, add your OPENROUTER_API_KEY
```

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then paste your OpenRouter key
```

## Run
```bash
python -m src.pipeline --validate-only   # pre-flight schema check
python -m src.pipeline --dry-run         # offline mock, no API/cost
python -m src.pipeline                    # full live run
python -m pytest tests/ -q                # unit tests
```
Output: a results CSV (`Benchmark, Model, Score::<scorer1>, Score::<scorer2>, …`) and a
mean-score-by-model summary. Every request/response is logged to `results/run_*.jsonl`
for reproducibility (FAIR / StFX Scholar deposit).

## Benchmark a single new model (by OpenRouter slug)
When a new model is released, score it across the **whole four-phase workflow**
without touching `config/models.json` — just pass its OpenRouter slug:
```bash
python -m src.benchmark_model openai/gpt-5.5                 # full suite
python -m src.benchmark_model anthropic/claude-fable-5 --label "Fable 5"
python -m src.benchmark_model x-ai/grok-5 --phase transcription --phase collation
python -m src.benchmark_model some/new-model --dry-run        # offline, no cost
```
The slug is run as the **sole target**; the scorer panel already flagged in
`config/models.json` (`scorer: true`) grades it. Output is a per-task CSV
(`results/model_<slug>_<ts>.csv`) plus a **score-by-workflow-phase** summary.

## Workflow-phase coverage
The dataset (`data/benchmarks.json`, `DSS-ScholarlyEdition-Workflow-v0.2`) benchmarks
each phase named in the proposal, with a dedicated rubric per phase:

| Phase (task_type) | Rubric focus | Runnable now? |
|---|---|---|
| `transcription` | diplomatic fidelity, no silent normalization (Formal Stuckness), lacuna marking | 2 self-contained (Latin, Greek); 1 Aramaic `NEEDS_ARAMAIC` |
| `collation` | variant detection, alignment, apparatus discipline | 2 self-contained (Greek, Latin) |
| `translation` / `reading_comprehension` / `lacuna_handling` | lexical + morphological accuracy, uncertainty handling | 5 (Aramaic Book of Giants) |
| `annotation` | morphological parse, lemma, syntactic role, uncertainty | 3 established GT (Greek: Jn 1:1, Theodotion Dan 3:53, TEI lemma/msd); 1 Aramaic `NEEDS_ARAMAIC` |
| `encoding` | TEI P5 validity, metadata accuracy/completeness | 1 established GT (Codex Marchalianus teiHeader) |

`SELF_CONTAINED_GT` tasks carry all evidence in the prompt (deterministically
gradable, run immediately). `NEEDS_ARAMAIC` tasks await RA population from a
critical edition before scoring, exactly as the HITL protocol requires.

## Design notes
- **Reproducibility:** `temperature=0.0` and `seed` set in `config/models.json`.
- **Concurrency:** `asyncio.Semaphore` (size = `BENCH_CONCURRENCY`) throttles parallel calls.
- **Score parsing:** regex first tries a fenced markdown block (e.g. ` ```markdown\n85\n``` `),
  then falls back to the first bounded integer; out-of-range/missing → `None` → `N/A`.
- **Graceful failure:** timeouts, HTTP 429, 5xx, and safety **refusals**
  (`finish_reason == "refusal"`/`content_filter`) return `None` and are recorded as `N/A`
  — the DataFrame never raises `TypeError: 'NoneType' ...`.
- **Prompt caching:** scorer rubrics/system prompts are sent with `cache_control` for
  Claude-family models; if a provider rejects the passthrough, the call **self-corrects**
  (retries once without caching) rather than failing.
- **Cost tracking:** per-model `price_in/out_per_mtok` in `models.json`; token usage is
  captured per call in the JSONL log.

## IMPORTANT — model slugs
The slugs in `config/models.json` (`openai/gpt-5.5`, `anthropic/claude-fable-5`,
`google/gemini-3.1-pro`, `deepseek/deepseek-v4`, `qwen/qwen-3.6`) match the target slate in
`benchmarking_protocols.md`. **Verify them against OpenRouter's live model list**
(`GET /api/v1/models`) before a production run and update as slugs change. The live
validation in `results/live_validation.csv` used currently-available cheap models
(`gpt-4o-mini`, `mistral-small-3.2`, scored by `gemini-2.5-flash` and `claude-3-haiku`)
to prove the full path end-to-end.

## Data provenance
English ground-truth translations are from Wise, Abegg & Cook, *The Dead Sea Scrolls: A
New Translation* (HarperSanFrancisco, 1996), pp. 246–250. Transcription/HTR tasks flagged
`verification_status: NEEDS_ARAMAIC` must be populated by the RA from a critical edition
(Stuckenbruck 1997; Puech, DJD 31; Milik 1976) and the Leon Levy DSS Digital Library
before scoring. Bracketed `[ ... ]` material is editorial reconstruction, not preserved text.
