# editio-bench v2.2

editio-bench v2.2 extends v2.1 to 36 tasks, adding Hebrew, Latin, Aramaic and Berlin papyrus (P.Berl.) material. The editorial score is the mean over the 33 non-probe tasks.

!!! note "Provisional"
    v2.2 scores are provisional until the ground-truth audit is finished. They cannot be compared with v2.1 scores, and they are separate from the RESAC 2026 paper.

*Last updated 23 December 2026.*

## Quality vs. unified loss

![v2.2 Pareto chart: quality vs. unified loss](resac2026/v2_2_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Cost is the tested model's answer cost only. The answer cost of subq/savant-1.5 was not recorded, so it is estimated from token counts. Runs that scored fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1 (minimal) | 71.5 | $0.026 | 153 s | 1.62 |
| meta/muse-ember-1.1 (low) | 71.9 | $0.049 | 286 s | 5.49 |
| meta/muse-ember-1.1 (high) | 73.8 | $0.113 | 761 s | 30.59 |
| google/gemini-helium (minimal) | 79.8 | $0.473 | 347 s | 41.49 |
| openai/gpt-6.2-sol (minimal) | 82.8 | $0.659 | 476 s | 65.11 |
| anthropic/claude-opus-5.6 (minimal) | 85.1 | $2.769 | 1056 s | 512.14 |

### What changed on 23 December

Scores on this page replace those published on 21 December.

- **Aramaic answer key corrected.** The key for the 4Q530 transcription gave the wrong lines of the column (6–9 instead of 1–4). It now matches the photographed fragment, and letters the edition marks as uncertain are optional.
- **Transcription rubric.** The Hebrew, Latin, Aramaic and papyrus transcriptions had been judged with a rubric written for the Greek page. They were re-judged with a general rubric in which character accuracy limits the whole score.
- **Missing judge scores.** 302 answers had been scored by only one judge, because calls to the other judge had failed. The missing scores were filled in.
- **Effort labels.** Labels now show the effort actually used. Gemini Helium, Gemini 4 Argon and GPT-6.2 Sol were labelled "none" but ran at "minimal".
- **New runs.** Among the additions are GPT-6.1 Terra (71.7) and GPT-6 Luna (60.3). GPT-6.1 Terra is also one of the judges.

### Two judge panels

The runs on this page were not all scored by the same judges. GPT-6.1 Terra was the first judge throughout. The other two judges changed in December 2026:

| | Second judge | Tiebreak judge |
|---|---|---|
| Earlier panel | Muse Spark 1.3 | Claude Sonnet 5.5 |
| Current panel | Muse Ember 1.1 | Gemini Helium |

Some runs were scored mostly by one panel, some by the other, and several by a mixture. On average GPT-6.1 Terra scored about 2 points above either second judge, so that change seems to matter little. The tiebreak judges differ more: compared with GPT-6.1 Terra, Claude Sonnet 5.5 averaged 4.3 points lower and Gemini Helium 4.2 points higher. These averages come from different answers, so they are only a rough guide.

Differences of about a point between runs scored by different panels should be treated as unresolved. Claude Opus 5.6 was scored mostly by the earlier panel, GPT-6.3 Astra and GPT-6.2 Sol mostly by the current one.

## Score by corpus

![v2.2 per-corpus heatmap](resac2026/v2_2_corpus_heatmap.png)

## Data

- [v2_2_pareto_quality_vs_loss_frontier.csv](resac2026/v2_2_pareto_quality_vs_loss_frontier.csv): the frontier shown above
