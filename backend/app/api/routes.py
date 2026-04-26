"""SkillPilot HTTP routes."""
from __future__ import annotations

import io

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse, Response

from ..config import get_settings
from ..models.schemas import (
    AssessmentCreateRequest,
    AssessmentCreateResponse,
    AssessmentSession,
    FollowUpRequest,
    FollowUpResponse,
    HealthResponse,
    LearningPlanRequest,
    LearningPlanResponse,
    SampleResponse,
)
from ..services import orchestrator
from ..services.llm import get_llm_client
from ..services.taxonomy import load_resources, load_samples, load_skills
from ..utils.pdf import render_report

router = APIRouter()


# ---------------------------------------------------------------------------
# Health & metadata
# ---------------------------------------------------------------------------


@router.get("/health", response_model=HealthResponse, tags=["meta"])
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        provider=settings.effective_provider,
        demo_mode=settings.is_demo_mode,
        skill_count=len(load_skills()),
        resource_count=len(load_resources()),
    )


@router.get("/samples", response_model=list[SampleResponse], tags=["meta"])
def samples() -> list[SampleResponse]:
    return [SampleResponse(**s) for s in load_samples()]


# ---------------------------------------------------------------------------
# Resume upload (PDF or TXT) — returns extracted text only.
# ---------------------------------------------------------------------------


@router.post("/upload/resume", tags=["assess"])
async def upload_resume(file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    filename = (file.filename or "").lower()
    text: str | None = None
    if filename.endswith(".pdf") or file.content_type == "application/pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(raw))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail=f"Could not parse PDF: {exc}") from exc
    else:
        try:
            text = raw.decode("utf-8", errors="ignore")
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail=f"Could not parse file: {exc}") from exc

    text = (text or "").strip()
    if len(text) < 20:
        raise HTTPException(status_code=400, detail="Resume seems too short to assess.")
    return {"text": text, "characters": len(text)}


# ---------------------------------------------------------------------------
# Assessment lifecycle
# ---------------------------------------------------------------------------


@router.post(
    "/assessments",
    response_model=AssessmentCreateResponse,
    status_code=201,
    tags=["assess"],
)
def create_assessment(payload: AssessmentCreateRequest) -> AssessmentCreateResponse:
    session = orchestrator.create_session(
        job_description=payload.job_description,
        resume=payload.resume,
        experience_level=payload.experience_level,
        target_role=payload.target_role,
        demo=payload.demo,
    )
    return AssessmentCreateResponse(
        session=session,
        next_questions=orchestrator.get_unanswered_questions(session, limit=3),
    )


@router.get("/assessments/{session_id}", response_model=AssessmentSession, tags=["assess"])
def get_assessment(session_id: str) -> AssessmentSession:
    session = orchestrator.get_session_store().get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/assessments/answers", response_model=FollowUpResponse, tags=["assess"])
def submit_answers(payload: FollowUpRequest) -> FollowUpResponse:
    store = orchestrator.get_session_store()
    session = store.get(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    updated = orchestrator.apply_answers(
        session,
        ((a.question_id, a.answer) for a in payload.answers),
    )
    return FollowUpResponse(
        session=updated,
        next_questions=orchestrator.get_unanswered_questions(updated, limit=3),
    )


@router.post(
    "/assessments/plan",
    response_model=LearningPlanResponse,
    tags=["assess"],
)
def create_plan(payload: LearningPlanRequest) -> LearningPlanResponse:
    store = orchestrator.get_session_store()
    session = store.get(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    _, plan = orchestrator.build_plan(
        session,
        horizon_days=payload.horizon_days,
        weekly_hours_target=payload.weekly_hours_target,
    )
    return LearningPlanResponse(session_id=session.id, plan=plan)


# ---------------------------------------------------------------------------
# Exports
# ---------------------------------------------------------------------------


@router.get("/assessments/{session_id}/export.json", tags=["export"])
def export_json(session_id: str) -> JSONResponse:
    store = orchestrator.get_session_store()
    session = store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    payload = session.model_dump(mode="json")
    return JSONResponse(
        payload,
        headers={
            "Content-Disposition": f'attachment; filename="skillpilot-{session.id[:8]}.json"',
        },
    )


@router.get("/assessments/{session_id}/export.pdf", tags=["export"])
def export_pdf(session_id: str) -> Response:
    store = orchestrator.get_session_store()
    session = store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    pdf_bytes = render_report(session)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="skillpilot-{session.id[:8]}.pdf"',
        },
    )


@router.get("/llm/info", tags=["meta"])
def llm_info() -> dict:
    client = get_llm_client()
    return {"provider": client.provider, "model": client.model}
