from fastapi import APIRouter
from sqlalchemy import func

from app.database.connection import SessionLocal
from app.models.fraud_alert import FraudAlert


router = APIRouter(
    prefix="/api/v1/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary")
def dashboard_summary():

    db = SessionLocal()

    try:
        total_alerts = db.query(
            func.count(FraudAlert.id)
        ).scalar()

        high_risk = db.query(
            func.count(FraudAlert.id)
        ).filter(
            FraudAlert.risk_level == "HIGH"
        ).scalar()

        blocked = db.query(
            func.count(FraudAlert.id)
        ).filter(
            FraudAlert.decision == "BLOCK"
        ).scalar()

        review = db.query(
            func.count(FraudAlert.id)
        ).filter(
            FraudAlert.decision == "REVIEW"
        ).scalar()

        approved = db.query(
            func.count(FraudAlert.id)
        ).filter(
            FraudAlert.decision == "APPROVE"
        ).scalar()

        return {
            "total_alerts": total_alerts or 0,
            "high_risk_alerts": high_risk or 0,
            "blocked": blocked or 0,
            "under_review": review or 0,
            "approved": approved or 0
        }

    finally:
        db.close()