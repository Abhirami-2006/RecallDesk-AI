
from memory.hindsight_manager import recall_customer_memory


def research_customer(customer_id, query):
    result = recall_customer_memory(customer_id, query)

    if not result:
        return "No previous customer information found."

    if hasattr(result, "results"):
        memories = result.results
    else:
        memories = []

    if not memories:
        return "No relevant customer memories found."

    formatted = []

    for memory in memories:
        memory_text = getattr(memory, "text", str(memory))

        if memory_text:
            formatted.append(f"- {memory_text}")

    if not formatted:
        return "No relevant customer memories found."

    return "\n".join(formatted[:10])
