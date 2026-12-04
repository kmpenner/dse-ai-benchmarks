#!/usr/bin/env bash
# 2026-12-03: editio-bench v2.1 on minimax/minimax-m4 (released 2026-12-03, vision input).
# Effort defaults to none; pass EFFORT=minimal if the endpoint says "Reasoning is mandatory".
set -uo pipefail
EFFORT="${EFFORT:-none}"
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
OUT=results/v2_1_minimax__minimax-m4_${EFFORT}_20261203
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_minimax__minimax-m4_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model minimax/minimax-m4 --reasoning "$EFFORT" \
  --out "$OUT.csv" > "$OUT.log" 2>&1
echo "exit minimax/minimax-m4 ($EFFORT): $?"
