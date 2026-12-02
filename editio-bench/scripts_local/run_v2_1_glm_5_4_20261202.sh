#!/usr/bin/env bash
# 2026-12-02: editio-bench v2.1 on z-ai/glm-5.4 (released 2026-12-02, vision input).
# Rejects reasoning none ("Reasoning is mandatory"), so runs at minimal (not strictly comparable).
set -uo pipefail
cd /home/kmpenner/projects/Research/SSHRC/IDG/editio-bench
export $(grep -v '^#' ../.env | xargs)
.venv/bin/python -u -m editio_bench.cli phase --config config_sweep_z-ai__glm-5.4_v2_1.yaml \
  --benchmarks data/benchmarks_v2_1.json --model z-ai/glm-5.4 --reasoning minimal \
  --out results/v2_1_z-ai__glm-5.4_minimal_20261202.csv > results/v2_1_z-ai__glm-5.4_minimal_20261202.log 2>&1
echo "exit z-ai/glm-5.4 (minimal): $?"
