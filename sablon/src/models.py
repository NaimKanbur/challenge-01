from dataclasses import dataclass, field
from enum import Enum


class LEDColor(str, Enum):
    """LED colour enumeration."""
    GREEN = "GREEN"
    RED = "RED"


@dataclass
class SensorReading:
    """Sensor reading data."""
    timestamp: float = 0.0
    imu_data: dict = field(default_factory=dict)
    temperature: float = 0.0
    humidity: float = 0.0
    pressure: float = 0.0
    label: int = 0
