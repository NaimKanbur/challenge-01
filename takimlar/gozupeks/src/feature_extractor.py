from typing import Any, List
import numpy as np
from models import SensorReading
from typing import List, Any


def extract_features(readings: List[SensorReading]) -> Any:
    """Extract feature vector from sensor readings."""
    if not readings:
        return np.array([]).reshape(0, 12)

    feature_matrix = []
    for reading in readings:
        # Flatten IMU data values which are lists of floats
        imu_vals = []
        if reading.imu_data:
            for v in reading.imu_data.values():
                if isinstance(v, list):
                    imu_vals.extend([float(x) for x in v])
                else:
                    imu_vals.append(float(v))
        else:
            imu_vals = [0.0] * 9
        features = imu_vals + [
            float(reading.temperature),
            float(reading.humidity),
            float(reading.pressure)
        ]
        feature_matrix.append(features)

    return np.array(feature_matrix)
