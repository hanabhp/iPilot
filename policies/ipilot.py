"""The full iPilot two-tier controller.

Tier 1 is the wrist-side predictor. Tier 2 is the four-pressure
drift-plus-penalty controller on the phone. This policy composes the two.
"""

from __future__ import annotations

from ipilot.four_pressure_policy import ControllerConfig, FourPressurePolicy
from ipilot.types import MeshState, Query, RoutingAction
from ipilot.watch_predictor import WatchPredictor
from policies.base import Policy


class IPilotPolicy(Policy):
    """Two-tier predictive controller. The headline policy of the paper."""

    name = "ipilot"

    def __init__(
        self,
        predictor: WatchPredictor,
        controller_config: ControllerConfig | None = None,
    ) -> None:
        self.predictor = predictor
        self.controller = FourPressurePolicy(controller_config)
        self._last_imminent = False  # cached from last predictor evaluation

    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        return self.controller.select_action(
            query, state, imminent_dead_zone=self._last_imminent
        )

    def update_prediction(self, fired: bool) -> None:
        """Called by the driver each second with the latest predictor decision."""
        self._last_imminent = fired
