#!/usr/bin/env python3
"""
Annotation & TEI Encoding Benchmark Runner
SSHRC IDG: Generative AI in Digital Humanities Research Methodology

Evaluates LLM capability in:
1. Morphosyntactic (MSD) tagging & POS classification
2. Lexical lemmatization & root identification
3. Disambiguation of rare/irregular stems (e.g. Aphel vs Pael)
4. Schema-valid TEI P5 XML generation (<w lemma="..." msd="..."> & <teiHeader>)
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
        "annotation",
        "--phase",
        "encoding",
    ] + args

    print("=" * 70)
    print("Executing Annotation & TEI Encoding Benchmark Suite...")
    print(f"Working directory: {DSS_BENCH_DIR}")
    print(f"Command: {' '.join(cmd)}")
    print("=" * 70)

    res = subprocess.run(cmd, cwd=str(DSS_BENCH_DIR))
    sys.exit(res.returncode)

if __name__ == "__main__":
    main()

