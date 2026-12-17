from models import LEDColor
import logging


class LED:
    """Control a physical LED on the board."""

    def set(self, color: LEDColor) -> None:
        """Set the LED to the specified colour.

        Args:
            color: The colour to display on the LED.
        """
        # Placeholder for real hardware interaction.
        # In production this would interface with the board's GPIO or driver.
        pass


class LEDSim:
    """Synthetic LED for simulation; logs colour changes."""

    def __init__(self) -> None:
        self._logger = logging.getLogger(__name__)

    def set(self, color: LEDColor) -> None:
        """Record the colour that would be shown on a real LED.

        Args:
            color: The colour to simulate.
        """
        self._logger.info("SimLED set to %s", color)
