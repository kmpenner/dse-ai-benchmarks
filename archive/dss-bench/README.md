# dss-bench v0.3

Benchmark LLMs (via [OpenRouter](https://openrouter.ai)) on translation of
ancient manuscript texts — Qumran Hebrew, Qumran Aramaic, and (via language
profiles) Greek and Latin manuscript traditions — into any target language.

The unit of comparison is the **candidate = (model × prompt protocol)**, plus
optional **external baselines** (deterministic-tool output or published
translations). Candidates compete in a rubric evaluation and a pairwise ELO
tournament, validated against human raters.

## Evaluation layers

1. **Surface metrics** — chrF++ (primary), BLEU, optional BERTScore, length ratio.
2. **Sigla preservation** — deterministic count of `[ ]`, `⟦ ⟧`, `⟨ ⟩`, `◦` in
   source vs. hypothesis; catches lacuna-smoothing cheaply.
3. **Absolute rubric (LLM-as-judge)** — six dimensions (lexical accuracy,
   syntactic fidelity, sectarian/technical terminology, lacuna treatment,
   register, fluency) + hallucination flag with examples.
4. **Pairwise tournament → Bradley–Terry ELO** — anonymized A/B, both
   presentation orders (position bias measured, not assumed away), 95%
   bootstrap CIs resampled over passages.
5. **Human validation, multi-rater** — blind A/B voting page for any number
   of named raters; per-rater Cohen's κ vs the judge, inter-rater Fleiss' κ,
   and majority-vote-vs-judge agreement.
6. **Tokenization tax** — offline analysis of how badly standard tokenizers
   fragment the source languages (tokens/word "fertility" and the tax
   relative to the reference translation).

Infrastructure: SQLite response cache (reruns free; interrupted runs resume;
pairwise reuses exactly the rubric run's translations), real USD cost
accounting per candidate, retries with backoff, seeded reproducibility.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-v1-...
```

## Prepare

1. `config.yaml` — verify model slugs against https://openrouter.ai/models;
   choose which prompt protocols to run.
2. `prompts/protocols.yaml` — **the Prompt Library.** Ships with three
   protocols: `baseline` (control), `cot` (chain-of-thought with structured
   philological analysis; reasoning is stripped via an extraction marker),
   `negative` (negative constraints against normalization drift and
   hallucination at lacunae). Add and refine protocols here; language
   profiles for QH / QA / GRC / LAT also live in this file.
3. `data/passages.jsonl` — replace PLACEHOLDER `reference` fields with your
   scholarly translations. Two DEMO passages (Greek, Latin) show the
   multilingual schema; swap in real collations (e.g. Marchalianus readings)
   with their sigla.
4. Optional `baselines/*.jsonl` — external baseline translations, one
   `{"passage_id": ..., "translation": ...}` per line, registered in
   `config.yaml` under `external_baselines`.

## Workflow

```bash
# 0. Free, offline: measure the tokenization tax on your corpus
python -m dss_bench.cli tokentax --out tokentax.md

# 1. Translate + rubric-score every candidate (cached; safe to re-run)
python -m dss_bench.cli run --out results/run1.jsonl

# 2. Pairwise tournament (O(n²) in candidates — cap if needed)
python -m dss_bench.cli pairwise --results results/run1.jsonl \
    --out results/comps1.jsonl --judge google/gemini-2.5-pro \
    --max-pairs-per-passage 40

# 3. Report: ELO + rubric leaderboards, protocol-effects matrix,
#    per-genre breakdown, hallucination list
python -m dss_bench.cli report results/run1.jsonl \
    --comparisons results/comps1.jsonl --out report.md

# 4. Human validation (multi-rater): send review.html to each rater;
#    each enters their name and downloads votes_<name>.json
python -m dss_bench.cli review --comparisons results/comps1.jsonl \
    --results results/run1.jsonl --out review.html
python -m dss_bench.cli agreement votes_*.json
```

## Reading the report

- **Pairwise ELO**: overlapping CIs = ranking unresolved; add passages or
  comparisons. Position-bias line should sit near 50%.
- **Protocol effects**: the model × protocol judge-average matrix with each
  model's best protocol, plus protocol marginals. This table, iterated
  against observed failure modes, produces the validated Prompt Library.
- **By genre**: rule / pesher / hymn / halakhic / narrative columns —
  aggregate scores hide genre reordering.
- **Hallucinations**: per-candidate list with severity and examples — raw
  material for gap analysis.

## Validity notes

- With protocols as a variable, candidate count = models × protocols (+
  baselines); pairwise cost grows quadratically. Use
  `--max-pairs-per-passage` or trim `prompt_protocols` for exploratory runs.
- Judge from a different family than the candidates under scrutiny; run
  `pairwise` twice with two judges (cache makes this cheap) and compare.
- If inter-rater Fleiss' κ is low, refine the grading criteria before
  blaming the LLM judge.
- The two DEMO passages use standard printed texts as stand-ins, not real
  manuscript collations — replace before drawing conclusions about Greek or
  Latin.
