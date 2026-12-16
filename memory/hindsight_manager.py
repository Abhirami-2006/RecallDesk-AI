import os
import re
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv(override=True)

API_URL = os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.ai")
API_KEY = os.getenv("HINDSIGHT_API_KEY")
BASE_BANK_ID = os.getenv("HINDSIGHT_BANK_ID", "recalldesk-customers")


def get_hindsight_client():
    if not API_KEY:
        raise ValueError("HINDSIGHT_API_KEY is missing from .env")
    return Hindsight(base_url=API_URL, api_key=API_KEY)


def get_customer_bank_id(customer_id):
    customer_id = str(customer_id)
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", customer_id):
        raise ValueError("Invalid customer ID")
    return f"{BASE_BANK_ID}-{customer_id}"


def ensure_customer_bank(client, customer_id):
    bank_id = get_customer_bank_id(customer_id)
    try:
        client.create_bank(
            bank_id=bank_id,
            name=f"RecallDesk Memory - {customer_id}",
            mission=f"Store support history only for customer {customer_id}."
        )
    except Exception as error:
        message = str(error).lower()
        if not any(term in message for term in ("already exists", "409", "conflict")):
            raise
    return bank_id


def setup_memory_bank():
    client = get_hindsight_client()
    try:
        return client.create_bank(
            bank_id=BASE_BANK_ID,
            name="RecallDesk Customer Memory",
            mission="RecallDesk customer memory system."
        )
    finally:
        client.close()


def store_customer_memory(customer_id, conversation):
    client = get_hindsight_client()
    try:
        bank_id = ensure_customer_bank(client, customer_id)
        return client.retain(
            bank_id=bank_id,
            content=conversation,
            context=f"Memory belonging only to customer {customer_id}",
            metadata={"customer_id": str(customer_id)}
        )
    finally:
        client.close()


def recall_customer_memory(customer_id, query):
    client = get_hindsight_client()
    try:
        bank_id = ensure_customer_bank(client, customer_id)
        return client.recall(bank_id=bank_id, query=query)
    finally:
        client.close()
