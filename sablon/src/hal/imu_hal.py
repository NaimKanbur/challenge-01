from __future__ import annotations

import random
from typing import List, Tuple

from config import ACCEL_RANGE_G, GYRO_RANGE_DPS, SIM_ANOMALY_PROB, SIM_NOISE_STD


class IMU:
    """Interface to real IMU hardware."""

    def read(self) -> List[float]:
        """Read raw IMU data from the device.

        Returns
        -------
        List[float]
            A list containing six float values:
            [accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z].
        """
        raise NotImplementedError


class _IMUSim:
    """Synthetic IMU data generator for simulation mode."""

    def __init__(self, seed: int = 0) -> None:
        random.seed(seed)
        self.anomaly = random.random() < SIM_ANOMALY_PROB

    def _sample_within_range(
        self,
        rng: Tuple[float, float],
        std: float,
        anomaly_offset: float = 0.0,
    ) -> float:
        """Sample a value from a Gaussian distribution and clamp it to ``rng``."""
        value = random.gauss(0.0, std) + anomaly_offset
        return max(min(value, rng[1]), rng[0])

    def generate(self) -> List[float]:
        """Create a synthetic IMU measurement.

        Returns
        -------
        List[float]
            Six float values representing accelerometer and gyroscope data.
        """
        # Accelerometer
        accel_offset = 0.0
        if self.anomaly:
            accel_offset = random.uniform(
                ACCEL_RANGE_G[0] * 0.3,
                ACCEL_RANGE_G[1] * 0.3,
            )
        accel_x = self._sample_within_range(ACCEL_RANGE_G, SIM_NOISE_STD, accel_offset)
        accel_y = self._sample_within_range(ACCEL_RANGE_G, SIM_NOISE_STD, accel_offset)
        accel_z = self._sample_within_range(ACCEL_RANGE_G, SIM_NOISE_STD, accel_offset)

        # Gyroscope
        gyro_offset = 0.0
        if self.anomaly:
            gyro_offset = random.uniform(
                GYRO_RANGE_DPS[0] * 0.3,
                GYRO_RANGE_DPS[1] * 0.3,
            )
        gyro_x = self._sample_within_range(GYRO_RANGE_DPS, SIM_NOISE_STD, gyro_offset)
        gyro_y = self._sample_within_range(GYRO_RANGE_DPS, SIM_NOISE_STD, gyro_offset)
        gyro_z = self._sample_within_range(GYRO_RANGE_DPS, SIM_NOISE_STD, gyro_offset)

        return [accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z]


class IMUSim(IMU):
    """Synthetic IMU data generator for simulation mode."""

    def __init__(self, seed: int = 0) -> None:
        self._sim = _IMUSim(seed)

    def read(self) -> List[float]:
        """Return a list of mock IMU measurements."""
        return self._sim.generate()
