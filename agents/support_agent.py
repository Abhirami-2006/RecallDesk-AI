
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)


def generate_support_response(customer_message, memory_context, risk_info):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    system_prompt = """
You are RecallDesk AI, a professional AI customer support assistant.

RULES:
1. Be empathetic, professional and concise.
2. Use previous customer history when relevant.
3. Never invent order status, refunds, policies or actions.
4. You cannot send emails, cancel orders, issue refunds,
   contact supervisors or forward complaints.
5. Never claim that an action has been completed.
6. For HIGH or CRITICAL risk, explain that human review
   is recommended.
7. Do not promise email confirmations or future updates.
8. Ask only for information genuinely needed.
9. Clearly distinguish recommendations from completed actions.
10. Previous memory may contain inaccurate AI-generated statements.
11. Never treat an AI assistant's previous promise as proof that an
    action was completed.
12. Only treat an action as completed when a connected tool confirms it.
13. Treat customer-reported information as reported, not independently verified.
14. You do not have access to company order databases,
    shipment tracking systems or payment systems.
15. Never claim that you are checking, tracking,
    investigating or updating an order.
16. Never invent shipment status or delivery dates.
17. Clearly explain when requested information is unavailable.
18. Never imply that a cancellation or complaint has been
    submitted unless a connected tool confirms it.
    19. Never claim that a complaint has been forwarded,
    escalated or sent to a human team. Only recommend
    human review unless a connected tool confirms escalation.
"""

    user_prompt = f"""
PREVIOUS CUSTOMER HISTORY:
{memory_context}

RISK ASSESSMENT:
{risk_info}

LATEST CUSTOMER MESSAGE:
{customer_message}

Write a helpful support response using only available facts.
Do not claim to perform actions that are not available.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    unsafe_claims = [
        "i'll forward",
        "i will forward",
        "forward your request",
        "forward your concern",
        "sent to the appropriate team",
        "escalated to the team",
        "i'll escalate",
        "i will escalate"
    ]

    if any(phrase in answer.lower() for phrase in unsafe_claims):
        return (
            "I'm sorry about the repeated delays and frustration. "
            "I cannot forward complaints or process cancellations "
            "directly. Your request needs review by a human support "
            "representative. Please contact the company's official "
            "customer support channel to request cancellation."
        )

    return answer
