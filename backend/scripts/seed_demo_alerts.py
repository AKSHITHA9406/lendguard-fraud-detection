import os
import sys
import json
import joblib
import pandas as pd
import numpy as np

from sqlalchemy import delete

# Make backend/app importable
BACKEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

sys.path.insert(0, BACKEND_DIR)

from app.database.connection import SessionLocal
from app.models.fraud_alert import FraudAlert
from app.services.explanation import generate_reasons


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

PROJECT_DIR = os.path.abspath(
    os.path.join(BACKEND_DIR, "..")
)

DATA_PATH = os.path.join(
    PROJECT_DIR,
    "data",
    "processed",
    "engineered_transactions.csv"
)

MODEL_DIR = os.path.join(
    PROJECT_DIR,
    "models"
)

XGB_PATH = os.path.join(
    MODEL_DIR,
    "xgboost_fraud_model.pkl"
)

ISO_PATH = os.path.join(
    MODEL_DIR,
    "isolation_forest.pkl"
)

NORMALIZATION_PATH = os.path.join(
    MODEL_DIR,
    "normalization_params.json"
)


# ---------------------------------------------------------
# Features used during training
# ---------------------------------------------------------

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
    "behavior_deviation_score"
]


# ---------------------------------------------------------
# Load data and models
# ---------------------------------------------------------

print("Loading engineered dataset...")

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["timestamp"]
)

xgb_model = joblib.load(XGB_PATH)
iso_model = joblib.load(ISO_PATH)

with open(NORMALIZATION_PATH, "r") as f:
    normalization = json.load(f)

iso_min = normalization["iso_min"]
iso_max = normalization["iso_max"]


# ---------------------------------------------------------
# Calculate model signals
# ---------------------------------------------------------

X = df[FEATURE_COLUMNS]

print("Generating fraud scores...")

fraud_probability = xgb_model.predict_proba(X)[:, 1]

raw_anomaly = -iso_model.decision_function(X)

anomaly_score = (
    (raw_anomaly - iso_min)
    / (iso_max - iso_min + 1e-9)
)

anomaly_score = np.clip(
    anomaly_score,
    0,
    1
)

network_score = (
    df["network_risk_score"].to_numpy()
    / 100
)

behavior_score = (
    df["behavior_deviation_score"].to_numpy()
    / 100
)


# ---------------------------------------------------------
# Hybrid LendGuard score
# ---------------------------------------------------------

hybrid_score = (
    0.50 * fraud_probability
    + 0.20 * anomaly_score
    + 0.20 * network_score
    + 0.10 * behavior_score
)

risk_score = np.clip(
    hybrid_score * 100,
    0,
    100
)


# ---------------------------------------------------------
# Attach calculated scores
# ---------------------------------------------------------

df["fraud_probability"] = fraud_probability
df["anomaly_score"] = anomaly_score
df["hybrid_score"] = hybrid_score
df["risk_score"] = risk_score


# ---------------------------------------------------------
# Decision policy
# ---------------------------------------------------------

def get_decision(score):
    if score < 30:
        return "LOW", "APPROVE"

    if score < 70:
        return "MEDIUM", "REVIEW"

    return "HIGH", "BLOCK"


df[["risk_level", "decision"]] = (
    df["risk_score"]
    .apply(get_decision)
    .apply(pd.Series)
)


# ---------------------------------------------------------
# Select a balanced demo set
# ---------------------------------------------------------

selected_rows = []

scenarios = df["fraud_scenario"].unique()

# Prefer scenario diversity
for scenario in scenarios:

    scenario_df = df[
        df["fraud_scenario"] == scenario
    ].copy()

    # Pick up to 4 examples from each scenario
    if len(scenario_df) > 0:

        scenario_df = scenario_df.sample(
            n=min(4, len(scenario_df)),
            random_state=42
        )

        selected_rows.append(
            scenario_df
        )


demo_df = pd.concat(
    selected_rows,
    ignore_index=False
)


# Limit initially to 30 alerts
if len(demo_df) > 30:

    demo_df = demo_df.sample(
        n=30,
        random_state=42
    )


# ---------------------------------------------------------
# Rebalance if possible:
# aim for LOW + MEDIUM + HIGH
# ---------------------------------------------------------

low = demo_df[
    demo_df["risk_level"] == "LOW"
]

medium = demo_df[
    demo_df["risk_level"] == "MEDIUM"
]

high = demo_df[
    demo_df["risk_level"] == "HIGH"
]

print("\nAvailable risk distribution:")
print(
    df["risk_level"].value_counts()
)

print("\nSelected demo distribution:")
print(
    demo_df["risk_level"].value_counts()
)


# ---------------------------------------------------------
# Store alerts in PostgreSQL
# ---------------------------------------------------------

db = SessionLocal()

try:

    # Clear previous demo/test alerts
    db.execute(
        delete(FraudAlert)
    )

    db.commit()

    print("\nPrevious alerts cleared.")

    inserted = 0

    for index, (_, row) in enumerate(
        demo_df.sort_values(
            "risk_score",
            ascending=False
        ).iterrows(),
        start=1
    ):

        amount_vs_avg = float(
            row["amount_vs_customer_avg"]
        )

        reasons = generate_reasons(
            amount_vs_avg=amount_vs_avg,
            accounts_per_device=int(
                row["accounts_per_device"]
            ),
            accounts_per_ip=int(
                row["accounts_per_ip"]
            ),
            odd_hour=int(
                row["odd_hour"]
            ),
            device_fraud_count=int(
                row["device_fraud_count"]
            ),
            transactions_last_24h=int(
                row["transactions_last_24h"]
            )
        )

        alert = FraudAlert(
            transaction_id=f"TX-DEMO-{index:04d}",

            customer_id=str(
                row["customer_id"]
            ),

            amount=float(
                row["amount"]
            ),

            risk_score=round(
                float(row["risk_score"]),
                2
            ),

            risk_level=str(
                row["risk_level"]
            ),

            decision=str(
                row["decision"]
            ),

            fraud_probability=float(
                row["fraud_probability"]
            ),

            anomaly_score=float(
                row["anomaly_score"]
            ),

            network_risk=float(
                row["network_risk_score"]
            ),

            behavior_risk=float(
                row["behavior_deviation_score"]
            ),

            reasons=reasons
        )

        db.add(alert)

        inserted += 1

    db.commit()

    print(
        f"\nSuccessfully inserted {inserted} demo alerts."
    )

finally:

    db.close()


# ---------------------------------------------------------
# Final summary
# ---------------------------------------------------------

print("\nFinal demo distribution:")

print(
    demo_df["risk_level"].value_counts()
)

print("\nDemo seeding complete.")