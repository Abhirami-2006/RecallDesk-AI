
from agents.memory_agent import research_customer
from agents.support_agent import generate_support_response
from agents.risk_agent import assess_customer_risk
from agents.retention_agent import assess_retention_risk
from agents.learning_agent import learn_from_interaction

from backend.history_manager import get_customer_history


def handle_customer_message(customer_id, customer_message):

    # 1. Retrieve customer memories.
    memory_context = research_customer(
        customer_id,
        customer_message
    )

    # 2. Assess current message risk.
    risk = assess_customer_risk(customer_message)

    # 3. Retrieve persistent customer history.
    customer_history = get_customer_history(
        customer_id,
        limit=200
    )

    # 4. Assess customer retention risk.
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

    # 5. Generate support response.
    response = generate_support_response(
        customer_message,
        memory_context,
        risk
    )

    # 6. Store customer-reported information.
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
        "learning_saved": bool(learning_result)
    }
