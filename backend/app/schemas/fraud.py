from datetime import datetime

from pydantic import BaseModel, Field


class FraudRequest(BaseModel):
    customer_id: str
    amount: float = Field(gt=0)
    customer_avg_amount: float = Field(ge=0)
    customer_max_amount: float = Field(ge=0)
    customer_transaction_count: int = Field(ge=0)

    account_age_days: int = Field(ge=0)
    historical_loan_count: int = Field(ge=0)
    previous_fraud_flag: int = Field(ge=0, le=1)

    hour: int = Field(ge=0, le=23)
    day_of_week: int = Field(ge=0, le=6)
    is_weekend: int = Field(ge=0, le=1)
    odd_hour: int = Field(ge=0, le=1)

    transactions_last_24h: int = Field(ge=0)
    time_since_last_transaction_min: float = Field(ge=0)

    accounts_per_device: int = Field(ge=0)
    shared_device: int = Field(ge=0, le=1)

    accounts_per_ip: int = Field(ge=0)
    shared_ip: int = Field(ge=0, le=1)

    device_fraud_count: int = Field(ge=0)
    ip_fraud_count: int = Field(ge=0)

    network_risk_score: float = Field(ge=0, le=100)
    behavior_deviation_score: float = Field(ge=0, le=100)

    timestamp: datetime


class FraudResponse(BaseModel):
    risk_score: float
    risk_level: str
    decision: str
    fraud_probability: float
    anomaly_score: float
    network_risk: float
    behavior_risk: float
    reasons: list[str]
    shap_explanation: list[dict]