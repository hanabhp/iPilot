"""Tests for the calibrated Apple Silicon device profiles."""

from __future__ import annotations

from ipilot.device_profile import (
    ModelSize,
    iphone_15_pro_profile,
    macbook_pro_m4_profile,
)
from ipilot.types import DeviceID


class TestDeviceProfiles:
    def test_iphone_profile_has_3b(self) -> None:
        p = iphone_15_pro_profile()
        assert p.device == DeviceID.IPHONE
        assert ModelSize.LLAMA_3B in p.latency
        assert ModelSize.LLAMA_3B in p.energy

    def test_macbook_profile_has_7b_and_70b(self) -> None:
        p = macbook_pro_m4_profile()
        assert p.device == DeviceID.MACBOOK
        assert ModelSize.LLAMA_7B in p.latency
        assert ModelSize.LLAMA_70B in p.latency

    def test_macbook_memory_exceeds_iphone(self) -> None:
        i = iphone_15_pro_profile()
        m = macbook_pro_m4_profile()
        assert m.memory_ceiling_gb > i.memory_ceiling_gb

    def test_70b_latency_exceeds_7b(self) -> None:
        m = macbook_pro_m4_profile()
        l_7 = m.latency[ModelSize.LLAMA_7B].per_token_ms
        l_70 = m.latency[ModelSize.LLAMA_70B].per_token_ms
        assert l_70 > l_7

    def test_thermal_throttle_threshold_92c(self) -> None:
        p = iphone_15_pro_profile()
        assert p.thermal.throttle_threshold_c == 92.0
