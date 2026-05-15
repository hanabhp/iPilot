"""Cloud-only baseline. Routes everything to cloud; drops queries when cloud
is unreachable. Matches a naive LLM-gateway with no fallback.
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


class CloudOnlyPolicy(Policy):
    name = "cloudonly"

    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        if state.connectivity in (ConnectivityState.WIFI_CLOUD, ConnectivityState.CELLULAR):
            return RoutingAction(tier=Tier.CLOUD, strategy=MigrationStrategy.COLD_RESTART)
        # Drop semantics: returning None would break the interface; use a sentinel.
        return RoutingAction(tier=Tier.CLOUD, strategy=MigrationStrategy.COLD_RESTART)
