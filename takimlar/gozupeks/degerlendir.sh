#!/usr/bin/env bash
set -euo pipefail

mkdir -p "$CIKTI_DIZINI"

python3 - << 'PY' > "$CIKTI_DIZINI/sonuc.json"
import json, os, sys, time
import numpy as np
from joblib import load

takim_dizini = os.environ.get("TAKIM_DIZINI", os.getcwd())
src_dir = os.path.join(takim_dizini, "src")
sys.path.insert(0, src_dir)

from sensor_simulator import simulate_sensor_readings
from feature_extractor import extract_features
from edge_model import predict
from sklearn.metrics import f1_score

model_path = os.path.join(takim_dizini, "model", "trained_model.joblib")
if not os.path.exists(model_path):
    model_path = os.path.join(src_dir, "trained_model.joblib")
model = load(model_path)

readings = simulate_sensor_readings(count=200, seed=42)
X = extract_features(readings)
y_true = np.array([r.label for r in readings])

latencies_ms = []
y_pred = []
for feat in X:
    t0 = time.perf_counter()
    pred, _ = predict(model, feat)
    latencies_ms.append((time.perf_counter() - t0) * 1000.0)
    y_pred.append(pred)

f1 = float(f1_score(y_true, y_pred, average="weighted"))
ort_ms = float(np.mean(latencies_ms))
p95_ms = float(np.percentile(latencies_ms, 95))
fps = float(1000.0 / ort_ms) if ort_ms > 0 else 0.0

sonuc = {
    "metrik_adi": "F1-Score (weighted)",
    "metrik_degeri": round(f1, 4),
    "fps": round(fps, 2),
    "gecikme_ort_ms": round(ort_ms, 2),
    "gecikme_p95_ms": round(p95_ms, 2),
    "ornek_sayisi": len(readings)
}
print(json.dumps(sonuc, indent=2, ensure_ascii=False))
PY
