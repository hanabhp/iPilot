"""Tests for the shared types module."""

from __future__ import annotations

import pytest

from ipilot.types import (
    ConnectivityState,
    DeviceID,
    MeshState,
    MigrationStrategy,
    Query,
    QueryClass,
    RoutingAction,
    Tier,
)


class TestEnums:
    def test_connectivity_states_distinct(self) -> None:
        assert len({s for s in ConnectivityState}) == 4

    def test_tier_count(self) -> None:
        assert len({t for t in Tier}) == 3

    def test_query_class_count(self) -> None:
        assert len({q for q in QueryClass}) == 3


class TestQueryFrozen:
    def test_query_is_immutable(self) -> None:
        q = Query(arrival_time=0.0, query_class=QueryClass.VOICE)
        with pytest.raises(AttributeError):
            q.arrival_time = 1.0  # type: ignore[misc]

    def test_query_defaults(self) -> None:
        q = Query(arrival_time=0.0, query_class=QueryClass.VOICE)
        assert q.kv_cache_mb == 0.0
        assert q.expected_quality == {}


class TestRoutingAction:
    def test_default_no_prewarm(self) -> None:
        a = RoutingAction(tier=Tier.IPHONE, strategy=MigrationStrategy.COLD_RESTART)
        assert a.pre_warm is False

    def test_prewarm_explicit(self) -> None:
        a = RoutingAction(tier=Tier.MACBOOK, strategy=MigrationStrategy.PARTIAL_KV, pre_warm=True)
        assert a.pre_warm is True
