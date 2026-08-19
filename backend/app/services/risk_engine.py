def calculate_risk(
    fraud_probability: float,
    anomaly_score: float,
    network_risk: float,
    behavior_risk: float
):
    """
    Combine ML, anomaly, network and behavioral signals
    into a single 0-100 risk score.
    """

    hybrid_score = (
        0.50 * fraud_probability
        + 0.20 * anomaly_score
        + 0.20 * network_risk
        + 0.10 * behavior_risk
    )

    risk_score = round(
        max(0, min(hybrid_score * 100, 100)),
        2
    )

    # Decision bands
    if risk_score < 30:
        risk_level = "LOW"
        decision = "APPROVE"

    elif risk_score < 70:
        risk_level = "MEDIUM"
        decision = "REVIEW"

    else:
        risk_level = "HIGH"
        decision = "BLOCK"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "decision": decision
    }