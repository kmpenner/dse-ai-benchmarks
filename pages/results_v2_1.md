# editio-bench v2.1

editio-bench v2.1 sets 27 tasks on one page of Codex Marchalianus (Vat. gr. 2125, p. 175, Isa 1:16b–24a): 3 knowledge tasks, 10 reasoning tasks on the page image and witnesses, 12 TEI structure tasks and 2 memorization probes. The editorial score is the mean over the 25 non-probe tasks, judged by gpt-6.1-terra and muse-spark-1.3-contributor, with claude-sonnet-5.5 as tiebreaker.

!!! note "Provisional"
    v2.1 scores are provisional until the ground-truth audit is finished. These results are separate from the RESAC 2026 paper, which uses the v1 clean suite.

*Last updated 14 December 2026.*

## Quality vs. unified loss

![v2.1 Pareto chart: quality vs. unified loss](resac2026/v2_1_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Runs whose answers cost $0 have no defined L and are not plotted. Runs that answered fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1_free_minimal | 82.4 | $0.023 | 142 s | 0.70 |
| meta/muse-spark-1.3-contributor_low | 83.4 | $0.024 | 874 s | 4.20 |
| openai/gpt-6.2-sol_none | 87.2 | $0.532 | 201 s | 15.63 |
| google/gemini-4-carbon_none | 87.9 | $0.563 | 714 s | 55.11 |
| google/gemini-4-argon_none | 88.0 | $0.548 | 768 s | 57.19 |
| google/gemini-4-neon_none | 89.1 | $1.503 | 797 s | 146.34 |
| anthropic/claude-fable-5.2_none | 89.8 | $3.845 | 719 s | 313.29 |

### Newest run: DeepSeek V4.1 Flash 1214

`deepseek/deepseek-v4.1-flash-1214` (orange on the chart) scored **75.9** at effort none, with $0.032 in answer cost and 214 s latency. It answered all 27 tasks. It is not on the frontier: `meta/muse-ember-1.1:free` scores higher (82.4) at lower cost ($0.023) and lower latency (142 s). At effort minimal the model looped in its reasoning until it hit max_tokens on 5 of the 27 tasks, so that run is not reported.

## Score by task

![v2.1 per-task heatmap](resac2026/v2_1_task_heatmap.png)

## Cost and latency by task

![v2.1 cost and latency heatmap](resac2026/v2_1_heatmap_cost_latency.png)

## Data

- [v2_1_pareto_quality_vs_loss_frontier.csv](resac2026/v2_1_pareto_quality_vs_loss_frontier.csv): the frontier shown above
- Raw answers and judge scores: [`editio-bench/results/v2_1_*.csv`](https://github.com/kmpenner/dse-ai-benchmarks/tree/gh-pages/editio-bench/results)
