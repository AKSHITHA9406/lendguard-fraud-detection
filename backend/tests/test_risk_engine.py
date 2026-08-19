from app.services.risk_engine import calculate_risk
from app.services.explanation import generate_reasons


def test_low_risk_is_approved():
    result = calculate_risk(
        fraud_probability=0.05,
        anomaly_score=0.05,
        network_risk=0.10,
        behavior_risk=0.10
    )

    assert result["risk_level"] == "LOW"
    assert result["decision"] == "APPROVE"


def test_medium_risk_requires_review():
    result = calculate_risk(
        fraud_probability=0.45,
        anomaly_score=0.45,
        network_risk=0.40,
        behavior_risk=0.40
    )

    assert result["risk_level"] == "MEDIUM"
    assert result["decision"] == "REVIEW"


def test_high_risk_is_blocked():
    result = calculate_risk(
        fraud_probability=0.90,
        anomaly_score=0.90,
        network_risk=0.90,
        behavior_risk=0.90
    )

    assert result["risk_level"] == "HIGH"
    assert result["decision"] == "BLOCK"


def test_risk_score_is_bounded():
    result = calculate_risk(
        fraud_probability=2.0,
        anomaly_score=2.0,
        network_risk=2.0,
        behavior_risk=2.0
    )

    assert 0 <= result["risk_score"] <= 100


def test_explanation_detects_suspicious_signals():

    reasons = generate_reasons(
        amount_vs_avg=5.0,
        accounts_per_device=7,
        accounts_per_ip=6,
        odd_hour=1,
        device_fraud_count=3,
        transactions_last_24h=8
    )

    assert len(reasons) >= 5

    assert any(
        "historical pattern" in reason
        for reason in reasons
    )

    assert any(
        "multiple customer accounts" in reason
        for reason in reasons
    )

    assert any(
        "unusual hour" in reason
        for reason in reasons
    )