"""Offline-optimal clairvoyant baseline. Sees the entire trace and assigns
each query to the cost-minimal feasible tier. Serves as the lower bound on
achievable cost.
"""

from __future__ import annotations

from ipilot.types import MeshState, Query, RoutingAction
from policies.base import Policy


class OraclePolicy(Policy):
    name = "oracle"

    def __init__(self, precomputed_actions: dict[float, RoutingAction]) -> None:
        self._actions = precomputed_actions

    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        return self._actions[query.arrival_time]
