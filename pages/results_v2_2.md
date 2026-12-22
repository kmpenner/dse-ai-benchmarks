# editio-bench v2.2

editio-bench v2.2 extends v2.1 to 36 tasks, adding Hebrew, Latin, Aramaic and Berlin papyrus (P.Berl.) material. The editorial score is the mean over the 33 non-probe tasks.

!!! note "Provisional"
    v2.2 scores are provisional until the ground-truth audit is finished. They cannot be compared with v2.1 scores, and they are separate from the RESAC 2026 paper.

*Last updated 21 December 2026.*

## Quality vs. unified loss

![v2.2 Pareto chart: quality vs. unified loss](resac2026/v2_2_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Cost is the tested model's answer cost only. Runs with no recorded answer cost (subq/savant-1.5) have no defined L and are not plotted. Runs that scored fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1 (minimal) | 67.2 | $0.026 | 153 s | 1.99 |
| google/gemini-helium (none) | 78.2 | $0.473 | 347 s | 45.84 |
| openai/gpt-6.2-sol (none) | 80.9 | $0.659 | 476 s | 74.17 |
| anthropic/claude-opus-5.6 (minimal) | 81.9 | $2.769 | 1056 s | 647.86 |

## Score by corpus

![v2.2 per-corpus heatmap](resac2026/v2_2_corpus_heatmap.png)

## Data

- [v2_2_pareto_quality_vs_loss_frontier.csv](resac2026/v2_2_pareto_quality_vs_loss_frontier.csv): the frontier shown above
