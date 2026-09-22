import subprocess
import sys
import time

models = [
    "x-ai/grok-4.7",
    "xiaomi/mimo-v2.6-pro",
    "xiaomi/mimo-v2.6-flash",
    "xiaomi/mimo-v2.6-pro-ultraspeed",
]

python_bin = "/home/kmpenner/projects/IDG/editio-bench/.venv/bin/python3"

for m in models:
    print(f"\n{'='*70}\nSTARTING BENCHMARK FOR: {m}\n{'='*70}\n", flush=True)
    start_t = time.time()
    res = subprocess.run([python_bin, "-m", "editio_bench.cli", "phase", "--model", m], cwd="/home/kmpenner/projects/IDG/editio-bench")
    elapsed = time.time() - start_t
    print(f"\nCOMPLETED {m} in {elapsed:.1f}s with returncode {res.returncode}\n", flush=True)
