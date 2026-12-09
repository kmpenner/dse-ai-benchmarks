---
title: "What editio-bench v2.1 measures, and how to read it"
date: 2026-12-08
status: DRAFT, not published (publish before the frontier post)
---

# What editio-bench v2.1 measures, and how to read it

editio-bench tests whether a multimodal AI model can do the work of a scholarly edition, one step at a time. v2.1 is the current suite. It runs 27 tasks on a single folio of the Codex Marchalianus (Vat. gr. 2125, p. 175, Isaiah 1:16b–24a), and the ground truth is a human edition of that page. This post explains what the suite tests, how answers are scored, and how to read the charts. It is the reference for the frontier post that follows.

*The scores in this post are provisional. The ground truth for this page is still being audited, and the figures may change once that review is done.*

## What the 27 tasks test

The tasks fall into three groups:

- **Parametric knowledge (3 tasks, `-k`).** The model gets no image or witness text. It has to recall what it knows: cataloguing the manuscript, the apparatus, and the reception history of the passage.
- **Applied reasoning (10 tasks, `-r`).** The model gets the image or the witness texts and must work from them: reading the layout, transcribing the Greek, reconciling readings, normalising, parsing, tagging named entities, collating witnesses, translating, and writing commentary on two verse ranges.
- **TEI structure (12 tasks, `-s`).** The model gets a TEI skeleton and the information to fill it. Each output is checked against the TEI schema (`tei_all.rng`) and against the required content.

Two memorisation probes (`memo-text`, `memo-translation`) test whether a model reproduces the edition from memory. They are reported but left out of the editorial score.

## Two headline scores

- **Editorial score:** the mean over the 25 tasks that are not memorisation probes. This is the number to compare.
- **Composite score:** the mean over all 27 tasks.

The suite also reports the three groups separately (`-k`, `-r`, `-s`), because a model can be strong on structure and weak on knowledge, and a single average hides that.

## How answers are scored

- **Judges.** Each answer is scored by two judges, GPT-6.1 Terra and Muse Spark 1.3. When they disagree by more than ten points, Claude Sonnet 5.5 is called as a tiebreaker and the median of the three is taken. In calibration on 79 scored answers, the tiebreaker was needed for 6% of them. Judges see deterministic checks where they exist (schema validity, character error rate on transcriptions), so the judgement is anchored to something that can be measured.
- **Deterministic checks.** TEI output is validated and compared with the expected structure. Transcriptions get a character error rate against both the scribe's first hand and the text as corrected in the manuscript.
- **Missing answers are not zeros.** A task that fails (provider error, empty output, a refusal that the scorer cannot read) is marked N/A and left out of the mean. Scoring it as zero would penalise a provider's outage as if it were the model's failure.
- **Coverage gate.** A run must score at least 25 of the 27 tasks (90%) to be charted. Runs below that are dropped, with a printed reason, rather than averaged over the survivors. A model that answered 5 tasks can otherwise look like a top scorer.

## Cost, latency and the unified loss

We report two costs: the answer cost (what the model charged for its answers) and the pipeline cost (answers plus judging). The unified loss uses the answer cost:

  L = ((1 − p) / p) × answer cost × latency

where p is the editorial score as a fraction and latency is the sum of the per-task answer times. Lower is better. The formula penalises a model for being wrong as well as for being slow and expensive: a cheap, fast model with a low score can still have a high loss. The frontier charts plot quality against this loss.

Two conventions matter when you read the charts:

- Free-tier models have a zero answer cost, so their loss would be zero by construction. The frontier chart leaves those runs out unless we have priced them from their stored token counts at the paid rate.
- Some providers reject the lowest reasoning setting ("reasoning is mandatory"). Those runs use the next setting up, minimal or low, and are labelled as such. They are not strictly comparable with runs at `none`.

## The frontier

A model is on the frontier when no other model has both a higher score and a lower loss. The frontier does not name the best model; it names the trade-offs. A model with the top score can have a loss far higher than a cheaper one.

## Why this is not comparable with post 279

The earlier post on the clean suite (blog post 279) measured 13 tasks, with different judges (MiniMax-M3 and Gemini 3.8 Flash, with DeepSeek-V4 Flash as tiebreaker) and no unified loss. Its numbers cannot be placed beside v2.1 numbers. Where the two appear together, they measure different things.

## Limits

- One folio, one manuscript. A high score here does not establish a model's general competence on Greek manuscripts.
- The judges are language models, and two of them belong to model families we also test. Neither judge visibly favours its own answers: muse-spark scored its own run 76.6 where terra gave 77.3. But muse-spark does score other Meta models more generously than terra does. Across 52 non-Meta runs it averages 0.7 points below terra; on the other three Meta models (muse-ember, muse-ember-1.1 and muse-wonder) it averages 2.3 to 3.7 points above. That inflates a Meta model's consensus score by roughly two points. We report it rather than correct for it. A check across judges also cannot catch a bias that all the judges share.
- Most runs are single runs. Latency in particular varies between runs and is reported as observed.
