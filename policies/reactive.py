"""Reactive baseline. Routes to cloud when reachable, falls back to iPhone
on 429 or timeout. Matches the Apple Intelligence and cloud-assistant status
quo for non-mesh-aware stacks.
"""

from __future__ import annotations

from ipilot.types import (
    ConnectivityState,
    MigrationStrategy,
    MeshState,
    Query,
    RoutingAction,
    Tier,
)
from policies.base import Policy


class ReactivePolicy(Policy):
    name = "reactive"

    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        if state.connectivity in (ConnectivityState.WIFI_CLOUD, ConnectivityState.CELLULAR):
            return RoutingAction(tier=Tier.CLOUD, strategy=MigrationStrategy.COLD_RESTART)
        return RoutingAction(tier=Tier.IPHONE, strategy=MigrationStrategy.COLD_RESTART)
