# edge_model.py
from __future__ import annotations

from typing import Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from joblib import dump, load

MODEL_PATH: str = "trained_model.joblib"

def train_model(X: Any, y: Any) -> RandomForestClassifier:
    """Train RandomForest model and save to disk."""
    clf = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42
    )
    clf.fit(X, y)
    dump(clf, MODEL_PATH)
    return clf

def predict(model: RandomForestClassifier, features: Any) -> Tuple[int, float]:
    """Predict class and confidence from features."""
    probs = model.predict_proba(features.reshape(1, -1))[0]
    pred = int(probs.argmax())
    confidence = float(probs.max())
    return pred, confidence
