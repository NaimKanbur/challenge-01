from __future__ import annotations

import os
import random

from config import HUMIDITY_RANGE_PCT, SIM_NOISE_STD, SIM_ANOMALY_PROB

IIO_DEVICE_PATH = "/sys/bus/iio/devices/iio:device0"


class HumiditySensor:
    """Interface to real humidity sensor hardware."""

    def read(self) -> float:
        """Read humidity percentage from the device."""
        raise NotImplementedError("Subclasses must implement `read` method.")


class HDC2010Sensor(HumiditySensor):
    """Real TI HDC2010 humidity & temperature sensor via Linux IIO sysfs."""

    def __init__(self, device_path: str = IIO_DEVICE_PATH) -> None:
        self._device_path = device_path

    def _read_float(self, filename: str) -> float:
        with open(os.path.join(self._device_path, filename), "r", encoding="utf-8") as f:
            return float(f.read().strip())

    def read(self) -> float:
        """Return relative humidity percentage from HDC2010."""
        raw = self._read_float("in_humidityrelative_raw")
        scale = self._read_float("in_humidityrelative_scale")
        return (raw * scale) / 1000.0

    def read_temperature_c(self) -> float:
        """Return ambient temperature in Celsius from HDC2010."""
        raw = self._read_float("in_temp_raw")
        offset = self._read_float("in_temp_offset")
        scale = self._read_float("in_temp_scale")
        return ((raw + offset) * scale) / 1000.0


class HumiditySim(HumiditySensor):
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
