from datetime import date

from sqlalchemy.orm import Session

from backend.app.modules.insurance_claims.claim_service import (
    create_claim
)

from backend.app.modules.insurance_claims.policy_service import (
    validate_policy,
    determine_claim_status
)

from backend.app.modules.insurance_claims.claim_repository import (
    save_claim
)


def process_claim(
    db: Session,
    customer_name: str,
    policy_number: str,
    incident_description: str,
    incident_date: date
) -> dict:

    try:
        claim_data = create_claim(
            customer_name=customer_name,
            policy_number=policy_number,
            incident_description=incident_description,
            incident_date=incident_date.isoformat()
        )

        policy = validate_policy(
            db,
            claim_data["policy_number"],
            claim_data["customer_name"],
            incident_date
        )

        claim_data["status"] = determine_claim_status(
            policy,
            incident_date
        )

        save_claim(db, claim_data)

        db.commit()

        return claim_data

    except Exception:
        db.rollback()
        raise