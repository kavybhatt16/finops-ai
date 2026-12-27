from datetime import date, timedelta
from uuid import uuid4


def claim_payload(days_ago=5):
    return {
        "customer_name": "Rahul Sharma",
        "policy_number": "MOTOR-2026-001",
        "incident_description": "Test vehicle damage",
        "incident_date": (
            date.today() - timedelta(days=days_ago)
        ).isoformat()
    }


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to FinOps AI"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_submit_claim_successfully(client):
    response = client.post(
        "/claims",
        json=claim_payload()
    )

    assert response.status_code == 201
    assert response.json()["status"] == "SUBMITTED"
    assert "claim_id" in response.json()


def test_submit_claim_with_empty_policy(client):
    payload = claim_payload()
    payload["policy_number"] = ""

    response = client.post("/claims", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Policy number is required"


def test_submit_claim_with_invalid_date(client):
    payload = claim_payload()
    payload["incident_date"] = "invalid-date"

    response = client.post("/claims", json=payload)

    assert response.status_code == 422


def test_policy_not_found(client):
    payload = claim_payload()
    payload["policy_number"] = "INVALID-POLICY"

    response = client.post("/claims", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Policy not found"


def test_customer_name_mismatch(client):
    payload = claim_payload()
    payload["customer_name"] = "Wrong Customer"

    response = client.post("/claims", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Customer name does not match policy"


def test_incident_outside_coverage(client):
    response = client.post(
        "/claims",
        json=claim_payload(days_ago=500)
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Incident outside policy coverage period"


def test_late_claim_submission(client):
    response = client.post(
        "/claims",
        json=claim_payload(days_ago=45)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "UNDER_REVIEW"


def test_retrieve_claim(client):
    submitted = client.post(
        "/claims",
        json=claim_payload()
    )

    assert submitted.status_code == 201

    claim_id = submitted.json()["claim_id"]

    response = client.get(f"/claims/{claim_id}")

    assert response.status_code == 200
    assert response.json()["claim_id"] == claim_id


def test_list_claims(client):
    submitted = client.post(
        "/claims",
        json=claim_payload()
    )

    assert submitted.status_code == 201

    claim_id = submitted.json()["claim_id"]

    response = client.get("/claims")

    assert response.status_code == 200
    assert any(
        claim["claim_id"] == claim_id
        for claim in response.json()
    )


def test_claim_not_found(client):
    response = client.get(f"/claims/{uuid4()}")

    assert response.status_code == 404


def test_invalid_claim_id(client):
    response = client.get("/claims/invalid-id")

    assert response.status_code == 422


def test_claim_pagination(client):
    for _ in range(3):
        response = client.post(
            "/claims",
            json=claim_payload()
        )

        assert response.status_code == 201

    response = client.get("/claims?limit=1&offset=0")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_invalid_pagination(client):
    response = client.get("/claims?limit=101")

    assert response.status_code == 422


def test_database_failure_rollback(client, monkeypatch):
    from sqlalchemy.exc import OperationalError

    from backend.app.modules.insurance_claims import (
        claim_workflow
    )

    original_save_claim = claim_workflow.save_claim

    before = client.get("/claims")
    assert before.status_code == 200

    def simulate_failure(db, claim_data):
        original_save_claim(db, claim_data)

        raise OperationalError(
            "Simulated database failure",
            {},
            Exception("Database unavailable")
        )

    monkeypatch.setattr(
        claim_workflow,
        "save_claim",
        simulate_failure
    )

    response = client.post(
        "/claims",
        json=claim_payload()
    )

    assert response.status_code == 503

    after = client.get("/claims")

    assert after.status_code == 200
    assert after.json() == before.json()