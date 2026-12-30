from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import ClaimAuditLog


def create_audit_log(
    db: Session,
    claim_id: UUID,
    previous_status: str | None,
    new_status: str,
    performed_by: str,
    reason: str,
    request_id: UUID
) -> ClaimAuditLog:

    audit_log = ClaimAuditLog(
        audit_id=uuid4(),
        claim_id=claim_id,
        previous_status=previous_status,
        new_status=new_status,
        performed_by=performed_by,
        reason=reason,
        request_id=request_id
    )

    db.add(audit_log)
    db.flush()

    return audit_log


def get_claim_history(
    db: Session,
    claim_id: UUID
) -> list[ClaimAuditLog]:

    statement = (
        select(ClaimAuditLog)
        .where(ClaimAuditLog.claim_id == claim_id)
        .order_by(
            ClaimAuditLog.created_at.asc(),
            ClaimAuditLog.audit_id.asc()
        )
    )

    return list(db.scalars(statement).all())