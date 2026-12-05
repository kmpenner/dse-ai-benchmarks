#!/usr/bin/env bash
# 2026-12-05: editio-bench v2.1 on subq/savant-1.4 via SubQ API.
# Savant is vision-capable but NOT on OpenRouter; answers route through
# https://api.subq.ai/v1 using SUBQ_API_KEY (from ~/.hermes/.env).
# Judges stay on OpenRouter (OPENROUTER_API_KEY from ../.env).
# Pin subq-savant-1.4 (not -latest, which can move).
set -uo pipefail
REASONING="${REASONING:-none}"
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)      # OPENROUTER_API_KEY (judges)
[ -f ~/.hermes/.env ] && set -a && . ~/.hermes/.env && set +a   # SUBQ_API_KEY (answers)
OUT=results/v2_1_subq__savant-1_4_${REASONING}_20261205
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_subq__savant-1_4_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model subq/savant-1.4 --reasoning "$REASONING" \
  --out "$OUT.csv" > "$OUT.log" 2>&1
echo "exit subq/savant-1.4 ($REASONING): $?"
