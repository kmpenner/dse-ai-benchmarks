#!/usr/bin/env python3
"""
Translation & Lacuna Handling Benchmark Runner
SSHRC IDG: Generative AI in Digital Humanities Research Methodology

Evaluates LLM capability in:
1. Lexical and morphological translation accuracy
2. Lacuna discipline (preservation of [...] vs hallucination of certainty)
3. Reading comprehension of fragmentary ancient texts (Book of Giants)
4. Prompt protocol comparison (Baseline vs Chain-of-Thought vs Negative Constraints)
"""

import sys
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DSS_BENCH_DIR = ROOT_DIR / "dss-benchmark-merged"
PYTHON_EXEC = ROOT_DIR / ".venv" / "bin" / "python3"

if not PYTHON_EXEC.exists():
    PYTHON_EXEC = Path(sys.executable)

def main():
    args = sys.argv[1:]
    cmd = [
        str(PYTHON_EXEC),
        "-m",
        "dss_bench.cli",
        "phase",
        "--phase",
        "reading_comprehension",
        "--phase",
        "lacuna_handling",
        "--phase",
        "translation",
    ] + args

    print("=" * 70)
    print("Executing Translation & Lacuna Handling Benchmark Suite...")
    print(f"Working directory: {DSS_BENCH_DIR}")
    print(f"Command: {' '.join(cmd)}")
    print("=" * 70)

    res = subprocess.run(cmd, cwd=str(DSS_BENCH_DIR))
    sys.exit(res.returncode)

if __name__ == "__main__":
    main()

