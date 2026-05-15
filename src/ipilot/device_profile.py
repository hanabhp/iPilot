"""Apple Silicon inference latency and energy curves.

Numbers derive from MLX-published benchmarks plus a simple thermal-throttle
model based on A-series throttling curves. Sustained throughput drops once
junction temperature crosses 92 degrees Celsius.

Calibration source for every profile is documented in docs/calibration.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from ipilot.types import DeviceID


class ModelSize(Enum):
    """Llama model sizes used in the device mesh."""

    LLAMA_3B = auto()
    LLAMA_7B = auto()
    LLAMA_70B = auto()


@dataclass(frozen=True, slots=True)
class LatencyCurve:
    """Latency curve for one (device, model) pair.

    The curve is parametrized by ``ttft_ms`` (time-to-first-token at warm
    start) and ``per_token_ms`` (steady-state generation latency).
    """

    ttft_ms: float
    per_token_ms: float
    cold_start_overhead_ms: float = 0.0


@dataclass(frozen=True, slots=True)
class EnergyCurve:
    """Energy curve in millijoules per token."""

    mj_per_token: float
    idle_mw: float = 0.0


@dataclass(frozen=True, slots=True)
class ThermalModel:
    """Linear thermal model: each token raises junction temperature by ``delta_t_per_token``,
    cooling at rate ``cooling_rate`` per second. Throttle engages at ``throttle_threshold_c``.
    """

    delta_t_per_token: float
    cooling_rate_c_per_s: float
    throttle_threshold_c: float = 92.0
    throttled_per_token_ms_multiplier: float = 1.5


@dataclass(frozen=True, slots=True)
class DeviceProfile:
    """Per-device hardware profile.

    Attributes
    ----------
    device : DeviceID
        Identifier for the device.
    latency : dict[ModelSize, LatencyCurve]
        Latency curves for each model size the device can serve.
    energy : dict[ModelSize, EnergyCurve]
        Energy curves indexed by model size.
    thermal : ThermalModel
        Thermal-throttle model parameters.
    memory_ceiling_gb : float
        Maximum addressable model memory in gigabytes.
    """

    device: DeviceID
    latency: dict[ModelSize, LatencyCurve]
    energy: dict[ModelSize, EnergyCurve]
    thermal: ThermalModel
    memory_ceiling_gb: float


def iphone_15_pro_profile() -> DeviceProfile:
    """iPhone 15 Pro (A17 Pro) profile, calibrated against MLX benchmarks."""
    return DeviceProfile(
        device=DeviceID.IPHONE,
        latency={
            ModelSize.LLAMA_3B: LatencyCurve(ttft_ms=180.0, per_token_ms=12.0, cold_start_overhead_ms=200.0),
        },
        energy={
            ModelSize.LLAMA_3B: EnergyCurve(mj_per_token=42.0, idle_mw=85.0),
        },
        thermal=ThermalModel(delta_t_per_token=0.005, cooling_rate_c_per_s=0.3),
        memory_ceiling_gb=6.5,
    )


def macbook_pro_m4_profile() -> DeviceProfile:
    """MacBook Pro M4 profile, calibrated against MLX benchmarks."""
    return DeviceProfile(
        device=DeviceID.MACBOOK,
        latency={
            ModelSize.LLAMA_7B:  LatencyCurve(ttft_ms=140.0, per_token_ms=9.0,  cold_start_overhead_ms=80.0),
            ModelSize.LLAMA_70B: LatencyCurve(ttft_ms=290.0, per_token_ms=24.0, cold_start_overhead_ms=320.0),
        },
        energy={
            ModelSize.LLAMA_7B:  EnergyCurve(mj_per_token=28.0,  idle_mw=180.0),
            ModelSize.LLAMA_70B: EnergyCurve(mj_per_token=125.0, idle_mw=180.0),
        },
        thermal=ThermalModel(delta_t_per_token=0.002, cooling_rate_c_per_s=0.8),
        memory_ceiling_gb=128.0,
    )
