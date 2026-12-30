from datetime import date, datetime
from uuid import UUID

from sqlalchemy import (
    String, Text, Date, DateTime,
    Boolean, ForeignKey, Uuid, func, text,
    Integer, CheckConstraint, Index
)

from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column
)


class Base(DeclarativeBase):
    pass


class Policy(Base):
    __tablename__ = "policies"

    __table_args__ = (
        CheckConstraint(
            "coverage_end_date >= coverage_start_date",
            name="valid_coverage_period"
        ),
        CheckConstraint(
            "claim_reporting_days > 0",
            name="valid_reporting_days"
        ),
    )

    policy_number: Mapped[str] = mapped_column(
        String(50), primary_key=True
    )

    customer_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    policy_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False,
        server_default=text("TRUE")
    )

    coverage_start_date: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    coverage_end_date: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    claim_reporting_days: Mapped[int] = mapped_column(
        Integer, nullable=False
    )


class Claim(Base):
    __tablename__ = "claims"

    __table_args__ = (
        CheckConstraint(
            "status IN ('SUBMITTED', 'UNDER_REVIEW', "
            "'NEEDS_INFO', 'APPROVED', 'REJECTED')",
            name="valid_claim_status"
        ),
    )

    claim_id: Mapped[UUID] = mapped_column(
        Uuid, primary_key=True
    )

    customer_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    policy_number: Mapped[str] = mapped_column(
        String(50),
        ForeignKey(
            "policies.policy_number",
            name="fk_claim_policy"
        ),
        nullable=False
    )

    incident_description: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    incident_date: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False,
        server_default=text("'SUBMITTED'")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )


class ClaimAuditLog(Base):
    __tablename__ = "claim_audit_logs"

    __table_args__ = (
        Index(
            "idx_audit_claim_history",
            "claim_id",
            "created_at"
        ),
    )

    audit_id: Mapped[UUID] = mapped_column(
        Uuid, primary_key=True
    )

    claim_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "claims.claim_id",
            name="fk_audit_claim",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    previous_status: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    new_status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    performed_by: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    reason: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    request_id: Mapped[UUID] = mapped_column(
        Uuid, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )