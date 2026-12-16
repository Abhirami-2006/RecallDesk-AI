
def assess_retention_risk(customer_history):
    """
    Estimate customer churn risk using previous interactions.

    customer_history rows:
    (customer_message, assistant_response, risk_level, created_at)
    """

    score = 0
    reasons = []

    for row in customer_history:
        customer_message = str(row[0]).lower()

        if any(word in customer_message for word in [
            "cancel my account",
            "close my account",
            "stop my subscription",
            "never buying again",
            "switch to another company"
        ]):
            score += 30
            reasons.append("Customer mentioned cancellation or leaving.")

        if any(word in customer_message for word in [
            "third time",
            "again",
            "repeated issue",
            "still not resolved",
            "multiple times"
        ]):
            score += 20
            reasons.append("Recurring or unresolved complaints detected.")

        if any(word in customer_message for word in [
            "extremely disappointed",
            "very angry",
            "terrible service",
            "unacceptable",
            "frustrated"
        ]):
            score += 15
            reasons.append("Strong customer dissatisfaction detected.")

        if any(word in customer_message for word in [
            "legal action",
            "lawyer",
            "fraud",
            "scam"
        ]):
            score += 15
            reasons.append("Serious complaint or dispute detected.")

    score = min(score, 100)

    if score >= 60:
        level = "HIGH"
        recommendation = "Prioritize human review and customer retention."
    elif score >= 30:
        level = "MEDIUM"
        recommendation = "Review the customer's unresolved issues."
    else:
        level = "LOW"
        recommendation = "Continue normal customer support."

    return {
        "score": score,
        "level": level,
        "reasons": list(dict.fromkeys(reasons)),
        "recommendation": recommendation
    }
