from __future__ import annotations

import random
import time
from typing import Any

import numpy as np

from config import PRESSURE_RANGE_HPA, SIM_ANOMALY_PROB, SIM_NOISE_STD


class PressureSensor:
    """Interface to real pressure sensor hardware."""

    def read(self) -> float:
        """Read atmospheric pressure from the device."""
        raise NotImplementedError


class PressureSim:
    """Synthetic pressure data generator for simulation mode."""

    def __init__(self, seed: int = 0) -> None:
        self._rng = random.Random(seed)
        self._np_rng = np.random.default_rng(seed)

    def read(self) -> float:
        """Return a mock pressure value."""
        base_pressure = self._rng.uniform(*PRESSURE_RANGE_HPA)
        noise = float(self._np_rng.normal(0.0, SIM_NOISE_STD))
        pressure = base_pressure + noise

        if self._rng.random() < SIM_ANOMALY_PROB:
            offset = self._rng.choice((-1, 1)) * self._rng.uniform(5.0, 15.0)
            pressure += offset

        # Simulate a realistic timestamp delay (optional)
        _ = time.time()  # side‑effect to keep parity with real sensor timing
        return pressure
