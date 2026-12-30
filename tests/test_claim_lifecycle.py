from datetime import date, timedelta
from uuid import uuid4

import pytest

from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError

from backend.app.modules.insurance_claims import claim_workflow


def submit_test_claim(client):

    response = client.post(
        "/claims",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "MOTOR-2026-001",
            "incident_description": "Test vehicle damage",
            "incident_date": (
                date.today() - timedelta(days=5)
            ).isoformat()
        }
    )

    assert response.status_code == 201

    return response.json()["claim_id"]


def change_status(client, claim_id, status):

    return client.patch(
        f"/claims/{claim_id}/status",
        json={
            "new_status": status,
            "reason": "Automated test assessment"
        }
    )


def test_initial_audit_record(client):

    claim_id = submit_test_claim(client)

    response = client.get(
        f"/claims/{claim_id}/history"
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 1
    assert history[0]["previous_status"] is None
    assert history[0]["new_status"] == "SUBMITTED"


def test_valid_status_transition(client):

    claim_id = submit_test_claim(client)

    response = change_status(
        client, claim_id, "UNDER_REVIEW"
    )

    assert response.status_code == 200
    assert response.json()["new_status"] == "UNDER_REVIEW"

    claim = client.get(f"/claims/{claim_id}")

    assert claim.json()["status"] == "UNDER_REVIEW"


def test_direct_approval_blocked(client):

    claim_id = submit_test_claim(client)

    response = change_status(
        client, claim_id, "APPROVED"
    )

    assert response.status_code == 409

    claim = client.get(f"/claims/{claim_id}")

    assert claim.json()["status"] == "SUBMITTED"

    history = client.get(
        f"/claims/{claim_id}/history"
    )

    assert len(history.json()) == 1


def test_terminal_status_protected(client):

    claim_id = submit_test_claim(client)

    assert change_status(
        client, claim_id, "UNDER_REVIEW"
    ).status_code == 200

    assert change_status(
        client, claim_id, "APPROVED"
    ).status_code == 200

    response = change_status(
        client, claim_id, "REJECTED"
    )

    assert response.status_code == 409

    claim = client.get(f"/claims/{claim_id}")

    assert claim.json()["status"] == "APPROVED"


def test_additional_information_workflow(client):

    claim_id = submit_test_claim(client)

    for status in [
        "UNDER_REVIEW",
        "NEEDS_INFO",
        "UNDER_REVIEW",
        "APPROVED"
    ]:

        response = change_status(
            client, claim_id, status
        )

        assert response.status_code == 200


def test_unknown_status(client):

    claim_id = submit_test_claim(client)

    response = change_status(
        client, claim_id, "INVALID_STATUS"
    )

    assert response.status_code == 422


def test_status_update_missing_claim(client):

    response = change_status(
        client, str(uuid4()), "UNDER_REVIEW"
    )

    assert response.status_code == 404


def test_empty_reason(client):

    claim_id = submit_test_claim(client)

    response = client.patch(
        f"/claims/{claim_id}/status",
        json={
            "new_status": "UNDER_REVIEW",
            "reason": ""
        }
    )

    assert response.status_code == 422


def test_whitespace_reason(client):

    claim_id = submit_test_claim(client)

    response = client.patch(
        f"/claims/{claim_id}/status",
        json={
            "new_status": "UNDER_REVIEW",
            "reason": "   "
        }
    )

    assert response.status_code == 400


def test_complete_audit_history(client):

    claim_id = submit_test_claim(client)

    assert change_status(
        client, claim_id, "UNDER_REVIEW"
    ).status_code == 200

    approved = change_status(
        client, claim_id, "APPROVED"
    )

    assert approved.status_code == 200

    response = client.get(
        f"/claims/{claim_id}/history"
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 3

    transitions = {
        (record["previous_status"], record["new_status"])
        for record in history
    }

    assert transitions == {
        (None, "SUBMITTED"),
        ("SUBMITTED", "UNDER_REVIEW"),
        ("UNDER_REVIEW", "APPROVED")
    }

    approval_record = next(
        record for record in history
        if record["new_status"] == "APPROVED"
    )

    assert approval_record["request_id"] == (
        approved.json()["request_id"]
    )


def test_audit_failure_rolls_back_status(
    client, monkeypatch
):

    claim_id = submit_test_claim(client)

    assert change_status(
        client, claim_id, "UNDER_REVIEW"
    ).status_code == 200

    original_audit = claim_workflow.create_audit_log

    def simulate_audit_failure(*args, **kwargs):

        original_audit(*args, **kwargs)

        raise OperationalError(
            "Simulated audit failure",
            {},
            Exception("Database unavailable")
        )

    monkeypatch.setattr(
        claim_workflow,
        "create_audit_log",
        simulate_audit_failure
    )

    response = change_status(
        client, claim_id, "APPROVED"
    )

    assert response.status_code == 503

    claim = client.get(f"/claims/{claim_id}")

    assert claim.json()["status"] == "UNDER_REVIEW"

    history = client.get(
        f"/claims/{claim_id}/history"
    )

    assert len(history.json()) == 2


def test_initial_audit_failure_rolls_back_claim(
    client, monkeypatch
):

    before = client.get("/claims").json()

    original_audit = claim_workflow.create_audit_log

    def simulate_audit_failure(*args, **kwargs):

        original_audit(*args, **kwargs)

        raise OperationalError(
            "Simulated audit failure",
            {},
            Exception("Database unavailable")
        )

    monkeypatch.setattr(
        claim_workflow,
        "create_audit_log",
        simulate_audit_failure
    )

    response = client.post(
        "/claims",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "MOTOR-2026-001",
            "incident_description": "Audit failure test",
            "incident_date": (
                date.today() - timedelta(days=5)
            ).isoformat()
        }
    )

    assert response.status_code == 503

    after = client.get("/claims").json()

    assert after == before


def test_audit_update_permission_denied(test_engine):

    with test_engine.connect() as connection:

        with pytest.raises(ProgrammingError) as error:

            connection.execute(
                text(
                    "UPDATE claim_audit_logs "
                    "SET reason = 'Modified' "
                    "WHERE FALSE"
                )
            )

        assert error.value.orig.sqlstate == "42501"


def test_audit_delete_permission_denied(test_engine):

    with test_engine.connect() as connection:

        with pytest.raises(ProgrammingError) as error:

            connection.execute(
                text(
                    "DELETE FROM claim_audit_logs "
                    "WHERE FALSE"
                )
            )

        assert error.value.orig.sqlstate == "42501"