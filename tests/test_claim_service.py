
import pytest

from backend.app.modules.insurance_claims.claim_service import create_claim


def test_create_claim_successfully():
    claim = create_claim(
        customer_name="Rahul Sharma",
        policy_number="MOTOR-2026-001",
        incident_description="Front bumper damaged",
        incident_date="2026-12-05"
    )

    assert claim["customer_name"] == "Rahul Sharma"
    assert claim["policy_number"] == "MOTOR-2026-001"
    assert claim["status"] == "SUBMITTED"
    assert "claim_id" in claim


def test_empty_policy_number():
    with pytest.raises(ValueError, match="Policy number is required"):
        create_claim(
            customer_name="Rahul Sharma",
            policy_number="",
            incident_description="Front bumper damaged",
            incident_date="2026-12-05"
        )


def test_invalid_incident_date():
    with pytest.raises(ValueError, match="Date must be in YYYY-MM-DD format"):
        create_claim(
            customer_name="Rahul Sharma",
            policy_number="MOTOR-2026-001",
            incident_description="Front bumper damaged",
            incident_date="invalid-date"
        )


def test_future_incident_date():
    with pytest.raises(ValueError, match="Incident date cannot be in the future"):
        create_claim(
            customer_name="Rahul Sharma",
            policy_number="MOTOR-2026-001",
            incident_description="Front bumper damaged",
            incident_date="2099-01-01"
        )
