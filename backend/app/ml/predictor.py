import json
import os
import numpy as np

from .model_loader import load_models


xgb_model, iso_model = load_models()

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

with open(
    os.path.join(
        BASE_DIR,
        "models",
        "normalization_params.json"
    ),
    "r"
) as f:
    normalization_params = json.load(f)


ISO_MIN = normalization_params["iso_min"]
ISO_MAX = normalization_params["iso_max"]


def predict(features):

    fraud_probability = float(
        xgb_model.predict_proba(features)[0][1]
    )

    raw_anomaly = float(
        -iso_model.decision_function(features)[0]
    )

    anomaly_score = (
        (raw_anomaly - ISO_MIN) /
        (ISO_MAX - ISO_MIN + 1e-9)
    )

    anomaly_score = float(
        np.clip(anomaly_score, 0, 1)
    )

    return {
        "fraud_probability": fraud_probability,
        "anomaly_score": anomaly_score
    }