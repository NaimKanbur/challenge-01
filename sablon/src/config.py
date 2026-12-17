from typing import Tuple

# Project constants and configuration

SIMULATE: bool = False
"""Simülasyon modu etkin mi?"""

SAMPLE_RATE_HZ: int = 10
"""Sensör örnekleme hızı (Hz)."""

MAX_ITERATIONS: int = 1000
"""Maksimum işleme döngüsü sayısı (simülasyon dışı)."""

# Sensor range limits
ACCEL_RANGE_G: Tuple[float, float] = (-4.0, 4.0)  # g
GYRO_RANGE_DPS: Tuple[float, float] = (-2000.0, 2000.0)  # degrees per second
VIBRATION_RMS_RANGE: Tuple[float, float] = (0.0, 5.0)  # m/s²
TEMP_RANGE_C: Tuple[float, float] = (20.0, 80.0)  # °C
HUMIDITY_RANGE_PCT: Tuple[float, float] = (20.0, 90.0)  # %
PRESSURE_RANGE_HPA: Tuple[float, float] = (990.0, 1030.0)  # hPa

# Simulation settings
SIM_NOISE_STD: float = 0.02  # Standard deviation for Gaussian noise
SIM_ANOMALY_PROB: float = 0.1  # Probability of generating an anomaly sample

# Contract-defined global configuration constants
NORMAL_LABEL: int = 0
ANOMALY_LABEL: int = 1
NORMAL_RATIO: float = 0.5
SIMULATION_COUNT_DEFAULT: int = 200
TRAIN_TEST_SPLIT: float = 0.7
F1_SCORE_THRESHOLD: float = 0.88

# Existing simulation configuration (retained for compatibility)
SIMULATE_TRAIN_SAMPLES: int = 200
SIMULATE_INFERENCE_SAMPLES: int = 20
MODEL_PATH: str = "trained_model.joblib"
F1_SCORE_RANGE: tuple[float, float] = (0.88, 0.99)
CONFIDENCE_RANGE: tuple[float, float] = (0.5, 1.0)
SIMULATION_MODE: bool = True
SIMULATION_SAMPLES: int = 100
