from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..schemas import EscalationUpdateRequest

router = APIRouter(prefix="/api/staff", tags=["staff"])


@router.get("/stats")
def get_stats(request: Request) -> dict[str, Any]:
    db = request.app.state.db
    settings = request.app.state.settings
    stats = db.get_dashboard_stats()
    stats["mode"] = "live" if settings.is_live_gemini else "mock"
    stats["kcc_number"] = settings.kcc_number
    stats["telephony_provider"] = settings.telephony_provider
    stats["kb_entry_count"] = len(request.app.state.kb.list_entries())
    return stats


@router.get("/sessions")
def list_sessions(
    request: Request,
    channel: str | None = None,
    language: str | None = None,
    urgency: str | None = None,
    condition_type: str | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    rows = request.app.state.db.list_sessions(
        channel=channel or None,
        language=language or None,
        urgency=urgency or None,
        condition_type=condition_type or None,
        limit=limit,
    )
    return {"sessions": rows}


@router.get("/sessions/{session_id}")
def get_session_detail(session_id: str, request: Request) -> dict[str, Any]:
    sess = request.app.state.db.get_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return sess


@router.get("/escalations")
def list_escalations(request: Request, status: str | None = None) -> dict[str, Any]:
    rows = request.app.state.db.list_escalations(status=status or None)
    return {"escalations": rows}


@router.patch("/escalations/{escalation_id}")
def update_escalation(
    escalation_id: str,
    payload: EscalationUpdateRequest,
    request: Request,
) -> dict[str, Any]:
    updated = request.app.state.db.update_escalation(
        escalation_id, payload.status, payload.notes
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Escalation not found.")
    return updated


@router.put("/kb")
def save_knowledge_base(payload: dict[str, Any], request: Request) -> dict[str, Any]:
    try:
        saved = request.app.state.kb.save_doc(payload)
        return {"ok": True, "version": saved.version, "updated_at": saved.updated_at, "count": len(saved.entries)}
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Invalid knowledge base JSON: {exc}") from exc


@router.put("/kb/entries/{entry_id}")
def update_kb_entry(
    entry_id: str,
    payload: dict[str, Any],
    request: Request,
) -> dict[str, Any]:
    try:
        saved = request.app.state.kb.update_entry(entry_id, payload)
        return {"ok": True, "updated_at": saved.updated_at, "entry_id": entry_id}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Invalid KB entry: {exc}") from exc
