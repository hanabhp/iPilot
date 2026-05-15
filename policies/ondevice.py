"""iPhone-only baseline. Privacy-maximal setting; accepts worst-case quality."""

from __future__ import annotations

from ipilot.types import MigrationStrategy, MeshState, Query, RoutingAction, Tier
from policies.base import Policy


class OnDevicePolicy(Policy):
    name = "ondevice"

    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        return RoutingAction(tier=Tier.IPHONE, strategy=MigrationStrategy.COLD_RESTART)
