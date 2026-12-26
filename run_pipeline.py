"""Master pipeline for decision-stability analysis of amino-acid-count extraction.

Runs the available local analysis end-to-end:
  1. verify_revision.py   -> recomputes agreement and paired comparisons
  2. ESM/analysis.py      -> full per-method metrics and figures (CA/AU)

Run from the repository root:

    python run_pipeline.py

Outputs:
  - Contrasts.csv            (paired comparisons, written by verify_revision.py)
  - ESM/interval.png, ESM/risk.png, ESM/matrix.png  (figures from analysis.py)
  - console summary
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
ESM = REPO / "ESM"


def run(cmd: list[str], cwd: Path) -> None:
    print(f"\n=== Running {' '.join(cmd)} (cwd={cwd}) ===")
    result = subprocess.run(cmd, cwd=cwd, text=True)
    if result.returncode != 0:
        print(f"ERROR: {' '.join(cmd)} exited with code {result.returncode}")
        sys.exit(result.returncode)


def main() -> None:
    print("Decision stability pipeline (amino acid count extraction)")
    print(f"Repository root: {REPO}")

    # 1. Recompute agreement and paired comparisons (repo root)
    run([sys.executable, "verify_revision.py"], REPO)

    # 2. Full per-method metrics and figures (ESM directory)
    if not (ESM / "analysis.py").exists():
        print(f"WARNING: {ESM / 'analysis.py'} not found; skipping ESM analysis.")
        return
    run([sys.executable, "analysis.py"], ESM)

    print("\n=== Pipeline complete ===")
    print("Outputs:")
    print(" - Contrasts.csv (paired comparisons)")
    print(" - ESM/interval.png, ESM/risk.png, ESM/matrix.png (figures)")


if __name__ == "__main__":
    main()
