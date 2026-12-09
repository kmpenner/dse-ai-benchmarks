---
title: "A free vision model joins the editio-bench frontier"
date: 2026-12-08
status: DRAFT, not published
---

# A free vision model joins the editio-bench frontier

Meta's `muse-ember-1.1` (free tier on OpenRouter, released 8 December 2026) now sits on the quality-versus-cost frontier of editio-bench v2.1. It is not the highest-scoring model we have measured. It is the cheapest point that is still competitive, and that is what the frontier measures.

*The scores in this post are provisional. The ground truth for this page is still being audited, and the figures may change once that review is done. For how the benchmark works and how to read the chart, see [What editio-bench v2.1 measures, and how to read it](https://kmpenner.hcommons.org/2026/12/09/what-editio-bench-v2-1-measures-and-how-to-read-it/).*

## What was measured

editio-bench v2.1 gives each model 27 tasks on a single folio of Codex Marchalianus (Vat. gr. 2125, p. 175, Isaiah 1:16b–24a). The tasks cover layout, transcription, reconciliation, normalisation, parsing, named-entity recognition, collation, translation, commentary, catalogue and TEI structure. Each answer is scored by a judge panel (GPT-6.1 Terra and Muse Spark 1.3, with Claude Sonnet 5.5 as tiebreaker) against ground truth.

- **Editorial score (25 tasks, memorisation probes excluded):** 81.98
- **Answer cost:** $0.023 for the full run, at the paid rate of $0.07 per million input tokens and $0.35 per million output tokens (uncached)
- **Latency:** 142 s, summed over the 27 answers

## Where it sits

We score each model on a unified loss, L = ((1 − p)/p) × answer cost × latency, where p is the score as a fraction. Lower is better. On that measure `muse-ember-1.1` has L = 0.725. The previous lowest-loss frontier point, `muse-ember` (the original release), was at 2.44 with a score of 78.30. The 1.1 release scores higher and costs less per unit of quality, so it replaces the older model on the frontier.

The frontier's top scorer is still `claude-fable-5.2` (88.82), at a loss of 347.9. The frontier is a statement about trade-offs. A model on it is not better at everything.

## What to keep in mind

- **Reasoning effort was minimal.** The endpoint rejects the `none` setting. Three frontier runs used `none`; `muse-spark` and `gemini-4-neon` ran at `low`. The scores are not strictly comparable.
- **The latency is from a single run.** 142 s is fast for 27 image tasks, and we have not repeated it, so treat it as provisional.
- **The apparatus score changed.** The model wrote verse labels as `16` where the prompt gives `1:16`. The structure scorer then matched no verses, and the apparatus task scored 34 although its Greek was correct. We now restore the chapter for verse numbers placed directly in the body, as the scorer already did inside a chapter division. The fix changed six task scores in five runs, all upward, and moved this model's editorial mean from 79.38 to 81.98.
- **A Meta judge scored a Meta model.** Muse Spark, one of the two judges, gave this run 4.4 points more than terra did, relative to its usual gap on non-Meta models. That likely adds about two points to the consensus score. Without it the model would score about 80. That is still above the original muse-ember (78.30), at a loss of about 0.84, so it would remain on the frontier.
- **One folio, one run.** The benchmark measures one page of one manuscript. We have not yet tested it on other folios or other witnesses.

IMAGE_PLACEHOLDER

