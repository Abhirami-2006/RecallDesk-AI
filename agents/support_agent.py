
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)


def generate_support_response(
    customer_message,
    memory_context,
    risk_info,
    preferred_support_method=None
):
    message = customer_message.lower()

    # Answer preference questions deterministically.
    preference_questions = [
        "preferred support method",
        "my support method",
        "how do you contact me",
        "my contact preference",
        "what support method"
    ]

    if any(term in message for term in preference_questions):
        if preferred_support_method:
            return (
                f"Your latest stated support preference is "
                f"{preferred_support_method} support."
            )
        return "I don't have a saved support preference yet."

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from environment variables")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    preference_context = (
        f"The latest saved support preference is "
        f"{preferred_support_method.upper()}."
        if preferred_support_method
        else "No support preference has been saved."
    )

    system_prompt = """
You are RecallDesk AI, a professional customer support assistant.

RULES:
1. Be empathetic, professional and concise.
2. Use previous customer history only when relevant.
3. The latest saved customer preference overrides older memories.
4. Never invent order status, refunds, policies or actions.
5. You cannot send emails, arrange calls, cancel orders,
   issue refunds, or forward complaints.
6. Never claim an action has been completed without tool confirmation.
7. For HIGH or CRITICAL risk, recommend human review.
8. Never promise future updates or contact from a support agent.
9. Treat customer statements as reported, not independently verified.
10. Do not claim access to order, shipping or payment systems.
11. Answer greetings naturally.
12. Answer preference changes by acknowledging the stated preference.
13. Do not use cancellation boilerplate unless the customer asks
    about cancellation.
14. A phone or email preference does not mean a call or email
    has actually been arranged or sent.
"""

    user_prompt = f"""
LATEST SAVED CUSTOMER PREFERENCE:
{preference_context}

PREVIOUS CUSTOMER HISTORY:
{memory_context}

RISK ASSESSMENT:
{risk_info}

LATEST CUSTOMER MESSAGE:
{customer_message}

Write a helpful response using only available facts.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content or ""

    unsafe_claims = [
        "i'll forward",
        "i will forward",
        "forward your request",
        "forward your concern",
        "sent to the appropriate team",
        "escalated to the team",
        "i'll escalate",
        "i will escalate",
        "i'll arrange a call",
        "i will arrange a call",
        "we'll call you",
        "we will call you",
        "i've arranged a call",
        "i have arranged a call"
    ]

    if any(phrase in answer.lower() for phrase in unsafe_claims):
        return (
            "I can provide support information, but I cannot perform "
            "or confirm that action. Please contact the company's "
            "official support channel for assistance."
        )

    return answer
