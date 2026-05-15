"""iPilot: Predictive inference routing for LLM workloads across a personal Apple device mesh.

This package provides the simulator, the four-pressure controller, and the
calibrated device profiles backing the MobiHoc 2026 submission.
"""

from __future__ import annotations

__version__ = "0.1.0"
__author__ = "Anonymous Authors"

from ipilot.types import (
    ConnectivityState,
    DeviceID,
    MeshState,
    Query,
    QueryClass,
    RoutingAction,
    Tier,
)

__all__ = [
    "ConnectivityState",
    "DeviceID",
    "MeshState",
    "Query",
    "QueryClass",
    "RoutingAction",
    "Tier",
]
