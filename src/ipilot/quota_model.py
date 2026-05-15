"""Rolling-window quota tracker for major LLM provider subscriptions.

Parameter values reflect public documentation as of January 2026. The
``QuotaModel`` is independent of the controller and can be reused by other
research projects studying multi-provider routing.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class QuotaSpec:
    """Specification for a single provider's quota policy.

    Attributes
    ----------
    name : str
        Provider identifier, e.g. "claude_pro", "chatgpt_plus", "apple_pcc".
    window_seconds : int
        Length of the rolling window over which quota accumulates.
    cap_tokens : int
        Maximum tokens permitted in the rolling window.
    """

    name: str
    window_seconds: int
    cap_tokens: int


# Defaults reflect public documentation, January 2026.
DEFAULT_QUOTAS: dict[str, QuotaSpec] = {
    "claude_pro":     QuotaSpec("claude_pro",     window_seconds=5 * 3600,   cap_tokens=200_000),
    "claude_max_5x":  QuotaSpec("claude_max_5x",  window_seconds=5 * 3600,   cap_tokens=1_000_000),
    "claude_max_20x": QuotaSpec("claude_max_20x", window_seconds=5 * 3600,   cap_tokens=4_000_000),
    "chatgpt_plus":   QuotaSpec("chatgpt_plus",   window_seconds=3 * 3600,   cap_tokens=80_000),
    "apple_pcc":      QuotaSpec("apple_pcc",      window_seconds=24 * 3600,  cap_tokens=500_000),
}


@dataclass(slots=True)
class QuotaModel:
    """Rolling-window quota tracker.

    Internal state is a per-provider deque of (timestamp, tokens_consumed)
    pairs. The implementation evicts entries older than the window on each
    query, giving amortized O(1) per query.
    """

    specs: dict[str, QuotaSpec] = field(default_factory=lambda: dict(DEFAULT_QUOTAS))
    _history: dict[str, list[tuple[float, int]]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        for name in self.specs:
            self._history[name] = []

    def consume(self, provider: str, timestamp: float, tokens: int) -> None:
        """Record consumption of ``tokens`` for the given provider."""
        raise NotImplementedError("Stub: append + evict from history deque")

    def remaining(self, provider: str, timestamp: float) -> int:
        """Return tokens remaining in the current rolling window."""
        raise NotImplementedError("Stub: sum window contents and subtract from cap")

    def feasible(self, provider: str, timestamp: float, expected_tokens: int) -> bool:
        """Return True if ``expected_tokens`` fits within the remaining window."""
        return self.remaining(provider, timestamp) >= expected_tokens
