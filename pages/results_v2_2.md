# editio-bench v2.2

editio-bench v2.2 extends v2.1 to 36 tasks, adding Hebrew, Latin, Aramaic and Berlin papyrus (P.Berl.) material. The editorial score is the mean over the 33 non-probe tasks.

!!! note "Provisional"
    v2.2 scores are provisional until the ground-truth audit is finished. They cannot be compared with v2.1 scores, and they are separate from the RESAC 2026 paper.

*Last updated 25 December 2026.*

## Quality vs. unified loss

![v2.2 Pareto chart: quality vs. unified loss](resac2026/v2_2_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Cost is the tested model's answer cost only. The answer cost of subq/savant-1.5 was not recorded, so it is estimated from token counts. Runs that scored fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1 (minimal) | 71.7 | $0.026 | 153 s | 1.61 |
| meta/muse-ember-1.1 (low) | 72.3 | $0.049 | 286 s | 5.37 |
| meta/muse-ember-1.1 (high) | 73.8 | $0.113 | 761 s | 30.59 |
| google/gemini-helium (minimal) | 79.8 | $0.473 | 347 s | 41.41 |
| openai/gpt-6.2-sol (minimal) | 82.9 | $0.659 | 476 s | 64.83 |
| anthropic/claude-opus-5.6 (minimal) | 84.7 | $2.769 | 1056 s | 527.50 |

### What changed on 25 December

**Hebrew transcription scorer corrected.** The program that measures character accuracy on the Hebrew page counted Hebrew quoted in a model's closing notes, and code formatting marks, as part of its transcription. It now ignores both. Six answers were judged again; two others are affected but still score about zero. The frontier has the same six configurations, and no overall score moved by more than 0.3:

| Model (effort) | Before | Now |
|---|---:|---:|
| anthropic/claude-opus-5.6 (minimal) | 84.66 | 84.72 |
| openai/gpt-6.3-astra (minimal) | 82.91 | 82.90 |
| openai/gpt-6.2-sol (minimal) | 82.83 | 82.89 |
| openai/gpt-6.2-sol (low) | 80.55 | 80.52 |
| juice/juice-1 (none) | 65.65 | 65.89 |

The sixth re-judged answer belongs to a run that is left out of the charts because it covers fewer than 90% of the tasks.

### What changed on 23 December

These changes replaced the scores published on 21 December.

- **Aramaic answer key corrected.** The key for the 4Q530 transcription gave the wrong lines of the column (6–9 instead of 1–4). It now matches the photographed fragment, and letters the edition marks as uncertain are optional.
- **Transcription rubric.** The Hebrew, Latin, Aramaic and papyrus transcriptions had been judged with a rubric written for the Greek page. They were re-judged with a general rubric in which character accuracy limits the whole score.
- **Missing judge scores.** 302 answers had been scored by only one judge, because calls to the other judge had failed. The missing scores were filled in.
- **One judge panel.** 377 answers scored by an earlier panel were re-judged by the current one (see below).
- **Collation checker corrected.** The checker that counts collation units could not read Greek typed as LaTeX, which Muse models use, and it misread the witness sigla where readings are separated by a colon. It had reported 0 of 13 units for collations that were nearly complete. The 7 answers affected here were judged again. The largest change is Muse Glimmer 1.5, now 62.9.
- **Effort labels.** Labels now show the effort actually used. Gemini Helium, Gemini 4 Argon and GPT-6.2 Sol were labelled "none" but ran at "minimal".
- **New runs.** Among the additions are GPT-6.1 Terra (71.7) and GPT-6 Luna (60.3). GPT-6.1 Terra is also one of the judges.

### One judge panel

Until 23 December, some runs on this page had been scored mostly by an earlier panel (GPT-6.1 Terra and Muse Spark 1.3, with Claude Sonnet 5.5 as tiebreak). Those 377 answers have been re-judged, so every score here now comes from the current panel: GPT-6.1 Terra and Muse Ember 1.1, with Gemini Helium where the two differ by more than 10 points. The stored GPT-6.1 Terra scores were kept.

The frontier has the same six configurations. Claude Opus 5.6 moved from 85.1 to 84.7 and still leads. Claude Sonnet 5.6 rose from 80.1 to 81.9, from seventh to fourth. The change of tiebreak judge mattered most: on the 28 answers that went to both, Gemini Helium scored 14.5 points higher on average than Claude Sonnet 5.5.

All three judges are also tested models on this page. Differences of about a point should not be read as a ranking.

## Score by corpus

![v2.2 per-corpus heatmap](resac2026/v2_2_corpus_heatmap.png)

## Data

- [v2_2_pareto_quality_vs_loss_frontier.csv](resac2026/v2_2_pareto_quality_vs_loss_frontier.csv): the frontier shown above
