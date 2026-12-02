#!/usr/bin/env bash
# 2026-12-02 follow-ups: paid inkling-2-small (rejects none -> minimal); reruns of
# glm-5.4 (2 max_tokens-exhausted tasks) and ling-3.2-air (2 upstream 429s), cached answers replay.
# Reruns write to the scratchpad; they replace the record CSV only if coverage improves.
set -uo pipefail
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
PY=.venv/bin/python; B=data/benchmarks_v2_1.json; S=/tmp/claude-1000/-home-kmpenner-projects/8a15de61-ded4-4833-be41-8abd6abf52c9/scratchpad
$PY -u -m editio_bench.cli phase --config config_sweep_thinkingmachines__inkling-2-small_v2_1.yaml --benchmarks $B \
  --model thinkingmachines/inkling-2-small --reasoning minimal \
  --out results/v2_1_thinkingmachines__inkling-2-small_minimal_20261202.csv > results/v2_1_thinkingmachines__inkling-2-small_minimal_20261202.log 2>&1; echo "exit inkling: $?" &
$PY -u -m editio_bench.cli phase --config config_sweep_z-ai__glm-5.4_v2_1.yaml --benchmarks $B \
  --model z-ai/glm-5.4 --reasoning minimal --out $S/glm54_rerun.csv > $S/glm54_rerun.log 2>&1; echo "exit glm rerun: $?" &
$PY -u -m editio_bench.cli phase --config config_sweep_inclusionai__ling-3.2-air_v2_1.yaml --benchmarks $B \
  --model inclusionai/ling-3.2-air --reasoning none --out $S/ling_rerun.csv > $S/ling_rerun.log 2>&1; echo "exit ling rerun: $?" &
wait; echo "=== done ==="
