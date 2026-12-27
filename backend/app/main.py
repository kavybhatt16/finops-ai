from datetime import date, datetime
from uuid import UUID

from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy.orm import Session
from sqlalchemy.exc import (
    OperationalError,
    IntegrityError,
    SQLAlchemyError
)

from backend.app.database import get_db

from backend.app.modules.insurance_claims.claim_workflow import (
    process_claim
)

from backend.app.modules.insurance_claims.claim_repository import (
    get_all_claims,
    get_claim_by_id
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


@app.get("/claims", response_model=list[ClaimResponse])
def list_claims(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    try:
        return get_all_claims(db, limit, offset)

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


@app.get("/claims/{claim_id}", response_model=ClaimResponse)
def retrieve_claim(
    claim_id: UUID,
    db: Session = Depends(get_db)
):
    try:
        claim = get_claim_by_id(db, claim_id)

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