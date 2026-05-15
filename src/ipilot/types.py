"""Shared types and dataclasses used across the iPilot simulator.

The design follows Apple's framework conventions: small, immutable value types
that compose into larger state objects, with explicit type hints on every
public surface.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class ConnectivityState(Enum):
    """Four-state connectivity model.

    The states are ordered by degradation: WIFI_CLOUD is the most capable,
    ISOLATED is the least. Transitions between states are governed by the
    ConnectivityCTMC generator matrix.
    """

    WIFI_CLOUD = auto()      # WiFi + reachable cloud (>=50 Mbps, <=50 ms RTT)
    CELLULAR = auto()        # Cellular only (2-50 Mbps, <=200 ms RTT)
    P2P_ONLY = auto()        # iPhone <-> MacBook reachable, no uplink
    ISOLATED = auto()        # No uplink, no P2P path


class Tier(Enum):
    """Inference tier in the device mesh."""

    IPHONE = auto()
    MACBOOK = auto()
    CLOUD = auto()


class QueryClass(Enum):
    """LLM workload class with associated SLO budget."""

    VOICE = auto()           # 200 ms SLO budget
    CHAT = auto()            # 1500 ms SLO budget
    BACKGROUND = auto()      # 5000 ms SLO budget


class DeviceID(Enum):
    """Identifier for a device in the personal mesh."""

    IPHONE = auto()
    MACBOOK = auto()
    WATCH = auto()


class MigrationStrategy(Enum):
    """Strategy for transferring inference state between tiers."""

    COLD_RESTART = auto()    # Re-prefill from scratch, no KV transfer
    PARTIAL_KV = auto()      # Transfer anchor layers (~30 percent of KV)
    FULL_KV = auto()         # Transfer complete KV cache


@dataclass(frozen=True, slots=True)
class Query:
    """A single LLM inference request.

    Attributes
    ----------
    arrival_time : float
        Seconds since the start of the trace.
    query_class : QueryClass
        Determines the SLO budget.
    kv_cache_mb : float
        Current KV cache size in megabytes. Zero for first query in a session.
    expected_quality : dict[Tier, float]
        Pre-computed BART-1 score per tier from the difficulty classifier.
    """

    arrival_time: float
    query_class: QueryClass
    kv_cache_mb: float = 0.0
    expected_quality: dict[Tier, float] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class RoutingAction:
    """Controller action: which tier and migration strategy to use."""

    tier: Tier
    strategy: MigrationStrategy
    pre_warm: bool = False


@dataclass(slots=True)
class MeshState:
    """Mutable mesh state observable by the controller.

    The four virtual queues correspond to the four pressures (SLO deficit,
    cost overrun, quota deficit, quality deficit). Battery and thermal are
    per-device.
    """

    connectivity: ConnectivityState
    battery: dict[DeviceID, float]                # 0.0 to 1.0
    thermal_headroom: dict[DeviceID, float]       # 0.0 to 1.0
    quota_remaining: dict[str, float]             # provider -> tokens remaining
    queue_slo: float = 0.0
    queue_cost: float = 0.0
    queue_quota: float = 0.0
    queue_quality: float = 0.0
