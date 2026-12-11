#!/usr/bin/env bash
# 2026-12-11: editio-bench v2.1 on openai/gpt-6.3-astra (released 2026-12-11, vision input).
# Endpoint rejects reasoning none ("Reasoning is mandatory"), so effort defaults to minimal.
set -uo pipefail
EFFORT="${EFFORT:-minimal}"
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
OUT=results/v2_1_openai__gpt-6.3-astra_${EFFORT}_20261211
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_openai__gpt-6.3-astra_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model openai/gpt-6.3-astra --reasoning "$EFFORT" \
  --out "$OUT.csv" > "$OUT.log" 2>&1
echo "exit openai/gpt-6.3-astra ($EFFORT): $?"
