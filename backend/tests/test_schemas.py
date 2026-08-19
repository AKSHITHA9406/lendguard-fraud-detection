import pytest
from pydantic import ValidationError

from app.schemas.fraud import FraudRequest


def valid_request():
    return {
        "customer_id": "C102",
        "amount": 85000,
        "customer_avg_amount": 15000,
        "customer_max_amount": 30000,
        "customer_transaction_count": 25,
        "account_age_days": 120,
        "historical_loan_count": 2,
        "previous_fraud_flag": 0,
        "hour": 2,
        "day_of_week": 2,
        "is_weekend": 0,
        "odd_hour": 1,
        "transactions_last_24h": 8,
        "time_since_last_transaction_min": 3,
        "accounts_per_device": 7,
        "shared_device": 1,
        "accounts_per_ip": 5,
        "shared_ip": 1,
        "device_fraud_count": 3,
        "ip_fraud_count": 2,
        "network_risk_score": 85,
        "behavior_deviation_score": 90,
        "timestamp": "2026-08-19T02:14:00",
    }


def test_valid_request_is_accepted():
    request = FraudRequest(**valid_request())

    assert request.customer_id == "C102"
    assert request.amount == 85000


def test_negative_amount_is_rejected():
    payload = valid_request()
    payload["amount"] = -100

    with pytest.raises(ValidationError):
        FraudRequest(**payload)


def test_invalid_hour_is_rejected():
    payload = valid_request()
    payload["hour"] = 25

    with pytest.raises(ValidationError):
        FraudRequest(**payload)


def test_invalid_network_score_is_rejected():
    payload = valid_request()
    payload["network_risk_score"] = 150

    with pytest.raises(ValidationError):
        FraudRequest(**payload)