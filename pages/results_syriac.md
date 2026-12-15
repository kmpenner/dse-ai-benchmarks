# Classical Syriac Diagnostic Benchmark

Diagnostic evaluation of 14 LLMs (including the complete **editio-bench v2.1 Pareto frontier**) on Classical Syriac, built from [*The Acts of Mar Yukhannan*](https://kmpenner.github.io/Syriac/) (RELS Syriac course: Lessons 0–12, SEDRA-verified vocabulary, and curated Classical Syriac morphological traps).

Evaluated 2026-12-14 via OpenRouter (`temperature=0`).

## Benchmark Design

The auto-graded suite contains **289 standalone items** across 10 diagnostic skill dimensions (plus 3 unseen translation passages logged separately for rubric review):

- **238 Course Multiple-Choice items** harvested from Lessons 0–12 (story-recall items excluded; options deterministically shuffled A–D).
- **12 Classical Syriac Trap Diagnostics** targeting known LLM failure modes: `-ūtā` vs `-ūttā`, Paael *ʾallep* vs phantom `*yallep`, Peal `ܓܠܐ` (*glā*, reveal) vs Aphel `ܐܓܠܝ` (*ʾaglī*, exile), construct singular *melek* vs bound *malk-*, 3pl enclitic *qṭal ʾennōn* vs `*qṭalhūn`, imperative + 1csg (*pruqayn(y)* / III-Yodh *ʾassān(y)*), predicate adjective in absolute state, sibilant metathesis (*ʾeṣṭleb*), hollow passive Ettaphal (*ʾettqīm*), *qašīšē* vs *nāṭōrē*, and irregular imperatives (*zel*, *tā*, *hab*).
- **39 Open-Ended Production items** stratified across Lessons 0–12 (26 Syriac-to-English glosses and 13 English-to-Syriac script items), accepting attested Classical Syriac / Peshitta synonyms (e.g., `ܙܩܦ`/`ܨܠܒ` for crucify).

## Leaderboard (14 Models)

| Model | Suite Tier (IDG Cost) | Overall (289) | MC (250) | Classical Traps (12) | Production (39) | API Errors |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: |
| **`google/gemini-4-carbon`** | v2.1 Pareto ($0.56) | **100.0% (289/289)** | 100.0% (250/250) | 100.0% (12/12) | 100.0% (39/39) | 0 |
| `openai/gpt-6.2-sol` | v2.1 Pareto ($0.53) | 99.3% (287/289) | 99.2% (248/250) | 91.7% (11/12) | 100.0% (39/39) | 1 |
| `google/gemini-4-neon` | v2.1 Pareto ($1.50) | 99.3% (287/289) | 99.2% (248/250) | 100.0% (12/12) | 100.0% (39/39) | 0 |
| `google/gemini-3.1-pro-preview` | v1 Frontier ($0.69) | 99.3% (287/289) | 99.2% (248/250) | 91.7% (11/12) | 100.0% (39/39) | 1 |
| `anthropic/claude-fable-5.2` | v2.1 Pareto ($3.85) | 99.0% (286/289) | 98.8% (247/250) | 91.7% (11/12) | 100.0% (39/39) | 1 |
| `openai/gpt-6.1-sol` | v1 Cost Frontier ($0.15) | 98.6% (285/289) | 98.8% (247/250) | 91.7% (11/12) | 97.4% (38/39) | 3 |
| `openai/gpt-6-astra` | v1 Frontier ($0.60) | 98.6% (285/289) | 98.4% (246/250) | 91.7% (11/12) | 100.0% (39/39) | 3 |
| `google/gemini-3.7-flash` | v1 Cost Frontier ($0.13) | 98.3% (284/289) | 98.0% (245/250) | 75.0% (9/12) | 100.0% (39/39) | 1 |
| `google/gemini-4-argon` | v2.1 Pareto ($0.55) | 97.9% (283/289) | 98.0% (245/250) | 83.3% (10/12) | 97.4% (38/39) | 3 |
| `meta/muse-spark-1.3-contributor` | v2.1 Pareto ($0.02) | 97.6% (282/289) | 98.0% (245/250) | 75.0% (9/12) | 94.9% (37/39) | 1 |
| `anthropic/claude-opus-4.8` | v1 Frontier ($0.61) | 97.2% (281/289) | 96.8% (242/250) | 75.0% (9/12) | 100.0% (39/39) | 4 |
| `anthropic/claude-fable-5.1` | v1 Top Frontier ($1.72) | 94.5% (273/289) | 94.0% (235/250) | 83.3% (10/12) | 97.4% (38/39) | 4 |
| `meta/muse-ember-1.1:free` | v2.1 Pareto ($0.02) | 93.8% (271/289) | 95.2% (238/250) | 66.7% (8/12) | 84.6% (33/39) | 0 |
| `deepseek/deepseek-v4-flash` | v1 Cheap ($0.06) | 87.5% (253/289) | 88.0% (220/250) | 66.7% (8/12) | 84.6% (33/39) | 2 |

## Key Findings

1. **First 100% score sits mid-frontier, not at top price:** `google/gemini-4-carbon` ($0.56 on IDG v2.1) achieved a flawless **289/289 (100.0%)** with zero API errors, outperforming both `google/gemini-4-neon` ($1.50, 99.3%) and `anthropic/claude-fable-5.2` ($3.85, 99.0%).
2. **Classical Syriac Traps separate tiers:** Only `google/gemini-4-carbon` and `google/gemini-4-neon` swept all **12/12** Classical Syriac traps. Earlier-generation models consistently fell for `trap_02` (confusing Aphel `ܐܓܠܝ` *exile* with Peal `ܓܠܐ` *reveal*), `trap_03` (construct *melek* vs *malk-*), and `trap_04` (attaching `-hūn` directly to verbs instead of enclitic *ʾennōn*).
3. **Major leap in v2.1 models:** `anthropic/claude-fable-5.2` jumped from 94.5% (5.1) to **99.0%**, and `openai/gpt-6.2-sol` rose from 98.6% (6.1-sol) to **99.3%**.
4. **Production vs. recognition:** Budget models (`deepseek/deepseek-v4-flash`, `meta/muse-spark-1.3-contributor`, `meta/muse-ember-1.1:free`) perform substantially better on multiple-choice recognition than on open-ended Syriac script production and advanced Module 3 syntax (verbal suffixes, weak verbs).

## Skill Breakdown (v2.1 Pareto Frontier)

| Skill Dimension | `gemini-4-carbon` | `gpt-6.2-sol` | `gemini-4-neon` | `claude-fable-5.2` | `gemini-4-argon` | `muse-spark-1.3-contributor` | `muse-ember-1.1:free` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `classical_trap_diagnostics` | 100% | 92% | 100% | 92% | 83% | 75% | 67% |
| `derived_stems` | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `noun_morphology` | 100% | 100% | 100% | 100% | 97% | 97% | 100% |
| `script_orthography` | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| `syntax_production_e2s` | 100% | 100% | 100% | 100% | 92% | 100% | 69% |
| `syntax_translation` | 100% | 100% | 100% | 100% | 97% | 100% | 95% |
| `verbal_morphology_peal` | 100% | 98% | 98% | 98% | 100% | 98% | 93% |
| `verbal_suffixes` | 100% | 100% | 100% | 100% | 100% | 100% | 94% |
| `vocabulary_lexicon` | 100% | 100% | 100% | 100% | 100% | 93% | 93% |
| `weak_verbs` | 100% | 100% | 91% | 91% | 100% | 100% | 100% |
