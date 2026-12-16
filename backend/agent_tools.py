def risk_color(severity):
    colors = {
        "low": "green",
        "medium": "orange",
        "high": "red",
        "critical": "red"
    }
    return colors.get(str(severity).lower(), "gray")
