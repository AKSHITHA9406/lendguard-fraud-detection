import os
import joblib

# Project root = LendGuard/
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

XGB_MODEL_PATH = os.path.join(
    MODEL_DIR,
    "xgboost_fraud_model.pkl"
)

ISO_MODEL_PATH = os.path.join(
    MODEL_DIR,
    "isolation_forest.pkl"
)


def load_models():
    xgb_model = joblib.load(XGB_MODEL_PATH)
    iso_model = joblib.load(ISO_MODEL_PATH)

    return xgb_model, iso_model