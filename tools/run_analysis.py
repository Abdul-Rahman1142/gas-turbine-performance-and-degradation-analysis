"""Thin CLI wrapper: adds src/ to the path and runs the analysis.

Usage (from the repo root):
    python tools/run_analysis.py [--regenerate] [--seed 7]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from turbine_analysis.run import main

if __name__ == "__main__":
    raise SystemExit(main())
