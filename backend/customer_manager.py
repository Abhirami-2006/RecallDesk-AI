import re

SAMPLE_CUSTOMERS = {
    "demo-customer-001": {
        "name": "Alex Morgan",
        "segment": "Returning customer"
    },
    "demo-customer-002": {
        "name": "Jamie Taylor",
        "segment": "New customer"
    }
}

def get_sample_customers():
    return SAMPLE_CUSTOMERS

def validate_customer_id(customer_id):
    return bool(
        customer_id and
        re.fullmatch(r"[A-Za-z0-9_-]{3,64}", customer_id)
    )
