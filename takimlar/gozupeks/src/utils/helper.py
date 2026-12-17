import json
import logging
import os
import pickle
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np


def log(message: str) -> None:
    """Simple logger placeholder."""
    print(message)


def now_timestamp() -> float:
    """Return current time as float timestamp."""
    return time.time()


def setup_logger(
    name: str = "t3_maintenance",
    log_file: Optional[str] = None,
    level: int = logging.INFO,
) -> logging.Logger:
    """
    Configures and returns a logger instance with console and optional file handlers.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file:
        ensure_dir(os.path.dirname(log_file))
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def ensure_dir(path: Union[str, Path]) -> None:
    """
    Ensures that a target directory path exists.
    """
    if path:
        os.makedirs(path, exist_ok=True)


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Calculates key classification metrics for model evaluation.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)

    if len(y_true) == 0 or len(y_pred) == 0:
        return {
            "accuracy": 0.0,
            "precision": 0.0,
            "recall": 0.0,
            "f1_score": 0.0,
        }

    accuracy = float(np.mean(y_true == y_pred))

    classes = np.unique(np.concatenate([y_true, y_pred]))
    if len(classes) <= 2:
        tp = float(np.sum((y_true == 1) & (y_pred == 1)))
        fp = float(np.sum((y_true == 0) & (y_pred == 1)))
        fn = float(np.sum((y_true == 1) & (y_pred == 0)))

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (
            2 * (precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0.0
        )
    else:
        precisions, recalls, f1s = [], [], []
        for c in classes:
            tp = float(np.sum((y_true == c) & (y_pred == c)))
            fp = float(np.sum((y_true != c) & (y_pred == c)))
            fn = float(np.sum((y_true == c) & (y_pred != c)))

            p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f = 2 * (p * r) / (p + r) if (p + r) > 0 else 0.0

            precisions.append(p)
            recalls.append(r)
            f1s.append(f)

        precision = float(np.mean(precisions))
        recall = float(np.mean(recalls))
        f1 = float(np.mean(f1s))

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
    }


def evaluate_model(
    y_true: np.ndarray, y_pred: np.ndarray
) -> Dict[str, Any]:
    """
    Evaluates model output and produces detailed evaluation results including confusion matrix.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    metrics = calculate_metrics(y_true, y_pred)
    classes = np.unique(np.concatenate([y_true, y_pred])) if len(y_true) > 0 else []

    cm = {}
    for actual in classes:
        cm[str(actual)] = {}
        for predicted in classes:
            cm[str(actual)][str(predicted)] = int(
                np.sum((y_true == actual) & (y_pred == predicted))
            )

    return {
        "metrics": metrics,
        "confusion_matrix": cm,
        "total_samples": len(y_true),
    }


def print_accuracy_report(
    metrics_or_y_true: Union[Dict[str, float], np.ndarray, list],
    y_pred: Optional[Union[np.ndarray, list]] = None,
    logger: Optional[logging.Logger] = None,
) -> Dict[str, float]:
    """
    Prints or logs a formatted accuracy and evaluation metrics report.
    Accepts either a metrics dict or (y_true, y_pred) arrays.
    """
    if y_pred is not None:
        metrics = calculate_metrics(np.asarray(metrics_or_y_true), np.asarray(y_pred))
    elif isinstance(metrics_or_y_true, dict):
        metrics = metrics_or_y_true
    else:
        metrics = {"accuracy": 0.0}

    report_lines = [
        "=" * 40,
        "       MODEL ACCURACY REPORT       ",
        "=" * 40,
    ]
    for k, v in metrics.items():
        if isinstance(v, (float, np.floating)):
            report_lines.append(f"  {k.replace('_', ' ').title():<18}: {v:.4f}")
        else:
            report_lines.append(f"  {k.replace('_', ' ').title():<18}: {v}")
    report_lines.append("=" * 40)

    report_text = "\n" + "\n".join(report_lines)
    if logger:
        logger.info(report_text)
    else:
        print(report_text)

    return metrics


def simulate_led(
    status: Any,
    logger: Optional[logging.Logger] = None,
) -> str:
    """
    Simulates physical LED notifications on an edge device based on anomaly/status signals.
    """
    if isinstance(status, (np.ndarray, list)):
        has_anomaly = bool(np.any(np.asarray(status) != 0))
    elif isinstance(status, bool):
        has_anomaly = status
    elif isinstance(status, (int, float)):
        has_anomaly = bool(status != 0)
    elif isinstance(status, str):
        has_anomaly = status.lower() in ["anomaly", "error", "warning", "red", "1", "true"]
    else:
        has_anomaly = False

    led_color = "RED (ANOMALY DETECTED)" if has_anomaly else "GREEN (SYSTEM NORMAL)"
    message = f"[LED SIMULATION] Status Indicator set to: {led_color}"

    if logger:
        logger.info(message)
    else:
        print(message)

    return led_color


def save_json(data: Any, file_path: Union[str, Path]) -> None:
    """
    Saves a dictionary or list to a JSON file.
    """
    ensure_dir(os.path.dirname(file_path))
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_json(file_path: Union[str, Path]) -> Any:
    """
    Loads data from a JSON file.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_pickle(obj: Any, file_path: Union[str, Path]) -> None:
    """
    Saves a Python object using pickle serialization.
    """
    ensure_dir(os.path.dirname(file_path))
    with open(file_path, "wb") as f:
        pickle.dump(obj, f)


def load_pickle(file_path: Union[str, Path]) -> Any:
    """
    Loads a Python object from a pickle file.
    """
    with open(file_path, "rb") as f:
        return pickle.load(f)


class Timer:
    """
    A utility context manager for measuring execution time.
    """

    def __init__(self) -> None:
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.interval: float = 0.0

    def __enter__(self) -> "Timer":
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.end_time = time.perf_counter()
        self.interval = self.end_time - self.start_time


def compute_f1(y_true: List[int], y_pred: List[int]) -> float:
    """Calculate the F1 score for binary classification results."""
    if not y_true or not y_pred:
        return 0.0

    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0

    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def timer(func):
    """Decorator that measures execution time of *func* in milliseconds."""
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        elapsed_ms = (end - start) * 1000
        print(f"Execution time of {func.__name__}: {elapsed_ms:.2f} ms")
        return result
    return wrapper
