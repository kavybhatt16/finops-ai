from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Claim


def save_claim(
    db: Session,
    claim_data: dict
) -> Claim:

    claim = Claim(
        claim_id=UUID(claim_data["claim_id"]),
        customer_name=claim_data["customer_name"],
        policy_number=claim_data["policy_number"],
        incident_description=claim_data["incident_description"],
        incident_date=date.fromisoformat(
            claim_data["incident_date"]
        ),
        status=claim_data["status"]
    )

    db.add(claim)
    db.flush()

    return claim


def get_all_claims(
    db: Session,
    limit: int = 20,
    offset: int = 0
) -> list[Claim]:

    statement = (
        select(Claim)
        .order_by(Claim.created_at.desc(), Claim.claim_id)
        .limit(limit)
        .offset(offset)
    )

    return list(db.scalars(statement).all())


def get_claim_by_id(
    db: Session,
    claim_id: UUID
) -> Claim | None:

    return db.get(Claim, claim_id)


def get_claim_for_update(
    db: Session,
    claim_id: UUID
) -> Claim | None:

    statement = (
        select(Claim)
        .where(Claim.claim_id == claim_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalars(statement).one_or_none()


def update_claim_status(
    db: Session,
    claim: Claim,
    new_status: str
) -> Claim:

    claim.status = new_status

    db.flush()

    return claim