"""Query difficulty replay over MixInstruct, with a Beta(2, 5) synthetic fallback.

The JSONL file holds pre-computed expected BART-1 quality per inference tier
for each MixInstruct prompt. Computing this offline against Llama 3.2 3B,
Llama 3.3 70B, and Claude Sonnet is the bulk of the calibration cost; the
replay is O(1) per query in the simulator.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ipilot.types import Tier


@dataclass(frozen=True, slots=True)
class DifficultyRecord:
    """One row of the difficulty JSONL.

    Attributes
    ----------
    prompt_id : str
        Stable identifier from MixInstruct.
    expected_bart : dict[Tier, float]
        Pre-computed BART-1 score per tier.
    expected_tokens : int
        Mean generated tokens, used by the quota model.
    """

    prompt_id: str
    expected_bart: dict[Tier, float]
    expected_tokens: int


class QueryDifficultyClassifier:
    """Replay-based difficulty classifier.

    If ``jsonl_path`` is missing or absent, falls back to a Beta(2, 5)
    synthetic scorer calibrated to the MixInstruct empirical CDF. The
    fallback exists for sensitivity studies that want a parametric
    distribution rather than the empirical one.
    """

    def __init__(self, jsonl_path: Path | None = None, seed: int | None = None) -> None:
        self.jsonl_path = jsonl_path
        self._records: dict[str, DifficultyRecord] = {}
        self._rng = np.random.default_rng(seed)
        if jsonl_path is not None and jsonl_path.exists():
            self._load(jsonl_path)

    def _load(self, path: Path) -> None:
        with path.open() as fh:
            for line in fh:
                row = json.loads(line)
                self._records[row["prompt_id"]] = DifficultyRecord(
                    prompt_id=row["prompt_id"],
                    expected_bart={Tier[t]: v for t, v in row["expected_bart"].items()},
                    expected_tokens=row["expected_tokens"],
                )

    def lookup(self, prompt_id: str) -> DifficultyRecord:
        """Return the difficulty record for ``prompt_id`` or a synthetic fallback."""
        if prompt_id in self._records:
            return self._records[prompt_id]
        # Synthetic fallback: Beta(2, 5) scaled, with per-tier monotone ordering.
        base = float(self._rng.beta(2.0, 5.0))
        return DifficultyRecord(
            prompt_id=prompt_id,
            expected_bart={
                Tier.IPHONE:  max(0.0, base - 0.20),
                Tier.MACBOOK: base,
                Tier.CLOUD:   min(1.0, base + 0.05),
            },
            expected_tokens=int(self._rng.integers(50, 300)),
        )
