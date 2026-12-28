"""Isolated Exotel Voice / Passthru Webhook Module.

Connect an Exotel Voice Applet (Passthru / Dynamic Greeting) by pointing it to:
    GET/POST https://<your-domain>/webhooks/exotel/voice
    GET/POST https://<your-domain>/webhooks/exotel/gather

This module stays completely decoupled from diagnosis logic by calling the
shared ConversationEngine.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Form, Request

router = APIRouter(prefix="/webhooks/exotel", tags=["telephony-exotel"])


@router.post("/voice")
async def exotel_voice_entry(
    request: Request,
    CallSid: str = Form("exotel-demo"),
    CallFrom: str = Form("unknown"),
) -> dict[str, Any]:
    engine = request.app.state.call_engine
    reply = engine.start_call(
        channel="exotel",
        caller_number=CallFrom,
        session_id=f"ex-{CallSid}",
    )
    return {
        "provider": "exotel",
        "session_id": reply.session_id,
        "action": "gather",
        "language": reply.language,
        "say": reply.spoken_text,
        "next_url": "/webhooks/exotel/gather",
        "gather": {"num_digits": 1, "timeout_seconds": 6, "allow_speech": True},
        "options": reply.options,
    }


@router.post("/gather")
async def exotel_voice_gather(
    request: Request,
    CallSid: str = Form("exotel-demo"),
    digits: str = Form(""),
    speech_text: str = Form(""),
) -> dict[str, Any]:
    engine = request.app.state.call_engine
    reply = engine.handle_turn(
        session_id=f"ex-{CallSid}",
        channel="exotel",
        dtmf=digits or None,
        speech_text=speech_text or None,
    )
    return {
        "provider": "exotel",
        "session_id": reply.session_id,
        "action": "transfer" if reply.should_transfer else "gather",
        "language": reply.language,
        "say": reply.spoken_text,
        "transfer_number": reply.transfer_number,
        "stage": reply.stage,
        "next_url": None if reply.should_transfer else "/webhooks/exotel/gather",
        "options": reply.options,
    }
