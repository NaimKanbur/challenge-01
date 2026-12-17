from __future__ import annotations

import random

from config import HUMIDITY_RANGE_PCT, SIM_NOISE_STD, SIM_ANOMALY_PROB


class HumiditySensor:
    """Interface to real humidity sensor hardware."""

    def read(self) -> float:
        """Read humidity percentage from the device."""
        raise NotImplementedError("Subclasses must implement `read` method.")


class HumiditySim:
    """Synthetic humidity data generator for simulation mode."""

    def __init__(self, seed: int = 0) -> None:
        self._rng = random.Random(seed)
        low, high = HUMIDITY_RANGE_PCT
        self._base_humidity: float = (low + high) / 2.0
        self._anomaly_active: bool = False

    def read(self) -> float:
        """Return a mock humidity value."""
        if self._rng.random() < SIM_ANOMALY_PROB:
            self._anomaly_active = not self._anomaly_active

        if self._anomaly_active:
            if self._rng.random() < 0.5:
                humidity = 0.0
            else:
                humidity = self._rng.uniform(*HUMIDITY_RANGE_PCT)
        else:
            noise = self._rng.gauss(
                0.0,
                SIM_NOISE_STD * (HUMIDITY_RANGE_PCT[1] - HUMIDITY_RANGE_PCT[0]),
            )
            humidity = max(
                HUMIDITY_RANGE_PCT[0],
                min(HUMIDITY_RANGE_PCT[1], self._base_humidity + noise),
            )
        return humidity
