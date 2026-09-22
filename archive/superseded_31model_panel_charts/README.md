# Superseded: 31-model grok/minimax panel charts

Archived 2026-09-22. These charts (and `generate_benchmark_charts.py`, which
produced them) were built from `resac2026/dss_benchmark_31models_13tasks.csv`,
a frozen 31-model run scored by a grok-4.6 + minimax-m3 judge panel. The
current clean suite is scored by a different panel (minimax-m3 + gemini-3.8-flash,
deepseek-v4-flash tiebreak), so adding new models here would mix judges.

Current equivalents (built by `scripts/build_clean_suite_report.py`,
`scripts/build_per_task_pareto.py`, `generate_interactive_dashboard.py`):

| Archived | Current |
|---|---|
| chart_quality_vs_cost.png, chart_cost_vs_performance.png | resac2026/clean_chart_pareto_cost.png |
| chart_quality_vs_time.png, chart_time_vs_performance.png | resac2026/clean_chart_pareto_latency.png |
| chart_overall_leaderboard.png | resac2026/clean_chart_leaderboard.png |
| chart_heatmap_31models_13tasks.png, test_heatmap_with_cost_time.png | resac2026/clean_chart_heatmap*.png |
| interactive_3d_chart*.html, chart_3d_score_latency_cost.png | resac2026/interactive_charts_dashboard.html |

`chart_workflow_phases_comparison.png` and `chart_reasoning_sensitivity_pareto.png`
have no clean-suite equivalent yet. The source CSV stays in `resac2026/` because
root-level rescore scripts still read it.
