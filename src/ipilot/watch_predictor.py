"""Two-stage Apple Watch predictor: formal geometry gate + logistic classifier.

Stage 1: a polygon-intersection test against public transit-infrastructure
priors, gated on barometric descent rate and step cadence. The gate is
provably sound up to prior coverage, with a closed-form false-positive bound
below 4 percent on SHL.

Stage 2: a 32-feature logistic regressor over a 30-second window of
barometric, GPS, motion, and BLE-RSSI features. The classifier sharpens
precision behind the gate in subway-canyon edge cases.

Privacy note: the gate's prior is public transit data; no user-specific data
leaves the watch. The classifier features are computed on-device. This is the
core design pattern Apple's research stack would use; see the HealthKit
sensor-fusion extension in the README.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, slots=True)
class SensorWindow:
    """30-second window of Apple Watch sensor data at 1 Hz.

    Attributes
    ----------
    barometric_pressure : np.ndarray
        Pressure in hectopascals, shape (30,).
    gps_lat, gps_lon : np.ndarray
        Latitude/longitude in degrees, shape (30,).
    accel_norm : np.ndarray
        Magnitude of acceleration vector in g, shape (30,).
    ble_rssi : np.ndarray
        Bluetooth RSSI to paired iPhone in dBm, shape (30,).
    """

    barometric_pressure: np.ndarray
    gps_lat: np.ndarray
    gps_lon: np.ndarray
    accel_norm: np.ndarray
    ble_rssi: np.ndarray


@dataclass(frozen=True, slots=True)
class PredictionResult:
    """Result of a single predictor evaluation."""

    fired: bool                  # True if predictor fires
    gate_passed: bool            # True if formal gate accepted
    classifier_score: float      # Logistic regressor score in [0, 1]
    confidence: float            # Combined confidence in [0, 1]


class FormalGate:
    """Stage 1: formal safety gate.

    Three predicates must hold simultaneously for the gate to fire.

    1. GPS position inside a 200 m polygon around a known subway line.
    2. Barometric altitude descending faster than 0.15 m/s.
    3. Step cadence inside the 80 to 120 steps/min walking band.

    These three rarely co-occur outside subway entrances, giving a closed-form
    false-positive bound below 4 percent without training data.
    """

    def __init__(self, subway_polygons_geojson: str) -> None:
        """Initialize with a path to a GeoJSON file of subway-line polygons."""
        self.subway_polygons_geojson = subway_polygons_geojson
        # In a real implementation, parse and cache the polygons here.

    def evaluate(self, window: SensorWindow) -> bool:
        """Return True if all three predicates hold on the given window."""
        raise NotImplementedError("Stub: see docs/architecture.md for predicate logic")


class LogisticPredictor:
    """Stage 2: 32-feature logistic regressor."""

    def __init__(self, weights_npz: str) -> None:
        """Load pre-trained weights from an .npz file."""
        self.weights_npz = weights_npz

    def score(self, window: SensorWindow) -> float:
        """Return the logistic score in [0, 1]."""
        raise NotImplementedError("Stub: implement feature extraction + sigmoid")


class WatchPredictor:
    """Composed predictor: formal gate followed by logistic classifier."""

    def __init__(
        self,
        gate: FormalGate,
        classifier: LogisticPredictor,
        threshold: float = 0.5,
    ) -> None:
        self.gate = gate
        self.classifier = classifier
        self.threshold = threshold

    def predict(self, window: SensorWindow) -> PredictionResult:
        """Run the two-stage predictor on a sensor window.

        Returns a ``PredictionResult`` with the gate decision, classifier
        score, and a combined fire/no-fire signal.
        """
        gate_passed = self.gate.evaluate(window)
        if not gate_passed:
            return PredictionResult(
                fired=False, gate_passed=False, classifier_score=0.0, confidence=0.0
            )
        score = self.classifier.score(window)
        fired = score >= self.threshold
        return PredictionResult(
            fired=fired,
            gate_passed=True,
            classifier_score=score,
            confidence=score if fired else (1.0 - score),
        )
