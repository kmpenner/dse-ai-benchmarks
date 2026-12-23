# editio-bench v2.1

editio-bench v2.1 sets 27 tasks on one page of Codex Marchalianus (Vat. gr. 2125, p. 175, Isa 1:16b–24a): 3 knowledge tasks, 10 reasoning tasks on the page image and witnesses, 12 TEI structure tasks and 2 memorization probes. The editorial score is the mean over the 25 non-probe tasks, judged by gpt-6.1-terra and muse-spark-1.3 (the -contributor slug in older runs), with claude-sonnet-5.5 as tiebreaker. Scores completed on 23 December use muse-ember-1.1 as the second judge and gemini-helium as tiebreaker.

!!! note "Provisional"
    v2.1 scores are provisional until the ground-truth audit is finished. These results are separate from the RESAC 2026 paper, which uses the v1 clean suite.

*Last updated 23 December 2026.*

## Quality vs. unified loss

![v2.1 Pareto chart: quality vs. unified loss](resac2026/v2_1_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Runs with no recorded or estimated answer cost have no defined L and are not plotted. Runs that answered fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1_free_minimal | 82.8 | $0.023 | 142 s | 0.69 |
| google/gemini-helium_none | 87.8 | $0.382 | 272 s | 14.39 |
| google/gemini-4-carbon_none | 88.5 | $0.563 | 714 s | 52.01 |
| google/gemini-4-argon_none | 88.9 | $0.548 | 768 s | 52.56 |
| google/gemini-4-neon_none | 89.4 | $1.503 | 797 s | 141.53 |
| anthropic/claude-opus-5.6_minimal | 90.6 | $2.120 | 761 s | 167.65 |

### Notes on cost and availability

- Cost is the tested model's answer cost only; judging is excluded.
- Some direct-API and free-route runs recorded no cost, so it is estimated from token counts. Cerebras runs use Cerebras list rates; the others use SubQ's rates, which is a rough estimate.
- On 21 December the answer key for the apparatus knowledge task was corrected (two readings added) and that task was re-judged in every run.
- On 23 December, 124 answers that had been scored by only one judge, because calls to the second judge had failed, were given their second score. Gemini Helium moved from 88.6 to 87.8, and Gemini 4 Carbon joined the frontier.
- Labels show the effort requested. Models that reject "none" ran at a higher setting: Gemini Helium at minimal, and Gemini 4 Argon, Carbon and Neon mostly at low.
- Models that can no longer be called (tinsel-alpha) stay on the chart but take no part in the frontier.

## Score by task

![v2.1 per-task heatmap](resac2026/v2_1_task_heatmap.png)

## Cost and latency by task

![v2.1 cost and latency heatmap](resac2026/v2_1_heatmap_cost_latency.png)

## Data

- [v2_1_pareto_quality_vs_loss_frontier.csv](resac2026/v2_1_pareto_quality_vs_loss_frontier.csv): the frontier shown above
