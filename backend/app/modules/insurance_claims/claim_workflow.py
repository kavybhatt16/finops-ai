from datetime import date
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from backend.app.modules.insurance_claims.claim_service import (
    create_claim
)

from backend.app.modules.insurance_claims.policy_service import (
    validate_policy,
    determine_claim_status
)

from backend.app.modules.insurance_claims.claim_repository import (
    save_claim,
    get_claim_for_update,
    update_claim_status
)

from backend.app.modules.insurance_claims.audit_repository import (
    create_audit_log
)

from backend.app.modules.insurance_claims.claim_state import (
    validate_transition
)


class ClaimNotFoundError(Exception):
    pass


class InvalidClaimTransitionError(Exception):
    pass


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

        claim = save_claim(db, claim_data)

        create_audit_log(
            db=db,
            claim_id=claim.claim_id,
            previous_status=None,
            new_status=claim.status,
            performed_by="local-prototype",
            reason="Initial claim submission",
            request_id=uuid4()
        )

        db.commit()

        return claim_data

    except Exception:
        db.rollback()
        raise


def process_status_update(
    db: Session,
    claim_id: UUID,
    new_status: str,
    reason: str
) -> dict:

    try:
        reason = reason.strip()

        if not reason:
            raise ValueError("Reason is required")

        if len(reason) > 500:
            raise ValueError(
                "Reason cannot exceed 500 characters"
            )

        claim = get_claim_for_update(
            db,
            claim_id
        )

        if claim is None:
            raise ClaimNotFoundError(
                "Claim not found"
            )

        previous_status = claim.status

        try:
            validate_transition(
                previous_status,
                new_status
            )

        except ValueError as error:
            raise InvalidClaimTransitionError(
                str(error)
            ) from error

        request_id = uuid4()

        update_claim_status(
            db,
            claim,
            new_status
        )

        create_audit_log(
            db=db,
            claim_id=claim_id,
            previous_status=previous_status,
            new_status=new_status,
            performed_by="local-prototype",
            reason=reason,
            request_id=request_id
        )

        result = {
            "claim_id": str(claim_id),
            "previous_status": previous_status,
            "new_status": new_status,
            "request_id": str(request_id)
        }

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise