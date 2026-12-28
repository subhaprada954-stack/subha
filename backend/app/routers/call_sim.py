from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from ..schemas import CallSimStartRequest, CallSimTurnRequest

router = APIRouter(prefix="/api/call-sim", tags=["call-simulator"])


@router.post("/start")
def start_simulated_call(payload: CallSimStartRequest, request: Request) -> dict[str, Any]:
    engine = request.app.state.call_engine
    reply = engine.start_call(channel="phone_sim", caller_number=payload.caller_number)
    return {
        "session_id": reply.session_id,
        "stage": reply.stage,
        "language": reply.language,
        "spoken_text": reply.spoken_text,
        "should_transfer": reply.should_transfer,
        "transfer_number": reply.transfer_number,
        "options": reply.options,
        "result": reply.result.model_dump() if reply.result else None,
    }


@router.post("/turn")
def handle_simulated_turn(payload: CallSimTurnRequest, request: Request) -> dict[str, Any]:
    engine = request.app.state.call_engine
    reply = engine.handle_turn(
        session_id=payload.session_id,
        channel="phone_sim",
        dtmf=payload.dtmf,
        speech_text=payload.speech_text,
    )
    return {
        "session_id": reply.session_id,
        "stage": reply.stage,
        "language": reply.language,
        "spoken_text": reply.spoken_text,
        "should_transfer": reply.should_transfer,
        "transfer_number": reply.transfer_number,
        "options": reply.options,
        "result": reply.result.model_dump() if reply.result else None,
    }
