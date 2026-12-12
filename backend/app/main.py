
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.app.modules.insurance_claims.claim_service import create_claim


app = FastAPI(
    title="FinOps AI",
    description="AI-powered financial operations platform",
    version="1.0.0"
)


# Define the structure of incoming claim data
class ClaimRequest(BaseModel):
    customer_name: str
    policy_number: str
    incident_description: str
    incident_date: date


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to FinOps AI",
        "status": "Application is running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Submit a new insurance claim
@app.post("/claims", status_code=201)
def submit_claim(claim_data: ClaimRequest):

    try:
        claim = create_claim(
            customer_name=claim_data.customer_name,
            policy_number=claim_data.policy_number,
            incident_description=claim_data.incident_description,
            incident_date=claim_data.incident_date.isoformat()
        )

        return claim

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
