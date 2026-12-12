
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to FinOps AI"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_submit_claim_successfully():
    response = client.post(
        "/claims",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "MOTOR-2026-001",
            "incident_description": "Front bumper damaged",
            "incident_date": "2026-12-05"
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "SUBMITTED"
    assert "claim_id" in response.json()


def test_submit_claim_with_empty_policy():
    response = client.post(
        "/claims",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "",
            "incident_description": "Front bumper damaged",
            "incident_date": "2026-12-05"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Policy number is required"


def test_submit_claim_with_invalid_date():
    response = client.post(
        "/claims",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "MOTOR-2026-001",
            "incident_description": "Front bumper damaged",
            "incident_date": "invalid-date"
        }
    )

    assert response.status_code == 422
