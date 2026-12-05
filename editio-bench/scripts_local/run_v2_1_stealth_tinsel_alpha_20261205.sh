#!/usr/bin/env bash
# 2026-12-05: editio-bench v2.1 on stealth/tinsel-alpha (free, vision-capable).
# Endpoint rejects reasoning.effort=none -> minimal (not strictly comparable with none rows).
set -uo pipefail
EFFORT="${EFFORT:-minimal}"
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
OUT=results/v2_1_stealth__tinsel-alpha_${EFFORT}_20261205
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_stealth__tinsel-alpha_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model stealth/tinsel-alpha --reasoning "$EFFORT" \
  --out "$OUT.csv" > "$OUT.log" 2>&1
echo "exit stealth/tinsel-alpha ($EFFORT): $?"
