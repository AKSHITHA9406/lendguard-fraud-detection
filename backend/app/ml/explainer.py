import os
import shap
import joblib
import pandas as pd


BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "xgboost_fraud_model.pkl"
)


FEATURE_COLUMNS = [
    "amount",
    "customer_avg_amount",
    "amount_vs_customer_avg",
    "amount_vs_customer_max",
    "customer_transaction_count",
    "account_age_days",
    "historical_loan_count",
    "previous_fraud_flag",
    "hour",
    "day_of_week",
    "is_weekend",
    "odd_hour",
    "transactions_last_24h",
    "time_since_last_transaction_min",
    "accounts_per_device",
    "shared_device",
    "accounts_per_ip",
    "shared_ip",
    "device_fraud_count",
    "ip_fraud_count",
    "network_risk_score",
    "behavior_deviation_score",
]


model = joblib.load(MODEL_PATH)

explainer = shap.TreeExplainer(model)


def explain_prediction(feature_dict, top_n=6):
    """
    Generate SHAP-based feature contributions for one transaction.
    """

    features = pd.DataFrame(
        [feature_dict],
        columns=FEATURE_COLUMNS
    )

    shap_values = explainer.shap_values(features)

    # XGBoost binary classifier normally returns one row of values.
    if isinstance(shap_values, list):
        values = shap_values[0][0]
    else:
        values = shap_values[0]

    contributions = []

    for feature_name, feature_value, shap_value in zip(
        FEATURE_COLUMNS,
        features.iloc[0].values,
        values
    ):
        contributions.append(
            {
                "feature": feature_name,
                "value": float(feature_value),
                "impact": float(shap_value),
                "direction": (
                    "INCREASES_FRAUD_RISK"
                    if shap_value > 0
                    else "DECREASES_FRAUD_RISK"
                )
            }
        )

    contributions.sort(
        key=lambda item: abs(item["impact"]),
        reverse=True
    )

    return contributions[:top_n]