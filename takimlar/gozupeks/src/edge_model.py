# edge_model.py
from __future__ import annotations

from typing import Any, Tuple
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from joblib import dump

MODEL_PATH: str = "trained_model.joblib"


def train_model(X: Any, y: Any) -> Pipeline:
    """Train a Neural Network (MLPClassifier) pipeline and save to disk."""
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("mlp", MLPClassifier(
            hidden_layer_sizes=(32, 16),
            activation="relu",
            max_iter=300,
            random_state=42,
        )),
    ])
    model.fit(X, y)
    dump(model, MODEL_PATH)
    return model


def predict(model: Pipeline, features: Any) -> Tuple[int, float]:
    """Predict class and confidence from features."""
    probs = model.predict_proba(features.reshape(1, -1))[0]
    pred = int(probs.argmax())
    confidence = float(probs.max())
    return pred, confidence
