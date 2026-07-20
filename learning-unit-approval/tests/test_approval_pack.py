from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def get_sample_input():
    return {
        "book_title": "Introduction to Agentic AI",
        "source_file_name": "agentic_ai_learning_units.xlsx",
        "include_warning_units": False,
        "learning_units": [
            {
                "unit_id": "LU-001",
                "title": "Explain Agentic AI",
                "concept": "Agentic AI",
                "level": "K2",
                "outcome": (
                    "Explain what Agentic AI means and how it differs "
                    "from normal GenAI."
                ),
                "estimated_minutes": 15,
                "status": "ready",
                "severity": "pass",
                "quality_score": 90,
            },
            {
                "unit_id": "LU-002",
                "title": "Configure Agent Memory",
                "concept": "Agent Memory",
                "level": "K3",
                "outcome": (
                    "Configure memory for a simple multi-step "
                    "agent workflow."
                ),
                "estimated_minutes": 20,
                "status": "needs_review",
                "severity": "warning",
                "quality_score": 72,
            },
            {
                "unit_id": "LU-003",
                "title": "Build an Agent Workflow",
                "concept": "Agent Workflow",
                "level": "K3",
                "outcome": (
                    "Build a basic agent workflow with multiple "
                    "processing steps."
                ),
                "estimated_minutes": 20,
                "status": "not_ready",
                "severity": "error",
                "quality_score": 40,
            },
        ],
    }


def test_generate_approval_pack_returns_success():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    assert response.status_code == 200


def test_ready_pass_unit_is_approved():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    data = response.json()

    assert len(data["approved_units"]) == 1
    assert data["approved_units"][0]["unit_id"] == "LU-001"
    assert data["approved_units"][0]["status"] == "ready"
    assert data["approved_units"][0]["severity"] == "pass"


def test_warning_unit_is_separated():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    data = response.json()

    assert len(data["warning_units"]) == 1
    assert data["warning_units"][0]["unit_id"] == "LU-002"
    assert data["warning_units"][0]["severity"] == "warning"


def test_error_unit_is_rejected():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    data = response.json()

    assert len(data["rejected_units"]) == 1
    assert data["rejected_units"][0]["unit_id"] == "LU-003"
    assert data["rejected_units"][0]["severity"] == "error"


def test_warning_unit_is_approved_when_included():
    payload = get_sample_input()
    payload["include_warning_units"] = True

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    data = response.json()

    approved_ids = [
        unit["unit_id"]
        for unit in data["approved_units"]
    ]

    assert response.status_code == 200
    assert "LU-001" in approved_ids
    assert "LU-002" in approved_ids
    assert data["warning_units"] == []
    assert len(data["approved_units"]) == 2


def test_manifest_contains_correct_counts():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    manifest = response.json()["import_manifest"]

    assert manifest["total_units"] == 3
    assert manifest["approved_count"] == 1
    assert manifest["warning_count"] == 1
    assert manifest["rejected_count"] == 1


def test_manifest_contains_package_information():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    manifest = response.json()["import_manifest"]

    assert manifest["book_title"] == "Introduction to Agentic AI"
    assert (
        manifest["source_file_name"]
        == "agentic_ai_learning_units.xlsx"
    )
    assert manifest["package_version"] == "1.0"


def test_generated_at_is_created():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    generated_at = response.json()["import_manifest"]["generated_at"]

    assert isinstance(generated_at, str)
    assert generated_at != ""
    assert generated_at.endswith("Z")


def test_checksum_is_generated():
    response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    checksum = response.json()["import_manifest"]["checksum"]

    assert isinstance(checksum, str)
    assert len(checksum) == 64


def test_checksum_is_same_for_same_input():
    first_response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    second_response = client.post(
        "/generate-approval-pack",
        json=get_sample_input(),
    )

    first_checksum = (
        first_response.json()["import_manifest"]["checksum"]
    )

    second_checksum = (
        second_response.json()["import_manifest"]["checksum"]
    )

    assert first_checksum == second_checksum


def test_empty_learning_units_returns_error():
    payload = get_sample_input()
    payload["learning_units"] = []

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "learning_units cannot be empty"
    )


def test_missing_learning_units_returns_error():
    payload = get_sample_input()
    del payload["learning_units"]

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "learning_units is required"
    )


def test_learning_units_must_be_list():
    payload = get_sample_input()
    payload["learning_units"] = "invalid"

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "learning_units must be a list"
    )


def test_include_warning_units_must_be_boolean():
    payload = get_sample_input()
    payload["include_warning_units"] = "true"

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "include_warning_units must be true or false"
    )


def test_unknown_status_is_rejected():
    payload = get_sample_input()

    payload["learning_units"] = [
        {
            "unit_id": "LU-004",
            "title": "Unknown Unit",
            "concept": "Unknown Concept",
            "level": "K2",
            "outcome": "Explain an unknown concept using an example.",
            "estimated_minutes": 15,
            "status": "pending",
            "severity": "pass",
            "quality_score": 60,
        }
    ]

    response = client.post(
        "/generate-approval-pack",
        json=payload,
    )

    data = response.json()

    assert response.status_code == 200
    assert data["approved_units"] == []
    assert data["warning_units"] == []
    assert len(data["rejected_units"]) == 1
    assert data["rejected_units"][0]["unit_id"] == "LU-004"