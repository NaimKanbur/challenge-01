from __future__ import annotations

import time
import sys
from typing import List
import numpy as np
from joblib import load

from sensor_simulator import simulate_sensor_readings
from edge_model import predict, MODEL_PATH
from feature_extractor import extract_features
from hal.led_hal import LED
from config import ANOMALY_LABEL, NORMAL_LABEL
from models import LEDColor


def run_inference(argv: List[str] | None = None) -> None:
    """Run inference simulation and display LED/color, confidence, latency."""
    if argv is None:
        argv = sys.argv[1:]

    if len(argv) != 2 or argv[0] != "--simulate":
        raise ValueError("Expected '--simulate <N>' arguments")

    num_samples = int(argv[1])

    model = load(MODEL_PATH)
    readings = simulate_sensor_readings(num_samples, seed=42)
    led = LED()

    for reading in readings:
        features = extract_features([reading])

        start = time.time()
        pred, conf = predict(model, features)
        latency_ms = (time.time() - start) * 1000.0

        if pred == NORMAL_LABEL:
            led.set(LEDColor.GREEN)
            status = "NORMAL"
            color = "GREEN"
        else:
            led.set(LEDColor.RED)
            status = "ANOMALY"
            color = "RED"

        print(f"Prediction {pred} ({status}) -> LED: {color}, Confidence: {conf:.2f}, Latency: {latency_ms:.1f} ms")


def main(args: List[str] | None = None) -> None:
    """Entry point for command line execution."""
    run_inference(args)


if __name__ == "__main__":
    main()
