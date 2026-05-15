"""Generate per-figure PDFs and structured CSV tables from results/.

Usage
-----
    python experiments/analyze_results.py --figure voice_slo
    python experiments/analyze_results.py --table ablation
    python experiments/analyze_results.py --plot all
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=Path("results"))
    p.add_argument("--figure", choices=["voice_slo", "writing_quality", "quota_recovery", "v_sensitivity"])
    p.add_argument("--table", choices=["ablation", "overhead"])
    p.add_argument("--plot", choices=["all"])
    return p.parse_args()


def main() -> None:
    args = parse_args()
    print(f"[iPilot] Analyzing results from {args.input.resolve()}")
    raise SystemExit("Stub: see docs/architecture.md for the analyzer implementation")


if __name__ == "__main__":
    main()
