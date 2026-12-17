from __future__ import annotations

import logging
import os
from models import LEDColor


class LED:
    """Control physical GREEN and RED user LEDs on the T3-GEM-01 board."""

    def __init__(self, base_path: str = "/sys/class/leds") -> None:
        self._green_path = os.path.join(base_path, "GREEN", "brightness")
        self._red_path = os.path.join(base_path, "RED", "brightness")
        self._logger = logging.getLogger(__name__)

    def _write_led(self, path: str, value: int) -> None:
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"{value}\n")
        except OSError as exc:
            self._logger.warning("LED yazma hatasi (%s): %s", path, exc)

    def set(self, color: LEDColor) -> None:
        """Set the physical LED color on the board."""
        if color == LEDColor.GREEN:
            self._write_led(self._green_path, 1)
            self._write_led(self._red_path, 0)
        elif color == LEDColor.RED:
            self._write_led(self._green_path, 0)
            self._write_led(self._red_path, 1)
        else:
            self._write_led(self._green_path, 0)
            self._write_led(self._red_path, 0)


class LEDSim(LED):
    """Synthetic LED for simulation; logs colour changes."""

    def __init__(self) -> None:
        self._logger = logging.getLogger(__name__)

    def set(self, color: LEDColor) -> None:
        """Record the colour that would be shown on a real LED."""
        self._logger.info("SimLED set to %s", color)
