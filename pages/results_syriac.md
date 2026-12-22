# Classical Syriac Diagnostic Benchmark

Diagnostic evaluation of 14 LLMs (including the complete **editio-bench v2.1 Pareto frontier** as it stood on 15 December 2026) on Classical Syriac, built from [*The Acts of Mar Yukhannan*](https://kmpenner.github.io/Syriac/) (RELS Syriac course: Lessons 0–12, SEDRA-verified vocabulary, and curated Classical Syriac morphological traps).

Evaluated 2026-12-15 via OpenRouter: reasoning effort `minimal` for every model (all 14 endpoints accepted it), `temperature=0`, 6 concurrent calls per model. Every item records the effort used, OpenRouter's reported cost, token counts and latency. No API errors, no unparsed answers. Total answer cost $5.47.

## Benchmark Design

The auto-graded suite contains **290 standalone items** across 10 diagnostic skill dimensions (plus 3 unseen translation passages logged separately for rubric review):

- **239 Course Multiple-Choice items** harvested from Lessons 0–12 (story-recall items excluded; options deterministically shuffled A–D).
- **12 Classical Syriac Trap Diagnostics** targeting known LLM failure modes: `-ūtā` vs `-ūttā`, Paael *ʾallep* vs phantom `*yallep`, Peal `ܓܠܐ` (*glā*, reveal) vs Aphel `ܐܓܠܝ` (*ʾaglī*, exile), construct singular *melek* vs bound *malk-*, 3pl enclitic *qṭal ʾennōn* vs `*qṭalhūn`, imperative + 1csg (*pruqayn(y)* / III-Yodh *ʾassān(y)*), predicate adjective in absolute state, sibilant metathesis (*ʾeṣṭleb*), hollow passive Ettaphal (*ʾettqīm*), *qašīšē* vs *nāṭōrē*, and irregular imperatives (*zel*, *tā*, *hab*).
- **39 Open-Ended Production items** stratified across Lessons 0–12 (26 Syriac-to-English glosses and 13 English-to-Syriac script items), accepting attested Classical Syriac / Peshitta synonyms (e.g., `ܙܩܦ`/`ܨܠܒ` for crucify).

## Leaderboard (14 Models)

| Model | editio-bench tier on 15 Dec (cost) | Overall (290) | MC (251) | Classical Traps (12) | Production (39) | Answer cost | Median latency |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: | ---: |
| `openai/gpt-6.1-sol` | v1 Cost Frontier ($0.15) | 99.7% (289/290) | 99.6% (250/251) | 91.7% (11/12) | 100.0% (39/39) | $0.139 | 1.8 s |
| `openai/gpt-6-astra` | v1 Frontier ($0.60) | 99.3% (288/290) | 99.6% (250/251) | 91.7% (11/12) | 97.4% (38/39) | $0.651 | 1.2 s |
| `anthropic/claude-fable-5.1` | v1 Top Frontier ($1.72) | 99.3% (288/290) | 99.2% (249/251) | 100.0% (12/12) | 100.0% (39/39) | $0.771 | 0.8 s |
| `google/gemini-4-neon` | v2.1 Pareto ($1.50) | 99.3% (288/290) | 99.2% (249/251) | 100.0% (12/12) | 100.0% (39/39) | $1.167 | 3.9 s |
| `google/gemini-4-carbon` | v2.1 Pareto ($0.56) | 99.0% (287/290) | 99.2% (249/251) | 91.7% (11/12) | 97.4% (38/39) | $0.278 | 4.2 s |
| `google/gemini-3.1-pro-preview` | v1 Frontier ($0.69) | 99.0% (287/290) | 98.8% (248/251) | 91.7% (11/12) | 100.0% (39/39) | $0.762 | 3.5 s |
| `google/gemini-3.7-flash` | v1 Cost Frontier ($0.13) | 98.6% (286/290) | 98.8% (248/251) | 83.3% (10/12) | 97.4% (38/39) | $0.177 | 2.2 s |
| `google/gemini-4-argon` | v2.1 Pareto ($0.55) | 98.6% (286/290) | 98.8% (248/251) | 100.0% (12/12) | 97.4% (38/39) | $0.209 | 2.4 s |
| `openai/gpt-6.2-sol` | v2.1 Pareto ($0.53) | 97.9% (284/290) | 98.0% (246/251) | 83.3% (10/12) | 97.4% (38/39) | $0.097 | 0.8 s |
| `anthropic/claude-opus-4.8` | v1 Frontier ($0.61) | 97.9% (284/290) | 98.0% (246/251) | 83.3% (10/12) | 97.4% (38/39) | $0.330 | 0.8 s |
| `anthropic/claude-fable-5.2` | v2.1 Pareto ($3.85) | 97.9% (284/290) | 97.6% (245/251) | 100.0% (12/12) | 100.0% (39/39) | $0.831 | 2.0 s |
| `meta/muse-spark-1.3-contributor` | v2.1 Pareto ($0.02) | 95.9% (278/290) | 96.8% (243/251) | 91.7% (11/12) | 89.7% (35/39) | $0.018 | 3.1 s |
| `deepseek/deepseek-v4-flash` | v1 Cheap ($0.06) | 93.8% (272/290) | 95.2% (239/251) | 66.7% (8/12) | 84.6% (33/39) | $0.036 | 1.7 s |
| `meta/muse-ember-1.1:free` | v2.1 Pareto ($0.02) | 89.7% (260/290) | 91.2% (229/251) | 66.7% (8/12) | 79.5% (31/39) | $0.000 | 1.8 s |

Answer cost is what OpenRouter reported for the 293 calls (the 290 graded items plus the 3 translation passages). Median latency is per item, retries included. The tier column is the model's place in editio-bench on 15 December 2026, with its suite cost then ([current v2.1 frontier](results_v2_1.md)); it is not this benchmark's cost.

## Key Findings

1. **The top of the table is a near tie.** Ten of the 14 models score 97.9% or more, and several models moved by more than a point between two runs at the same settings on the same day. Differences of one to four items are not meaningful.
2. **The classical traps still separate the models.** Four models get all 12 traps right: `claude-fable-5.1`, `claude-fable-5.2`, `gemini-4-argon` and `gemini-4-neon`. The most-missed trap is `trap_02`, Aphel `ܐܓܠܝ` (*ʾaglī*, exile) taken as Peal `ܓܠܐ` (*glā*, reveal), missed by seven models. `trap_06` and `trap_03` (construct *melek* vs *malk-*) follow.
3. **The cheapest models fall behind most on traps and production.** `deepseek-v4-flash` and `muse-ember-1.1:free` each miss four of the 12 traps and score 80–85% on open-ended production. On multiple choice they score 91–95%.
4. **Cost and speed vary far more than score.** `muse-spark-1.3-contributor` scores 95.9% for $0.02, and `gpt-6.2-sol` scores 97.9% for $0.10 with a 0.8 s median. `gemini-4-neon` costs $1.17 for 99.3%.

## Skill Breakdown (v2.1 Pareto frontier of 15 December)

| Skill Dimension | `gemini-4-neon` | `gemini-4-carbon` | `gemini-4-argon` | `gpt-6.2-sol` | `claude-fable-5.2` | `muse-spark-1.3-contributor` | `muse-ember-1.1:free` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `classical_trap_diagnostics` | 100% | 92% | 100% | 83% | 100% | 92% | 67% |
| `derived_stems` | 98% | 100% | 98% | 98% | 98% | 100% | 93% |
| `noun_morphology` | 100% | 100% | 100% | 100% | 100% | 100% | 97% |
| `script_orthography` | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `syntax_production_e2s` | 100% | 92% | 92% | 100% | 100% | 100% | 62% |
| `syntax_translation` | 100% | 100% | 100% | 100% | 95% | 96% | 95% |
| `verbal_morphology_peal` | 98% | 100% | 98% | 95% | 100% | 93% | 78% |
| `verbal_suffixes` | 100% | 100% | 100% | 100% | 100% | 94% | 94% |
| `vocabulary_lexicon` | 100% | 100% | 100% | 96% | 100% | 86% | 89% |
| `weak_verbs` | 100% | 91% | 91% | 100% | 91% | 100% | 100% |

## Changes from the 2026-12-14 version of this page

The first version used runs that sent no reasoning setting, so each model ran at its provider's default, and recorded no effort, cost or timing. Up to four calls per model timed out after 90 s and were scored as wrong. Its multiple-choice grader also missed answers whose letter came in bold or on the last line after an explanation, which cost `claude-fable-5.1` about 11 items. This version reruns all 14 models at a fixed effort with those fixes. `gemini-4-carbon`'s 100% at default effort is now 99.0% (it misses `trap_02`).
