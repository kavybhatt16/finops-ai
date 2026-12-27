from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Claim


def save_claim(db: Session, claim_data: dict) -> Claim:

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