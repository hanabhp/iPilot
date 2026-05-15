"""Per-token cost tables for major LLM APIs.

Numbers reflect public pricing as of January 2026. Update the dictionaries
below when prices change; the controller's cost pressure responds
automatically.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

# USD per 1M input + output tokens (averaged 80/20).
PER_MILLION_USD: Final[dict[str, float]] = {
    "gpt_4o":         5.00,
    "claude_haiku":   0.80,
    "claude_sonnet":  3.00,
    "claude_opus":   15.00,
    "gemini_flash":   0.30,
    "gemini_pro":     7.00,
    # Mesh-local tiers are free at the margin.
    "iphone_3b":      0.00,
    "macbook_7b":     0.00,
    "macbook_70b":    0.00,
}


@dataclass(frozen=True, slots=True)
class CostModel:
    """Per-token cost lookup."""

    table: dict[str, float]

    @classmethod
    def default(cls) -> CostModel:
        return cls(table=dict(PER_MILLION_USD))

    def per_token(self, endpoint: str) -> float:
        """Return USD per token for the given endpoint."""
        return self.table[endpoint] / 1_000_000.0

    def query_cost(self, endpoint: str, total_tokens: int) -> float:
        """Return the dollar cost of serving a query at the given endpoint."""
        return self.per_token(endpoint) * float(total_tokens)
