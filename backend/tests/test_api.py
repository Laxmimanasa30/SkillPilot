"""End-to-end smoke tests for the public API contract."""
from __future__ import annotations

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

JD = (
    "AI Engineer wanted. Required: Python, LLMs / GenAI, RAG, embeddings, "
    "vector databases, FastAPI, Docker. Nice to have: AWS, MLOps."
)
RESUME = (
    "Software engineer with 3 years of Python and FastAPI. Built a small RAG "
    "prototype using OpenAI APIs and embeddings stored in NumPy. "
    "Pytest suites with high coverage. Some Docker."
)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["skill_count"] > 0
    assert body["resource_count"] > 0


def test_samples_endpoint() -> None:
    response = client.get("/api/samples")
    assert response.status_code == 200
    samples = response.json()
    assert isinstance(samples, list)
    assert samples and "job_description" in samples[0]


def test_full_assessment_lifecycle() -> None:
    create = client.post(
        "/api/assessments",
        json={
            "job_description": JD,
            "resume": RESUME,
            "experience_level": "mid",
            "target_role": "AI Engineer",
        },
    )
    assert create.status_code == 201
    body = create.json()
    session = body["session"]
    questions = body["next_questions"]
    assert "id" in session
    assert isinstance(questions, list)

    # Submit answers for at most 2 questions.
    answers = [
        {"question_id": q["id"], "answer": "Production RAG over 200k docs with reranking."}
        for q in questions[:2]
    ]
    if answers:
        followup = client.post(
            "/api/assessments/answers",
            json={"session_id": session["id"], "answers": answers},
        )
        assert followup.status_code == 200
        updated = followup.json()["session"]
        answered = [q for q in updated["questions"] if q["answered"]]
        assert len(answered) == len(answers)

    # Build the plan.
    plan_resp = client.post(
        "/api/assessments/plan",
        json={"session_id": session["id"], "horizon_days": 14, "weekly_hours_target": 8},
    )
    assert plan_resp.status_code == 200
    plan = plan_resp.json()["plan"]
    assert plan["milestones"]
    assert plan["total_hours"] > 0

    # Export JSON + PDF.
    json_export = client.get(f"/api/assessments/{session['id']}/export.json")
    assert json_export.status_code == 200
    assert "skills" in json_export.json()

    pdf_export = client.get(f"/api/assessments/{session['id']}/export.pdf")
    assert pdf_export.status_code == 200
    assert pdf_export.headers["content-type"] == "application/pdf"
    assert pdf_export.content.startswith(b"%PDF")
