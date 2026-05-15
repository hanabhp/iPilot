"""Four-state continuous-time Markov chain for connectivity dynamics.

The generator matrix is calibrated to match SHL subway dwell distributions
within 8 percent (see docs/calibration.md). A trace-replay mode disables the
CTMC and feeds annotated empirical state transitions directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ipilot.types import ConnectivityState


@dataclass(frozen=True, slots=True)
class CTMCConfig:
    """Generator-matrix parameters for the connectivity CTMC.

    Default values come from SHL calibration on the Beijing and London subway
    segments. Override per-scenario via experiments/scenarios.yaml.
    """

    q_wifi_to_cell: float = 1.0 / 492.0       # mean dwell in WIFI: 492 s
    q_cell_to_p2p: float = 1.0 / 168.0
    q_p2p_to_iso: float = 1.0 / 84.0
    q_cell_to_wifi: float = 1.0 / 600.0
    q_p2p_to_cell: float = 1.0 / 180.0
    q_iso_to_p2p: float = 1.0 / 90.0


class ConnectivityCTMC:
    """Four-state CTMC over ``ConnectivityState`` with Gillespie sampling.

    Calibration source
    ------------------
    The default generator matrix is calibrated to SHL subway dwell statistics.
    The rate q_wifi_to_cell is 3 to 6 times higher within 500 m of subway
    entrances than during stationary urban exposure, which is the empirical
    observation motivating predictive migration.

    Examples
    --------
    >>> ctmc = ConnectivityCTMC(seed=42)
    >>> ctmc.state
    <ConnectivityState.WIFI_CLOUD: 1>
    >>> dt, next_state = ctmc.step()
    """

    def __init__(
        self,
        config: CTMCConfig | None = None,
        initial_state: ConnectivityState = ConnectivityState.WIFI_CLOUD,
        seed: int | None = None,
    ) -> None:
        self.config = config or CTMCConfig()
        self.state = initial_state
        self._rng = np.random.default_rng(seed)

    def step(self) -> tuple[float, ConnectivityState]:
        """Advance the CTMC by one Gillespie sample.

        Returns
        -------
        dt : float
            Time until the next transition, in seconds.
        next_state : ConnectivityState
            State after the transition.
        """
        raise NotImplementedError("Stub: implement in your fork or follow docs/architecture.md")

    @classmethod
    def from_trace(cls, trace_path: Path) -> ConnectivityCTMC:
        """Construct a trace-replay CTMC from an annotated CSV.

        The CSV schema is documented in data/traces/README.md.
        """
        raise NotImplementedError("Stub: see data/traces/README.md for trace schema")
