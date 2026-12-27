# editio-bench v2.1

editio-bench v2.1 sets 27 tasks on one page of Codex Marchalianus (Vat. gr. 2125, p. 175, Isa 1:16b–24a): 3 knowledge tasks, 10 reasoning tasks on the page image and witnesses, 12 TEI structure tasks and 2 memorization probes. The editorial score is the mean over the 25 non-probe tasks, judged by gpt-6.1-terra and muse-ember-1.1, with gemini-helium as tiebreaker when the two differ by more than 10 points.

!!! note "Provisional"
    v2.1 scores are provisional until the ground-truth audit is finished. These results are separate from the RESAC 2026 paper, which uses the v1 clean suite.

*Last updated 26 December 2026.*

## Quality vs. unified loss

![v2.1 Pareto chart: quality vs. unified loss](resac2026/v2_1_pareto_quality_vs_loss.svg)

The best trade-offs sit top-left. Unified loss is L = ((1 − pts)/pts) × answer cost × latency, so lower is better. Runs with no recorded or estimated answer cost have no defined L and are not plotted. Runs that answered fewer than 90% of the tasks are left out.

### The frontier

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| meta/muse-ember-1.1_free_minimal | 82.6 | $0.023 | 142 s | 0.70 |
| gemini-3.8-flash_none | 84.0 | $0.199 | 350 s | 13.27 |
| openai/gpt-6.2-sol_none | 88.2 | $0.532 | 201 s | 14.33 |
| google/gemini-4-carbon_none | 88.6 | $0.563 | 714 s | 51.91 |
| anthropic/claude-sonnet-5.6_minimal | 88.6 | $0.976 | 498 s | 62.60 |
| openai/gpt-6.2-astra_none | 89.0 | $2.486 | 267 s | 82.17 |
| google/gemini-4-neon_none | 89.4 | $1.503 | 797 s | 142.43 |
| anthropic/claude-opus-5.6_minimal | 90.2 | $2.120 | 761 s | 175.15 |

### New runs on 26 December

Two models released on 24 and 25 December were added to the charts. Neither joins the frontier, and no other score changed.

| Model (effort) | Editorial score | Answer cost | Latency | L |
|---|---:|---:|---:|---:|
| moonshotai/kimi-k3.2-flash (minimal) | 79.0 | $0.078 | 333 s | 6.91 |
| tencent/hy4.1-flash (none) | 77.3 | $0.011 | 531 s | 1.73 |

### What changed on 23 December

- **One judge panel.** 1,955 answers had been scored by an earlier panel (GPT-6.1 Terra and Muse Spark 1.3, with Claude Sonnet 5.5 as tiebreak). They were re-judged, so every score here now comes from the current panel. The stored GPT-6.1 Terra scores were kept.
- **Collation checker corrected.** The checker that counts collation units could not read Greek typed as LaTeX, which Muse models use, and it misread the witness sigla where readings are separated by a colon. It had reported 0 of 13 units for collations that were nearly complete. The 16 answers affected here were judged again by the whole panel.
- **Result.** Claude Opus 5.6 still leads (90.6 to 90.2), with GPT-6.3 Astra now close behind (90.0). GPT-6.2 Sol, GPT-6.2 Astra, Claude Sonnet 5.6 and Gemini 3.8 Flash joined the frontier; Gemini Helium and Gemini 4 Argon left it.

All three judges are also tested models on this page. Differences of about a point should not be read as a ranking.

### Notes on cost and availability

- Cost is the tested model's answer cost only; judging is excluded.
- Some direct-API and free-route runs recorded no cost, so it is estimated from token counts. Cerebras runs use Cerebras list rates; the others use SubQ's rates, which is a rough estimate.
- On 21 December the answer key for the apparatus knowledge task was corrected (two readings added) and that task was re-judged in every run.
- On 23 December, 124 answers that had been scored by only one judge, because calls to the second judge had failed, were given their second score.
- Labels show the effort requested. Models that reject "none" ran at a higher setting: Gemini Helium at minimal, and Gemini 4 Argon, Carbon and Neon mostly at low.
- Models that can no longer be called (tinsel-alpha) stay on the chart but take no part in the frontier.

## Score by task

![v2.1 per-task heatmap](resac2026/v2_1_task_heatmap.png)

## Cost and latency by task

![v2.1 cost and latency heatmap](resac2026/v2_1_heatmap_cost_latency.png)

## Data

- [v2_1_pareto_quality_vs_loss_frontier.csv](resac2026/v2_1_pareto_quality_vs_loss_frontier.csv): the frontier shown above
