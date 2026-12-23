# Results

!!! note "Corrected 23 December 2026"
    These charts and data replace the September 2026 version. The changes are listed below.

## Correction, 23 December 2026

- **Aramaic answer key.** The key for the 4Q530 transcription gave the wrong lines of the column (6–9 instead of 1–4). It now matches the photographed fragment, and letters the edition marks as uncertain are optional. The median character error rate is now 82%. No model produced a usable transcription, before or after.
- **Latin answer key.** Errors found by checking the key against the manuscript image were corrected, and the Latin answers were re-judged.
- **Greek character error rate.** Look-alike letters from other alphabets now count as the Greek letters they imitate.
- **More models.** The results now cover 72 models in 83 configurations; the September version had 44 in 57.
- **Cost.** Charts now show the cost of the tested model's own answers. The September charts included judging. Six configurations with no recorded cost are left off the overall cost charts.
- **Claude Fable 5.1 and Aramaic.** Fable 5.1 returned no answer to the Aramaic transcription, so its Aramaic average skipped the hardest task. The paper no longer names it the Aramaic leader. It still leads overall on the twelve tasks it answered.

Details are in the [provenance register](resac2026/PROVENANCE.md), sections 5h and 5j. The September version is kept at [tag v1.0](https://github.com/kmpenner/dse-ai-benchmarks/tree/v1.0).

## Explore

Open the [interactive dashboard](resac2026/interactive_charts_dashboard.html) to explore by model, task and effort.

## leaderboard

![leaderboard](resac2026/clean_chart_leaderboard.png)

## heatmap

![heatmap](resac2026/clean_chart_heatmap.png)

## heatmap cost latency

![heatmap cost latency](resac2026/clean_chart_heatmap_cost_latency.png)

## pareto cost

![pareto cost](resac2026/clean_chart_pareto_cost.png)

## pareto latency

![pareto latency](resac2026/clean_chart_pareto_latency.png)

## pareto cost by task

![pareto cost by task](resac2026/clean_chart_pareto_cost_by_task.png)

## pareto latency by task

![pareto latency by task](resac2026/clean_chart_pareto_latency_by_task.png)

## Data

- [clean_suite_master.csv](resac2026/clean_suite_master.csv): judge scores, cost and latency for each configuration and task
- [clean_suite_visual_cer.csv](resac2026/clean_suite_visual_cer.csv): character error rate on the three image tasks
- [reasoning_sensitivity_matrix.csv](resac2026/reasoning_sensitivity_matrix.csv): score by reasoning effort (September 2026, not revised)
- [dss_benchmark_31models_13tasks.csv](resac2026/dss_benchmark_31models_13tasks.csv): the earlier 31-model panel
- Raw model answers: [`editio-bench/results/`](https://github.com/kmpenner/dse-ai-benchmarks/tree/gh-pages/editio-bench/results)
