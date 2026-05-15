"""BART-1 quality computation used inside the Lyapunov penalty.

The quality model is a deterministic function of (tier, query). In the
simulator it is a lookup into the pre-computed difficulty record; in a
real deployment it would be replaced by an on-device classifier whose
output the controller treats as a noisy estimate.
"""

from __future__ import annotations

from dataclasses import dataclass

from ipilot.types import Query, Tier


@dataclass(frozen=True, slots=True)
class QualityModel:
    """Per-tier quality lookup with a deficit-from-target penalty."""

    target_quality: float = 0.85

    def expected(self, tier: Tier, query: Query) -> float:
        """Return expected BART-1 score for serving ``query`` on ``tier``."""
        return query.expected_quality.get(tier, 0.0)

    def deficit(self, tier: Tier, query: Query) -> float:
        """Return max(0, target_quality - expected_quality(tier, query))."""
        return max(0.0, self.target_quality - self.expected(tier, query))
