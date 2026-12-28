"""Isolated Twilio Voice Webhook Module.

Connect a real Twilio phone number by setting its Voice webhook URL to:
    POST https://<your-domain>/webhooks/twilio/voice

This module delegates ALL conversation logic and safety checks to the shared
ConversationEngine so phone callers experience the exact same flow as the web app.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

from fastapi import APIRouter, Form, Request
from fastapi.responses import Response

from ..schemas import Language

router = APIRouter(prefix="/webhooks/twilio", tags=["telephony-twilio"])

TWILIO_LANG_MAP: dict[Language, str] = {
    "te": "te-IN",
    "hi": "hi-IN",
    "en": "en-IN",
}


def _build_twiml(
    *,
    spoken_text: str,
    language: Language,
    action_url: str,
    should_transfer: bool = False,
    transfer_number: str | None = None,
) -> str:
    safe_text = escape(spoken_text)
    locale = TWILIO_LANG_MAP.get(language, "en-IN")
    if should_transfer and transfer_number:
        clean_num = escape(transfer_number.replace("-", ""))
        return (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            f'<Say language="{locale}">{safe_text}</Say>'
            f"<Dial>{clean_num}</Dial>"
            "</Response>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f'<Gather input="dtmf speech" numDigits="1" timeout="6" language="{locale}" action="{escape(action_url)}" method="POST">'
        f'<Say language="{locale}">{safe_text}</Say>'
        "</Gather>"
        f'<Say language="{locale}">Please press 0 to speak to an expert.</Say>'
        "</Response>"
    )


@router.post("/voice")
async def twilio_voice_entry(
    request: Request,
    CallSid: str = Form("twilio-demo"),
    From: str = Form("unknown"),
) -> Response:
    engine = request.app.state.call_engine
    reply = engine.start_call(
        channel="twilio",
        caller_number=From,
        session_id=f"tw-{CallSid}",
    )
    xml = _build_twiml(
        spoken_text=reply.spoken_text,
        language=reply.language,
        action_url="/webhooks/twilio/gather",
    )
    return Response(content=xml, media_type="application/xml")


@router.post("/gather")
async def twilio_voice_gather(
    request: Request,
    CallSid: str = Form("twilio-demo"),
    Digits: str = Form(""),
    SpeechResult: str = Form(""),
) -> Response:
    engine = request.app.state.call_engine
    reply = engine.handle_turn(
        session_id=f"tw-{CallSid}",
        channel="twilio",
        dtmf=Digits or None,
        speech_text=SpeechResult or None,
    )
    xml = _build_twiml(
        spoken_text=reply.spoken_text,
        language=reply.language,
        action_url="/webhooks/twilio/gather",
        should_transfer=reply.should_transfer,
        transfer_number=reply.transfer_number,
    )
    return Response(content=xml, media_type="application/xml")
