from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.ai.investigator import investigate
from app.database.connection import SessionLocal
from app.models.fraud_alert import FraudAlert
from app.graph.network import build_customer_network


router = APIRouter(
    prefix="/api/v1/investigation",
    tags=["Investigation"]
)


class InvestigationRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=500
    )


@router.post("/alert/{alert_id}")
def investigate_alert(
    alert_id: int,
    request: InvestigationRequest
):

    db = SessionLocal()

    try:

        alert = (
            db.query(FraudAlert)
            .filter(FraudAlert.id == alert_id)
            .first()
        )

        if not alert:
            raise HTTPException(
                status_code=404,
                detail="Fraud alert not found"
            )

        transaction = {
            "transaction_id": alert.transaction_id,
            "customer_id": alert.customer_id,
            "amount": alert.amount,
            "risk_score": alert.risk_score,
            "risk_level": alert.risk_level,
            "decision": alert.decision,
            "fraud_probability": alert.fraud_probability,
            "anomaly_score": alert.anomaly_score,
            "network_risk": alert.network_risk,
            "behavior_risk": alert.behavior_risk,
        }

        network_context = build_customer_network(
            alert.customer_id
        )

        return investigate(
            question=request.question,
            transaction=transaction,
            reasons=alert.reasons or [],
            shap_explanation=(
                alert.shap_explanation or []
            ),
            network_context=network_context
        )

    finally:
        db.close()