from datetime import date, datetime
from uuid import UUID

from fastapi import (
    FastAPI, HTTPException, Depends, Query
)

from pydantic import BaseModel, Field, ConfigDict

from sqlalchemy.orm import Session

from sqlalchemy.exc import (
    OperationalError,
    IntegrityError,
    SQLAlchemyError
)

from backend.app.database import get_db

from backend.app.modules.insurance_claims.claim_workflow import (
    process_claim,
    process_status_update,
    ClaimNotFoundError,
    InvalidClaimTransitionError
)

from backend.app.modules.insurance_claims.claim_repository import (
    get_all_claims,
    get_claim_by_id
)

from backend.app.modules.insurance_claims.audit_repository import (
    get_claim_history
)

from backend.app.modules.insurance_claims.claim_state import (
    ClaimStatus
)


app = FastAPI(
    title="FinOps AI",
    description="AI-powered financial operations platform",
    version="1.0.0"
)


class ClaimRequest(BaseModel):

    customer_name: str = Field(max_length=100)
    policy_number: str = Field(max_length=50)
    incident_description: str
    incident_date: date


class ClaimResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    claim_id: UUID
    customer_name: str
    policy_number: str
    incident_description: str
    incident_date: date
    status: str
    created_at: datetime


class ClaimStatusRequest(BaseModel):

    new_status: ClaimStatus

    reason: str = Field(
        min_length=1,
        max_length=500
    )


class ClaimStatusResponse(BaseModel):

    claim_id: UUID
    previous_status: ClaimStatus
    new_status: ClaimStatus
    request_id: UUID


class AuditLogResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    audit_id: UUID
    claim_id: UUID
    previous_status: str | None
    new_status: str
    performed_by: str
    reason: str
    request_id: UUID
    created_at: datetime


@app.get("/")
def home():

    return {
        "message": "Welcome to FinOps AI",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():

    return {"status": "healthy"}


@app.post("/claims", status_code=201)
def submit_claim(
    claim_data: ClaimRequest,
    db: Session = Depends(get_db)
):

    try:

        return process_claim(
            db=db,
            customer_name=claim_data.customer_name,
            policy_number=claim_data.policy_number,
            incident_description=claim_data.incident_description,
            incident_date=claim_data.incident_date
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Claim conflicts with database constraints"
        )

    except OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database operation unavailable. Please try again later."
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="An internal database error occurred"
        )


@app.get(
    "/claims",
    response_model=list[ClaimResponse]
)
def list_claims(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    try:

        return get_all_claims(
            db, limit, offset
        )

    except OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="An internal database error occurred"
        )


@app.get(
    "/claims/{claim_id}",
    response_model=ClaimResponse
)
def retrieve_claim(
    claim_id: UUID,
    db: Session = Depends(get_db)
):

    try:

        claim = get_claim_by_id(
            db, claim_id
        )

        if claim is None:
            raise HTTPException(
                status_code=404,
                detail="Claim not found"
            )

        return claim

    except OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="An internal database error occurred"
        )


@app.patch(
    "/claims/{claim_id}/status",
    response_model=ClaimStatusResponse
)
def change_claim_status(
    claim_id: UUID,
    status_data: ClaimStatusRequest,
    db: Session = Depends(get_db)
):

    try:

        return process_status_update(
            db=db,
            claim_id=claim_id,
            new_status=status_data.new_status.value,
            reason=status_data.reason
        )

    except ClaimNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except InvalidClaimTransitionError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Status update conflicts with database constraints"
        )

    except OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="An internal database error occurred"
        )


@app.get(
    "/claims/{claim_id}/history",
    response_model=list[AuditLogResponse]
)
def retrieve_claim_history(
    claim_id: UUID,
    db: Session = Depends(get_db)
):

    try:

        claim = get_claim_by_id(
            db, claim_id
        )

        if claim is None:
            raise HTTPException(
                status_code=404,
                detail="Claim not found"
            )

        return get_claim_history(
            db, claim_id
        )

    except OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="An internal database error occurred"
        )