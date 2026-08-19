import uuid

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func

from app.database.connection import Base


class FraudAlert(Base):
    __tablename__ = "fraud_alerts"

    id = Column(Integer, primary_key=True, index=True)

    transaction_id = Column(
        String,
        unique=True,
        nullable=False,
        default=lambda: str(uuid.uuid4())
    )

    customer_id = Column(String, nullable=False)
    amount = Column(Float, nullable=False)

    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    decision = Column(String, nullable=False)

    fraud_probability = Column(Float, nullable=False)
    anomaly_score = Column(Float, nullable=False)

    network_risk = Column(Float, nullable=False)
    behavior_risk = Column(Float, nullable=False)

    reasons = Column(JSON, nullable=False)
    shap_explanation = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )