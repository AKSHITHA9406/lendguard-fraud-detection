import pandas as pd

from fastapi import APIRouter, Query
from sqlalchemy import desc

from app.schemas.fraud import FraudRequest, FraudResponse

from app.ml.predictor import predict
from app.ml.explainer import explain_prediction

from app.services.risk_engine import calculate_risk
from app.services.explanation import generate_reasons

from app.database.connection import SessionLocal
from app.models.fraud_alert import FraudAlert


router = APIRouter(
    prefix="/api/v1/fraud",
    tags=["Fraud"]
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
    "behavior_deviation_score"
]


# ============================================================
# POST /api/v1/fraud/evaluate
# ============================================================

@router.post(
    "/evaluate",
    response_model=FraudResponse
)
def evaluate_fraud(request: FraudRequest):
    """
    Evaluate a lending transaction for fraud risk.

    Pipeline:
        Request
        -> Feature Construction
        -> XGBoost
        -> Isolation Forest
        -> Hybrid Risk Engine
        -> Rule-based Explanation
        -> SHAP Explanation
        -> PostgreSQL
        -> Response
    """

    # --------------------------------------------------------
    # 1. Derived behavioral features
    # --------------------------------------------------------

    amount_vs_avg = (
        request.amount /
        (request.customer_avg_amount + 1)
    )

    amount_vs_max = (
        request.amount /
        (request.customer_max_amount + 1)
    )

    # --------------------------------------------------------
    # 2. Build feature dictionary
    # --------------------------------------------------------

    feature_dict = {
        "amount": request.amount,

        "customer_avg_amount":
            request.customer_avg_amount,

        "amount_vs_customer_avg":
            amount_vs_avg,

        "amount_vs_customer_max":
            amount_vs_max,

        "customer_transaction_count":
            request.customer_transaction_count,

        "account_age_days":
            request.account_age_days,

        "historical_loan_count":
            request.historical_loan_count,

        "previous_fraud_flag":
            request.previous_fraud_flag,

        "hour":
            request.hour,

        "day_of_week":
            request.day_of_week,

        "is_weekend":
            request.is_weekend,

        "odd_hour":
            request.odd_hour,

        "transactions_last_24h":
            request.transactions_last_24h,

        "time_since_last_transaction_min":
            request.time_since_last_transaction_min,

        "accounts_per_device":
            request.accounts_per_device,

        "shared_device":
            request.shared_device,

        "accounts_per_ip":
            request.accounts_per_ip,

        "shared_ip":
            request.shared_ip,

        "device_fraud_count":
            request.device_fraud_count,

        "ip_fraud_count":
            request.ip_fraud_count,

        "network_risk_score":
            request.network_risk_score,

        "behavior_deviation_score":
            request.behavior_deviation_score
    }

    # --------------------------------------------------------
    # 3. Convert features to DataFrame
    # --------------------------------------------------------

    features = pd.DataFrame(
        [feature_dict],
        columns=FEATURE_COLUMNS
    )

    # --------------------------------------------------------
    # 4. ML prediction
    # --------------------------------------------------------

    prediction = predict(features)

    # --------------------------------------------------------
    # 5. Hybrid risk engine
    # --------------------------------------------------------

    result = calculate_risk(
        fraud_probability=prediction["fraud_probability"],
        anomaly_score=prediction["anomaly_score"],
        network_risk=request.network_risk_score / 100,
        behavior_risk=request.behavior_deviation_score / 100
    )

    # --------------------------------------------------------
    # 6. Rule-based explanation
    # --------------------------------------------------------

    reasons = generate_reasons(
        amount_vs_avg=amount_vs_avg,
        accounts_per_device=request.accounts_per_device,
        accounts_per_ip=request.accounts_per_ip,
        odd_hour=request.odd_hour,
        device_fraud_count=request.device_fraud_count,
        transactions_last_24h=request.transactions_last_24h
    )

    # --------------------------------------------------------
    # 7. SHAP model explanation
    # --------------------------------------------------------

    shap_explanation = explain_prediction(
        feature_dict,
        top_n=6
    )

    # --------------------------------------------------------
    # 8. Save fraud decision to PostgreSQL
    # --------------------------------------------------------

    db = SessionLocal()

    try:
        alert = FraudAlert(
            customer_id=request.customer_id,

            amount=request.amount,

            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            decision=result["decision"],

            fraud_probability=prediction[
                "fraud_probability"
            ],

            anomaly_score=prediction[
                "anomaly_score"
            ],

            network_risk=request.network_risk_score,

            behavior_risk=request.behavior_deviation_score,

            reasons=reasons,

            shap_explanation=shap_explanation
        )

        db.add(alert)
        db.commit()
        db.refresh(alert)

    finally:
        db.close()

    # --------------------------------------------------------
    # 9. Return result
    # --------------------------------------------------------

    return FraudResponse(
        risk_score=result["risk_score"],

        risk_level=result["risk_level"],

        decision=result["decision"],

        fraud_probability=prediction[
            "fraud_probability"
        ],

        anomaly_score=prediction[
            "anomaly_score"
        ],

        network_risk=request.network_risk_score,

        behavior_risk=request.behavior_deviation_score,

        reasons=reasons,

        shap_explanation=shap_explanation
    )


# ============================================================
# GET /api/v1/fraud/alerts
# ============================================================

@router.get("/alerts")
def get_alerts(
    limit: int = Query(
        default=20,
        ge=1,
        le=100
    )
):
    """
    Return the latest fraud alerts.

    Used by the React dashboard.
    """

    db = SessionLocal()

    try:
        alerts = (
            db.query(FraudAlert)
            .order_by(
                desc(FraudAlert.created_at)
            )
            .limit(limit)
            .all()
        )

        return [
            {
                "id": alert.id,

                "transaction_id":
                    alert.transaction_id,

                "customer_id":
                    alert.customer_id,

                "amount":
                    alert.amount,

                "risk_score":
                    alert.risk_score,

                "risk_level":
                    alert.risk_level,

                "decision":
                    alert.decision,

                "fraud_probability":
                    alert.fraud_probability,

                "anomaly_score":
                    alert.anomaly_score,

                "network_risk":
                    alert.network_risk,

                "behavior_risk":
                    alert.behavior_risk,

                "reasons":
                    alert.reasons,

                "shap_explanation":
                    alert.shap_explanation,

                "created_at":
                    alert.created_at
            }

            for alert in alerts
        ]

    finally:
        db.close()