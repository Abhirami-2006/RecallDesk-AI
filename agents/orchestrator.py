

from agents.memory_agent import research_customer
from agents.support_agent import generate_support_response
from agents.risk_agent import assess_customer_risk
from agents.retention_agent import assess_retention_risk
from agents.learning_agent import learn_from_interaction

from backend.history_manager import get_customer_history
from backend.preferences_manager import (
    update_support_preference,
    get_support_preference
)


def handle_customer_message(customer_id, customer_message):

    # 1. Update preference if the customer explicitly changes it.
    update_support_preference(
        customer_id,
        customer_message
    )

    # 2. Retrieve the latest saved preference.
    preferred_method = get_support_preference(customer_id)

    # 3. Retrieve customer memories.
    memory_context = research_customer(
        customer_id,
        customer_message
    )

    # 4. Make the latest preference authoritative.
    if preferred_method:
        memory_context += (
            f"\n\nLATEST SAVED SUPPORT PREFERENCE: "
            f"{preferred_method.upper()}."
            "\nThis preference overrides older memories."
        )

    # 5. Assess current message risk.
    risk = assess_customer_risk(customer_message)

    # 6. Retrieve persistent customer history.
    customer_history = get_customer_history(
        customer_id,
        limit=200
    )

    # 7. Assess customer retention risk.
    retention_history = list(customer_history)
    retention_history.append((
        customer_message,
        "",
        risk["severity"],
        ""
    ))

    retention = assess_retention_risk(
        retention_history
    )

    # 8. Generate response using the latest preference.
    response = generate_support_response(
        customer_message,
        memory_context,
        risk,
        preferred_support_method=preferred_method
    )

    # 9. Store customer-reported information.
    learning_result = learn_from_interaction(
        customer_id,
        customer_message,
        response
    )

    return {
        "customer_id": customer_id,
        "response": response,
        "memory": memory_context,
        "risk": risk,
        "retention": retention,
        "preferred_support_method": preferred_method,
        "learning_saved": bool(learning_result)
    }

