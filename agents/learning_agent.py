
from memory.hindsight_manager import store_customer_memory


def learn_from_interaction(customer_id, customer_message, assistant_response):
    conversation = (
        f"Customer-reported information (not independently verified): "
        f"{customer_message}"
    )

    return store_customer_memory(customer_id, conversation)
