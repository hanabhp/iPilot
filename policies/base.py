"""Policy interface.

A policy implements one method: ``select_action(query, state) -> RoutingAction``.
That is the only contract required to integrate with the simulator driver.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ipilot.types import MeshState, Query, RoutingAction


class Policy(ABC):
    """Abstract base class for routing policies.

    Concrete policies live in ``policies/`` and must register themselves in
    ``experiments/policies.yaml`` for the driver to discover them.
    """

    name: str

    @abstractmethod
    def select_action(self, query: Query, state: MeshState) -> RoutingAction:
        """Choose a routing action for the given query and mesh state."""
        ...
