from __future__ import annotations

import sys
from typing import List
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

from sensor_simulator import simulate_sensor_readings
from feature_extractor import extract_features
from edge_model import train_model, predict
from board_inference import run_inference
from config import TRAIN_TEST_SPLIT, F1_SCORE_THRESHOLD, SIMULATE_INFERENCE_SAMPLES


def main(argv: List[str] | None = None) -> None:
    """Entry point: simulate data, train model, evaluate, exit on low F1, then run board inference."""
    if argv is None:
        argv = sys.argv[1:]

    if len(argv) != 2 or argv[0] != "--simulate":
        raise ValueError("Expected '--simulate <N>' arguments")

    num_samples = int(argv[1])

    readings = simulate_sensor_readings(count=num_samples, seed=42)
    X = extract_features(readings)
    y = np.array([r.label for r in readings])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, train_size=TRAIN_TEST_SPLIT, stratify=y, random_state=42
    )

    model = train_model(X_train, y_train)

    y_pred = np.array([predict(model, feat)[0] for feat in X_test])
    f1 = f1_score(y_test, y_pred, average="weighted")
    print(f"Test F1 Score: {f1:.4f}")

    if not (F1_SCORE_THRESHOLD <= f1 <= 1.00):
        sys.exit(1)

    run_inference(["--simulate", str(SIMULATE_INFERENCE_SAMPLES)])


if __name__ == "__main__":
    main()
