def generate_reasons(
    amount_vs_avg,
    accounts_per_device,
    accounts_per_ip,
    odd_hour,
    device_fraud_count,
    transactions_last_24h
):
    reasons = []

    if amount_vs_avg >= 3:
        reasons.append(
            "Transaction amount is significantly above the customer's historical pattern"
        )

    if accounts_per_device > 2:
        reasons.append(
            "Device is associated with multiple customer accounts"
        )

    if accounts_per_ip > 2:
        reasons.append(
            "IP address is shared across multiple customer accounts"
        )

    if odd_hour == 1:
        reasons.append(
            "Transaction occurred during an unusual hour"
        )

    if device_fraud_count > 0:
        reasons.append(
            "Device has previously been associated with fraudulent activity"
        )

    if transactions_last_24h >= 5:
        reasons.append(
            "Unusually high transaction activity in the last 24 hours"
        )

    if not reasons:
        reasons.append(
            "No major anomalous signals detected"
        )

    return reasons