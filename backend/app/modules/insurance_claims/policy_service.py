from datetime import date

from sqlalchemy.orm import Session

from backend.app.models import Policy


def validate_policy(
    db: Session,
    policy_number: str,
    customer_name: str,
    incident_date: date
) -> Policy:

    policy = db.get(Policy, policy_number.strip())

    if policy is None:
        raise ValueError("Policy not found")

    if policy.customer_name.strip().casefold() != customer_name.strip().casefold():
        raise ValueError("Customer name does not match policy")

    if incident_date > date.today():
        raise ValueError("Incident date cannot be in the future")

    if not (
        policy.coverage_start_date
        <= incident_date
        <= policy.coverage_end_date
    ):
        raise ValueError("Incident outside policy coverage period")

    return policy


def determine_claim_status(
    policy: Policy,
    incident_date: date
) -> str:

    reporting_delay = (date.today() - incident_date).days

    if reporting_delay > policy.claim_reporting_days:
        return "UNDER_REVIEW"

    return "SUBMITTED"