
from datetime import date
from uuid import uuid4


def create_claim(
    customer_name: str,
    policy_number: str,
    incident_description: str,
    incident_date: str
) -> dict:

    # Validate customer information
    if not customer_name.strip():
        raise ValueError("Customer name is required")

    if not policy_number.strip():
        raise ValueError("Policy number is required")

    if not incident_description.strip():
        raise ValueError("Incident description is required")

    # Validate incident date
    try:
        parsed_date = date.fromisoformat(incident_date)
    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD format")

    if parsed_date > date.today():
        raise ValueError("Incident date cannot be in the future")

    # Generate claim record
    claim = {
        "claim_id": str(uuid4()),
        "customer_name": customer_name.strip(),
        "policy_number": policy_number.strip(),
        "incident_description": incident_description.strip(),
        "incident_date": incident_date,
        "status": "SUBMITTED"
    }

    return claim
