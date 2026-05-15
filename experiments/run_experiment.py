"""Driver for replaying a connectivity trace against one or more policies.

Usage
-----
    python experiments/run_experiment.py --scenario subway_morning \
        --seeds 5 \
        --policy ipilot reactive oracle ondevice cloudonly \
        --output results/
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenario", required=True, help="Scenario name from scenarios.yaml")
    p.add_argument("--seeds", type=int, default=5)
    p.add_argument("--policy", nargs="+", default=["ipilot"])
    p.add_argument("--output", type=Path, default=Path("results"))
    p.add_argument("--sweep", default=None, help="Parameter sweep, e.g. 'V=10,50,100'")
    p.add_argument("--ablation", default=None, help="Comma-separated ablation flags")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    scenarios_yaml = Path(__file__).parent / "scenarios.yaml"
    with scenarios_yaml.open() as fh:
        scenarios = yaml.safe_load(fh)

    if args.scenario not in scenarios:
        raise SystemExit(f"Unknown scenario '{args.scenario}'. Choices: {list(scenarios)}")

    cfg = scenarios[args.scenario]
    print(f"[iPilot] Running scenario={args.scenario}, policies={args.policy}, seeds={args.seeds}")
    print(f"[iPilot] Scenario config: {cfg}")
    print(f"[iPilot] Output: {args.output.resolve()}")

    # Stub: a full implementation iterates seeds x policies and emits per-query CSV rows.
    raise SystemExit("Stub: see docs/architecture.md for the driver implementation")


if __name__ == "__main__":
    main()
