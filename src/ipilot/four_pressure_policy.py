"""Lyapunov drift-plus-penalty controller with four virtual queues.

This is the Tier-2 (phone-side) controller. The Tier-1 (wrist-side) predictor
emits a binary imminent-dead-zone signal that this controller consumes via
the ``imminent_dead_zone`` argument to ``select_action``.

The action that minimizes drift-plus-penalty has a closed form:

    a* = argmin_a [V * cost(a) + sum_i Q_i * indicator_i(a)]

The argmin is computed via NumPy vectorization over the feasible action set.
"""

from __future__ import annotations

from dataclasses import dataclass

from ipilot.types import (
    MeshState,
    MigrationStrategy,
    Query,
    RoutingAction,
    Tier,
)


@dataclass(frozen=True, slots=True)
class ControllerConfig:
    """Tunable parameters for the four-pressure controller.

    Attributes
    ----------
    V : float
        Penalty weight in drift-plus-penalty. Larger V favors cost reduction
        over constraint satisfaction. The paper shows V = 100 is the knee on
        2-hour traces; theory recommends V ~ sqrt(T) for sublinear regret.
    epsilon : float
        Slack on the virtual-queue feasibility check.
    """

    V: float = 100.0
    epsilon: float = 0.01


class FourPressurePolicy:
    """Lyapunov drift-plus-penalty controller over four virtual queues.

    The four pressures are:

    1. SLO deficit. Increments when a query violates its latency budget.
    2. Cost overrun. Increments when cumulative spend exceeds budget rate.
    3. Quota deficit. Increments when a provider quota is at risk of saturation.
    4. Quality deficit. Increments when expected quality falls below target.

    Each pressure backs a virtual queue. The argmin step picks the action
    that minimizes ``V * cost(a) + sum_i Q_i * indicator_i(a)``.
    """

    def __init__(self, config: ControllerConfig | None = None) -> None:
        self.config = config or ControllerConfig()

    def select_action(
        self,
        query: Query,
        state: MeshState,
        imminent_dead_zone: bool = False,
    ) -> RoutingAction:
        """Choose the routing action that minimizes drift-plus-penalty.

        Parameters
        ----------
        query : Query
            The arriving query.
        state : MeshState
            Current mesh state including connectivity and virtual queues.
        imminent_dead_zone : bool, default False
            Set by the Tier-1 Watch predictor when a dead zone is imminent.
            When True, the controller pre-warms the MacBook tier.
        """
        # Enumerate feasible actions. Tier feasibility depends on
        # connectivity, battery, thermal, and memory ceilings.
        candidates: list[RoutingAction] = self._feasible_actions(query, state)

        if imminent_dead_zone:
            candidates = [a for a in candidates if a.tier != Tier.CLOUD]
            for a in candidates:
                if a.tier == Tier.MACBOOK:
                    candidates.append(
                        RoutingAction(tier=a.tier, strategy=a.strategy, pre_warm=True)
                    )

        # Evaluate drift-plus-penalty for each candidate; pick argmin.
        return self._argmin(candidates, query, state)

    def _feasible_actions(self, query: Query, state: MeshState) -> list[RoutingAction]:
        """Return the set of actions feasible in the current state."""
        raise NotImplementedError("Stub: enumerate tier x strategy and apply feasibility checks")

    def _argmin(
        self, candidates: list[RoutingAction], query: Query, state: MeshState
    ) -> RoutingAction:
        """Evaluate ``V * cost + sum Q_i * indicator_i`` and return the argmin."""
        raise NotImplementedError("Stub: vectorize cost + queue indicator computation")
