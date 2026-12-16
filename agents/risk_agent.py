def assess_customer_risk(message):
    text = message.lower()

    critical_terms = [
        "data breach", "account hacked", "stolen identity",
        "unauthorized access", "security breach"
    ]

    high_terms = [
        "fraud", "scam", "legal action", "lawyer",
        "chargeback", "report to authorities"
    ]

    medium_terms = [
        "very angry", "extremely disappointed",
        "repeated issue", "third time", "cancel my account",
        "never buying again", "unresolved complaint"
    ]

    if any(term in text for term in critical_terms):
        severity = "critical"
        escalate = True
        reason = "Potential security or data-related incident."
    elif any(term in text for term in high_terms):
        severity = "high"
        escalate = True
        reason = "Potential fraud, legal, or payment dispute."
    elif any(term in text for term in medium_terms):
        severity = "medium"
        escalate = True
        reason = "Customer dissatisfaction or recurring complaint."
    else:
        severity = "low"
        escalate = False
        reason = "No major risk indicators detected."

    return {
        "severity": severity,
        "escalate": escalate,
        "reason": reason
    }
