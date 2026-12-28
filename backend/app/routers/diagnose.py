from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from ..schemas import (
    EscalationLogRequest,
    Language,
    PlantPart,
    QAAnswerRequest,
    QAStartRequest,
)

router = APIRouter(prefix="/api", tags=["diagnosis"])


@router.get("/kb")
def get_knowledge_base(
    request: Request,
    plant_part: PlantPart | None = None,
    condition_type: str | None = None,
) -> dict[str, Any]:
    kb = request.app.state.kb
    doc = kb.get_doc()
    entries = kb.list_entries(plant_part=plant_part, condition_type=condition_type)
    return {
        "version": doc.version,
        "kcc_number": doc.kcc_number,
        "updated_at": doc.updated_at,
        "safety_checklist": [s.model_dump() for s in doc.safety_checklist],
        "entries": [e.model_dump() for e in entries],
    }


@router.post("/diagnose/qa/start")
def start_qa(payload: QAStartRequest, request: Request) -> dict[str, Any]:
    db = request.app.state.db
    diag = request.app.state.diagnosis
    settings = request.app.state.settings
    mode = "live" if settings.is_live_gemini else "mock"

    sid = db.create_or_get_session(
        session_id=payload.session_id,
        channel=payload.channel,
        language=payload.language,
        mode=mode,
    )
    db.update_session(sid, language=payload.language, plant_part=payload.plant_part, mode=mode)
    q = diag.next_question(payload.plant_part, payload.language, {})
    if q is None:
        raise HTTPException(status_code=404, detail="No questions found for this plant part.")
    db.add_turn(sid, "assistant", q["text"], {"question_id": q["id"]})
    return {
        "session_id": sid,
        "done": False,
        "question": q,
        "answers_so_far": {},
    }


@router.post("/diagnose/qa/answer")
def answer_qa(payload: QAAnswerRequest, request: Request) -> dict[str, Any]:
    db = request.app.state.db
    diag = request.app.state.diagnosis
    settings = request.app.state.settings
    mode = "live" if settings.is_live_gemini else "mock"

    sid = db.create_or_get_session(
        session_id=payload.session_id,
        language=payload.language,
        mode=mode,
    )
    answers = dict(payload.answers_so_far)
    answers[payload.question_id] = payload.answer
    db.add_turn(sid, "farmer", payload.answer, {"question_id": payload.question_id})

    next_q = diag.next_question(payload.plant_part, payload.language, answers)
    if next_q is not None:
        db.add_turn(sid, "assistant", next_q["text"], {"question_id": next_q["id"]})
        return {
            "session_id": sid,
            "done": False,
            "question": next_q,
            "answers_so_far": answers,
        }

    result = diag.diagnose_from_answers(
        session_id=sid,
        plant_part=payload.plant_part,
        language=payload.language,
        answers=answers,
    )
    db.update_session(
        sid,
        entry_id=result.entry_id,
        condition_type=result.type,
        condition_name=result.name,
        urgency=result.urgency,
        confidence_tier=result.confidence_tier,
        status="completed",
        state_json=json.dumps({"answers": answers}),
    )
    db.add_turn(sid, "assistant", result.full_spoken_script, {"entry_id": result.entry_id})
    if result.should_escalate:
        db.create_escalation(
            session_id=sid,
            channel="web_voice",
            language=payload.language,
            reason=result.escalation_reason or "auto_escalation",
            urgency=result.urgency,
            condition_name=result.name,
        )
    return {
        "session_id": sid,
        "done": True,
        "result": result.model_dump(),
        "answers_so_far": answers,
    }


@router.post("/diagnose/photo")
async def diagnose_photo(
    request: Request,
    photo: UploadFile = File(...),
    language: Language = Form("en"),
    plant_part: str = Form(""),
    session_id: str = Form(""),
) -> dict[str, Any]:
    db = request.app.state.db
    diag = request.app.state.diagnosis
    settings = request.app.state.settings
    mode = "live" if settings.is_live_gemini else "mock"

    image_bytes = await photo.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image upload.")
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image too large (max 10 MB).")

    valid_parts = {"leaf", "stem", "root", "boll", "seed", "seedling"}
    part_hint: PlantPart | None = plant_part if plant_part in valid_parts else None  # type: ignore[assignment]

    sid = db.create_or_get_session(
        session_id=session_id or None,
        channel="web_photo",
        language=language,
        mode=mode,
    )
    db.update_session(sid, channel="web_photo", language=language, plant_part=part_hint, mode=mode)
    db.add_turn(sid, "farmer", f"[photo uploaded: {photo.filename or 'capture.jpg'}]")

    result = diag.analyze_photo(
        session_id=sid,
        image_bytes=image_bytes,
        filename=photo.filename or "capture.jpg",
        content_type=photo.content_type or "image/jpeg",
        language=language,
        plant_part=part_hint,
    )
    db.update_session(
        sid,
        plant_part=result.plant_part,
        entry_id=result.entry_id,
        condition_type=result.type,
        condition_name=result.name,
        urgency=result.urgency,
        confidence_tier=result.confidence_tier,
        status="completed",
    )
    db.add_turn(sid, "assistant", result.full_spoken_script, {"entry_id": result.entry_id})

    if result.should_escalate:
        db.create_escalation(
            session_id=sid,
            channel="web_photo",
            language=language,
            reason=result.escalation_reason or "auto_escalation",
            urgency=result.urgency,
            condition_name=result.name,
        )
    return result.model_dump()


@router.post("/escalations")
def log_farmer_escalation(payload: EscalationLogRequest, request: Request) -> dict[str, Any]:
    db = request.app.state.db
    settings = request.app.state.settings
    sid = db.create_or_get_session(
        session_id=payload.session_id,
        channel=payload.channel,
        language=payload.language,
        mode="live" if settings.is_live_gemini else "mock",
    )
    sess = db.get_session(sid)
    eid = db.create_escalation(
        session_id=sid,
        channel=payload.channel,
        language=payload.language,
        reason=payload.reason,
        urgency=sess["urgency"] if sess else None,
        condition_name=sess["condition_name"] if sess else None,
    )
    db.add_turn(sid, "farmer", f"[requested expert call: {settings.kcc_number}]", {"reason": payload.reason})
    return {"escalation_id": eid, "session_id": sid, "kcc_number": settings.kcc_number}
