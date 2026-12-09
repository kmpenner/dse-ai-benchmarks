#!/usr/bin/env bash
# 2026-12-03: editio-bench v2.1 on meta/muse-ember-1.1:free (released 2026-12-03, vision input).
# Effort defaults to none; pass EFFORT=minimal if the endpoint says "Reasoning is mandatory".
set -uo pipefail
EFFORT="${EFFORT:-none}"
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
OUT=results/v2_1_meta__muse-ember-1.1_free_${EFFORT}_20261208
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_meta__muse-ember-1.1_free_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model meta/muse-ember-1.1:free --reasoning "$EFFORT" \
  --out "$OUT.csv" > "$OUT.log" 2>&1
echo "exit meta/muse-ember-1.1:free ($EFFORT): $?"
