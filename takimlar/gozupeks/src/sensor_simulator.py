import random
from typing import List
from models import SensorReading
from config import NORMAL_LABEL, ANOMALY_LABEL, NORMAL_RATIO, ACCEL_RANGE_G, GYRO_RANGE_DPS, VIBRATION_RMS_RANGE, TEMP_RANGE_C, HUMIDITY_RANGE_PCT, PRESSURE_RANGE_HPA, SIM_NOISE_STD
from hal.humidity_hal import HumiditySim
from hal.imu_hal import IMUSim
from hal.pressure_hal import PressureSim
from utils.helper import now_timestamp


def simulate_sensor_readings(count: int, seed: int | None = None) -> List[SensorReading]:
    """Generate synthetic sensor readings with labels."""
    if seed is not None:
        random.seed(seed)

    imu_sim = IMUSim(seed=seed if seed is not None else 0)
    humidity_sim = HumiditySim(seed=seed if seed is not None else 0)
    pressure_sim = PressureSim(seed=seed if seed is not None else 0)

    readings: List[SensorReading] = []
    normal_count = int(count * NORMAL_RATIO)
    anomaly_count = count - normal_count
    labels = [NORMAL_LABEL] * normal_count + [ANOMALY_LABEL] * anomaly_count
    random.shuffle(labels)

    for label in labels:
        imu_raw = imu_sim.read()
        humidity = humidity_sim.read()
        pressure = pressure_sim.read()
        temperature = random.uniform(TEMP_RANGE_C[0], TEMP_RANGE_C[1])

        if label == ANOMALY_LABEL:
            imu_raw = [x + random.uniform(5.0, 15.0) * (1 if random.random() > 0.5 else -1) for x in imu_raw]
            temperature = random.uniform(TEMP_RANGE_C[1] + 5.0, TEMP_RANGE_C[1] + 25.0) if random.random() > 0.5 else random.uniform(TEMP_RANGE_C[0] - 25.0, TEMP_RANGE_C[0] - 5.0)
            humidity = random.uniform(HUMIDITY_RANGE_PCT[1] + 5.0, HUMIDITY_RANGE_PCT[1] + 20.0) if random.random() > 0.5 else random.uniform(HUMIDITY_RANGE_PCT[0] - 20.0, HUMIDITY_RANGE_PCT[0] - 5.0)
            pressure = random.uniform(PRESSURE_RANGE_HPA[1] + 10.0, PRESSURE_RANGE_HPA[1] + 50.0) if random.random() > 0.5 else random.uniform(PRESSURE_RANGE_HPA[0] - 50.0, PRESSURE_RANGE_HPA[0] - 10.0)

        imu_raw = [x + random.gauss(0.0, SIM_NOISE_STD) for x in imu_raw]
        temperature += random.gauss(0.0, SIM_NOISE_STD)
        humidity += random.gauss(0.0, SIM_NOISE_STD)
        pressure += random.gauss(0.0, SIM_NOISE_STD)

        reading = SensorReading(
            timestamp=now_timestamp(),
            imu_data={'raw': imu_raw},
            temperature=temperature,
            humidity=humidity,
            pressure=pressure,
            label=label
        )
        readings.append(reading)

    return readings
